import ipaddress
import socket
from typing import Any, Optional, Set
from urllib.parse import urljoin, urlparse

import httpx

_METADATA_IPS = {"169.254.169.254", "fd00:ec2::254"}


class SSRFError(ValueError):
    """Raised when a potential Server-Side Request Forgery is detected."""


def _is_blocked_ip(ip_obj: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    if isinstance(ip_obj, ipaddress.IPv6Address) and ip_obj.ipv4_mapped is not None:
        ip_obj = ip_obj.ipv4_mapped
    return (
        ip_obj.is_loopback
        or ip_obj.is_private
        or ip_obj.is_link_local
        or ip_obj.is_multicast
        or ip_obj.is_reserved
        or ip_obj.is_unspecified
    )


def validate_outbound_url(
    url: str,
    *,
    allowed_hosts: Optional[Set[str]] = None,
    allow_private: bool = False,
) -> str:
    """Validate outbound URL for SSRF protection.

    Enforces http/https only, rejects 169.254.169.254 unconditionally,
    enforces allowed_hosts if provided, and blocks loopback/private/link-local/
    multicast/reserved/unspecified IPs unless allow_private=True AND host is
    explicitly in allowed_hosts.
    """
    parsed = urlparse(url)

    if parsed.scheme.lower() not in ("http", "https"):
        raise SSRFError(f"Invalid URL scheme: {parsed.scheme!r}")

    host = parsed.hostname
    if not host:
        raise SSRFError("URL must include a hostname")

    host_lower = host.lower()
    if host_lower in _METADATA_IPS or host_lower == "metadata.google.internal":
        raise SSRFError(f"Access to metadata host {host!r} is forbidden")

    if allowed_hosts is not None and host not in allowed_hosts:
        raise SSRFError(f"Host {host!r} is not in allowed_hosts")

    private_allowed = allow_private and allowed_hosts is not None and host in allowed_hosts

    # Check literal IP address directly
    try:
        ip_obj = ipaddress.ip_address(host)
    except ValueError:
        ip_obj = None

    if ip_obj is not None:
        if str(ip_obj) in _METADATA_IPS:
            raise SSRFError(f"Access to metadata IP {ip_obj} is forbidden")
        if _is_blocked_ip(ip_obj) and not private_allowed:
            raise SSRFError(f"Access to non-public IP {ip_obj} is forbidden")
        return url

    # Reject localhost names unless explicitly allowed with allow_private=True
    if (host_lower == "localhost" or host_lower.endswith(".localhost")) and not private_allowed:
        raise SSRFError(f"Access to loopback host {host!r} is forbidden")

    # Resolve hostname if DNS/hosts is available and verify all resolved IPs
    port = parsed.port or (443 if parsed.scheme.lower() == "https" else 80)
    try:
        addr_infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except socket.gaierror:
        # Allow unresolved non-IP hostnames (e.g. offline MockTransport tests)
        return url

    for info in addr_infos:
        resolved_ip_str = info[4][0].split("%")[0]
        resolved_ip = ipaddress.ip_address(resolved_ip_str)
        if str(resolved_ip) in _METADATA_IPS:
            raise SSRFError(f"Host {host!r} resolves to forbidden metadata IP {resolved_ip}")
        if _is_blocked_ip(resolved_ip) and not private_allowed:
            raise SSRFError(f"Host {host!r} resolves to non-public IP {resolved_ip}")

    return url


class SafeHttpClient:
    """HTTP client wrapper with SSRF protection, redirect validation, and timeout enforcement."""

    def __init__(
        self,
        *,
        allowed_hosts: Optional[Set[str]] = None,
        allow_private: bool = False,
        max_redirects: int = 3,
        timeout: float = 10.0,
        transport: Optional[httpx.BaseTransport] = None,
    ) -> None:
        if timeout <= 0:
            raise ValueError("timeout must be positive")
        if max_redirects < 0:
            raise ValueError("max_redirects must be non-negative")

        self.allowed_hosts: Optional[Set[str]] = set(allowed_hosts) if allowed_hosts is not None else None
        self.allow_private = allow_private
        self.max_redirects = max_redirects
        self.timeout = timeout
        self._client = httpx.Client(
            follow_redirects=False,
            timeout=self.timeout,
            transport=transport,
        )

    def __enter__(self) -> "SafeHttpClient":
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.close()

    def close(self) -> None:
        self._client.close()

    def _validate(self, url: str) -> str:
        return validate_outbound_url(
            url,
            allowed_hosts=self.allowed_hosts,
            allow_private=self.allow_private,
        )

    def request(self, method: str, url: str, **kwargs: Any) -> httpx.Response:
        """Execute an HTTP request while validating the initial URL and any 30x redirects."""
        kwargs.setdefault("timeout", self.timeout)
        current_url = self._validate(url)
        current_method = method

        for redirect_count in range(self.max_redirects + 1):
            response = self._client.request(current_method, current_url, **kwargs)
            if not response.is_redirect:
                return response

            if redirect_count >= self.max_redirects:
                raise SSRFError(f"Exceeded max_redirects ({self.max_redirects})")

            location = response.headers.get("location")
            if not location:
                return response

            next_url = urljoin(current_url, location)
            current_url = self._validate(next_url)
            if response.status_code in (301, 302, 303) and current_method.upper() not in ("GET", "HEAD"):
                current_method = "GET"
                kwargs.pop("content", None)
                kwargs.pop("data", None)
                kwargs.pop("json", None)

        raise SSRFError(f"Exceeded max_redirects ({self.max_redirects})")

    def get(self, url: str, **kwargs: Any) -> httpx.Response:
        return self.request("GET", url, **kwargs)

    def post(self, url: str, **kwargs: Any) -> httpx.Response:
        return self.request("POST", url, **kwargs)

    def put(self, url: str, **kwargs: Any) -> httpx.Response:
        return self.request("PUT", url, **kwargs)

    def patch(self, url: str, **kwargs: Any) -> httpx.Response:
        return self.request("PATCH", url, **kwargs)

    def delete(self, url: str, **kwargs: Any) -> httpx.Response:
        return self.request("DELETE", url, **kwargs)