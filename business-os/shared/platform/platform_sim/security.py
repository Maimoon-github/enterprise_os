"""Security utilities for the Business Platform simulator."""

import ipaddress
import socket
from typing import Sequence

from urllib.parse import urlparse


class SSRFBlockedError(ValueError):
    """Raised when an SSRF attempt is blocked."""
    
    def __init__(self, message: str = "SSRF attempt blocked", code: str = "ssrf_blocked"):
        super().__init__(message)
        self.code = code


def parse_allowed_hosts(raw_csv: str | None) -> list[str]:
    """Parse a CSV string of allowed hosts into a list."""
    if not raw_csv:
        return []
    
    # Split by comma, strip whitespace, lowercase, and remove trailing dots
    hosts = [host.strip().lower().rstrip(".") for host in raw_csv.split(",") if host.strip()]
    return hosts


def validate_webhook_target_url(
    url: str,
    *,
    allowed_hosts: Sequence[str] | None = None,
    allow_private: bool = False,
    resolve_dns: bool = True
) -> str:
    """
    Validate a webhook target URL for SSRF protection.
    
    Args:
        url: The URL to validate
        allowed_hosts: List of allowed hosts (exact match or *.domain.com)
        allow_private: Whether to allow private/reserved IPs
        resolve_dns: Whether to resolve DNS names
    
    Returns:
        The validated URL
        
    Raises:
        SSRFBlockedError: If the URL fails validation
    """
    if not url:
        raise SSRFBlockedError("Invalid URL: empty", code="invalid_url")

    stripped = url.strip()
    if not stripped or any(ch.isspace() or ord(ch) < 32 for ch in stripped):
        raise SSRFBlockedError("Invalid URL: invalid characters", code="invalid_url")

    parsed = urlparse(stripped)

    # Check scheme
    scheme = parsed.scheme.lower()
    if not scheme:
        raise SSRFBlockedError("Invalid URL: missing scheme", code="invalid_url")

    if scheme not in ("http", "https"):
        raise SSRFBlockedError("Invalid URL: unsupported scheme", code="invalid_url")

    # Check userinfo (username/password)
    if parsed.username is not None or parsed.password is not None:
        raise SSRFBlockedError("Invalid URL: userinfo not allowed", code="invalid_url")

    # Check host
    if not parsed.hostname:
        raise SSRFBlockedError("Invalid URL: missing host", code="invalid_url")

    # Check port (handle potential ValueError from urlparse.port)
    try:
        port = parsed.port
    except ValueError as exc:
        raise SSRFBlockedError("Invalid URL: invalid port", code="invalid_url") from exc
    if port is not None and (port <= 0 or port > 65535):
        raise SSRFBlockedError("Invalid URL: invalid port", code="invalid_url")

    # Normalize hostname
    host = parsed.hostname.strip().lower().rstrip(".")
    if not host:
        raise SSRFBlockedError("Invalid URL: missing host", code="invalid_url")

    # Check for canonical IP address vs non-canonical IP formats vs hostname
    host_ip: ipaddress.IPv4Address | ipaddress.IPv6Address | None = None
    try:
        host_ip = ipaddress.ip_address(host)
    except ValueError:
        if _is_non_canonical_ip_format(host):
            raise SSRFBlockedError("Invalid URL: non-canonical IP format", code="invalid_url")

    # Unconditionally block metadata and internal hostnames (even if allowlisted)
    if host in {"metadata.google.internal", "metadata.goog"} or host.endswith(".internal"):
        raise SSRFBlockedError("Blocked target hostname", code="ssrf_blocked")

    # Default-deny allowlist check
    if not allowed_hosts:
        raise SSRFBlockedError("Target host not in allowed_hosts", code="ssrf_blocked")

    host_matched = False
    for allowed_host in allowed_hosts:
        normalized_pattern = allowed_host.strip().lower().rstrip(".")
        if not normalized_pattern:
            continue
        if host == normalized_pattern:
            host_matched = True
            break
        if normalized_pattern.startswith("*."):
            base = normalized_pattern[2:]
            base_parts = [part for part in base.split(".") if part]
            if len(base_parts) < 2:
                continue
            domain_parts = host.split(".")
            if len(domain_parts) > len(base_parts) and domain_parts[-len(base_parts):] == base_parts:
                host_matched = True
                break

    if not host_matched:
        raise SSRFBlockedError("Target host not in allowed_hosts", code="ssrf_blocked")

    if host_ip is not None:
        _check_ip(host_ip, allow_private=allow_private)
    elif resolve_dns:
        try:
            sock_infos = socket.getaddrinfo(
                host,
                port or (443 if scheme == "https" else 80),
                type=socket.SOCK_STREAM,
            )
        except (OSError, socket.gaierror) as exc:
            raise SSRFBlockedError(f"DNS resolution failed: {exc}", code="ssrf_blocked") from exc
        if not sock_infos:
            raise SSRFBlockedError("DNS resolution returned no addresses", code="ssrf_blocked")
        for sock_info in sock_infos:
            ip_addr = str(sock_info[4][0]).split("%", 1)[0]
            resolved_ip = ipaddress.ip_address(ip_addr)
            _check_ip(resolved_ip, allow_private=allow_private)

    return stripped


def _is_non_canonical_ip_format(host: str) -> bool:
    """Detect non-canonical integer, octal, hex, or shorthand IPv4 host literals."""
    if host.isdigit():
        return True
    try:
        socket.inet_aton(host)
        # If inet_aton accepts it while ipaddress.ip_address rejected it, it is non-canonical.
        return True
    except OSError:
        pass
    parts = host.split(".")
    if len(parts) == 4 and all(part.isdigit() for part in parts):
        if any(len(part) > 1 and part.startswith("0") for part in parts):
            return True
    return False


_UNCONDITIONAL_BLOCKED_NETWORKS = (
    ipaddress.ip_network("169.254.0.0/16"),
    ipaddress.ip_network("fe80::/10"),
    ipaddress.ip_network("fd00:ec2::254/128"),
    ipaddress.ip_network("100.100.100.200/32"),
    ipaddress.ip_network("0.0.0.0/8"),
    ipaddress.ip_network("::/128"),
)


def _check_ip(ip: ipaddress.IPv4Address | ipaddress.IPv6Address, *, allow_private: bool) -> None:
    """Validate an IP address (and any IPv4-mapped IPv6 address) against SSRF rules."""
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None:
        _check_ip(ip.ipv4_mapped, allow_private=allow_private)

    if ip.is_multicast or ip.is_link_local or ip.is_unspecified:
        raise SSRFBlockedError("Blocked target IP address", code="ssrf_blocked")

    for blocked_network in _UNCONDITIONAL_BLOCKED_NETWORKS:
        if ip in blocked_network:
            raise SSRFBlockedError("Blocked target IP address", code="ssrf_blocked")

    if not allow_private and (
        ip.is_private
        or ip.is_loopback
        or ip.is_reserved
        or getattr(ip, "is_site_local", False)
    ):
        raise SSRFBlockedError("Private/loopback/reserved IP address blocked", code="ssrf_blocked")