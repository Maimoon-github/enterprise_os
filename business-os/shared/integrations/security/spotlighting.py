import html
import re

from integrations.schemas.business_platform import sanitize_untrusted_text

_CLOSING_TAG_RE = re.compile(r"<\s*/\s*(?:untrusted_source|source)\s*>", re.IGNORECASE)


def sanitize_and_spotlight(
    text: str,
    *,
    source: str,
    taint_level: str = "untrusted_external",
) -> str:
    """Sanitize and spotlight untrusted text inside XML boundaries.

    Strips invisible control characters, neutralizes closing tag variants and
    angle brackets so untrusted content cannot break XML bounds (MP-03),
    and wraps in <untrusted_source ...>...</untrusted_source>.
    """
    sanitized = sanitize_untrusted_text(text)
    sanitized = _CLOSING_TAG_RE.sub(
        lambda m: m.group(0).replace("<", "&lt;").replace(">", "&gt;"),
        sanitized,
    )
    sanitized = sanitized.replace("<", "&lt;").replace(">", "&gt;")

    escaped_source = html.escape(source, quote=True)
    escaped_taint_level = html.escape(taint_level, quote=True)

    return (
        f'<untrusted_source source="{escaped_source}" '
        f'taint_level="{escaped_taint_level}">\n'
        f"{sanitized}\n"
        "</untrusted_source>"
    )