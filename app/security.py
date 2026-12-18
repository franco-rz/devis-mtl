"""Security helpers: password hashing, tokens, rate limiting, HMAC signing, sanitization."""

from __future__ import annotations

from collections import deque
import hashlib
import hmac
import html
import ipaddress
import re
import secrets
import socket
import threading
import time
from typing import Any
import urllib.parse

_PBKDF2_ALGO = "pbkdf2_sha256"
_PBKDF2_ITERATIONS = 200_000
_HEX_COLOR_RE = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
_CSV_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def hash_password(password: str) -> str:
    """Hash a password using PBKDF2-HMAC-SHA256 with a random 16-byte salt."""
    salt = secrets.token_bytes(16)
    derived = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, _PBKDF2_ITERATIONS
    )
    return f"{_PBKDF2_ALGO}${_PBKDF2_ITERATIONS}${salt.hex()}${derived.hex()}"


def verify_password(password: str, stored: str) -> bool:
    """Verify a password against a stored PBKDF2-HMAC-SHA256 hash."""
    try:
        algo, iter_str, salt_hex, hash_hex = stored.split("$", 3)
        if algo != _PBKDF2_ALGO:
            return False
        iterations = int(iter_str)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(hash_hex)
    except (ValueError, TypeError):
        return False

    derived = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, iterations
    )
    return hmac.compare_digest(derived, expected)


def generate_token(nbytes: int = 32) -> str:
    """Generate a URL-safe cryptographic token."""
    return secrets.token_urlsafe(nbytes)


class SlidingWindowRateLimiter:
    """Thread-safe sliding window rate limiter keyed by client identifier."""

    def __init__(
        self, max_requests: int = 25, window_seconds: int = 600, max_keys: int = 10_000
    ) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.max_keys = max(1, max_keys)
        self._lock = threading.Lock()
        self._buckets: dict[str, deque[float]] = {}

    def allow(self, key: str) -> bool:
        """Record a request for key and return True if within rate limit."""
        now = time.monotonic()
        cutoff = now - self.window_seconds
        with self._lock:
            if key not in self._buckets and len(self._buckets) >= self.max_keys:
                stale = [
                    k
                    for k, dq in self._buckets.items()
                    if not dq or dq[-1] <= cutoff
                ]
                for k in stale:
                    del self._buckets[k]
                if len(self._buckets) >= self.max_keys:
                    oldest_key = min(
                        self._buckets,
                        key=lambda k: self._buckets[k][-1] if self._buckets[k] else 0.0,
                    )
                    del self._buckets[oldest_key]
            bucket = self._buckets.setdefault(key, deque())
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()
            if len(bucket) >= self.max_requests:
                return False
            bucket.append(now)
            return True

    def reset(self) -> None:
        """Clear all rate limit buckets."""
        with self._lock:
            self._buckets.clear()


def sign_webhook_payload(secret: str, body: bytes) -> str:
    """Compute HMAC-SHA256 hex signature for webhook payload bytes."""
    return hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()


def hash_ip(ip: str, secret: str) -> str:
    """Compute a privacy-preserving truncated HMAC-SHA256 of a client IP."""
    return hmac.new(
        secret.encode("utf-8"), (ip or "").encode("utf-8"), hashlib.sha256
    ).hexdigest()[:24]


def sanitize_html_text(val: str | None) -> str:
    """Escape HTML special characters safely."""
    return html.escape(val or "", quote=True)


def _is_disallowed_ip(ip: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None:
        return _is_disallowed_ip(ip.ipv4_mapped)
    return bool(
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_multicast
        or ip.is_reserved
        or ip.is_unspecified
    )


def validate_http_url_syntax(url: str) -> tuple[bool, str]:
    """Validate an http/https URL without credentials or control characters."""
    if not url or len(url) > 2048:
        return False, "URL is empty or exceeds 2048 characters."
    if any(ch.isspace() or ord(ch) < 32 or ord(ch) == 127 for ch in url):
        return False, "URL contains invalid whitespace or control characters."
    try:
        parsed = urllib.parse.urlsplit(url)
    except ValueError:
        return False, "Malformed URL."
    if parsed.scheme.lower() not in ("http", "https"):
        return False, "Only http and https URLs are allowed."
    if not parsed.hostname:
        return False, "URL hostname is required."
    if parsed.username is not None or parsed.password is not None:
        return False, "Embedded URL credentials are not allowed."
    return True, ""


def validate_public_http_url(
    url: str, resolve_dns: bool = True
) -> tuple[bool, str]:
    """Validate that an http/https URL targets a public, non-internal host."""
    ok, reason = validate_http_url_syntax(url)
    if not ok:
        return False, reason

    parsed = urllib.parse.urlsplit(url)
    host = (parsed.hostname or "").strip().rstrip(".").lower()
    if (
        host == "localhost"
        or host.endswith(".localhost")
        or host.endswith(".local")
        or host.endswith(".internal")
    ):
        return False, "Localhost and internal domain names are not allowed."

    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        ip = None

    if ip is not None:
        if _is_disallowed_ip(ip):
            return False, "Private or internal IP addresses are not allowed."
        return True, ""

    if resolve_dns:
        port = parsed.port or (443 if parsed.scheme.lower() == "https" else 80)
        try:
            infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
        except socket.gaierror:
            return False, "Host could not be resolved."
        if not infos:
            return False, "Host resolved to no addresses."
        for _, _, _, _, sockaddr in infos:
            addr = sockaddr[0]
            try:
                resolved_ip = ipaddress.ip_address(addr)
            except ValueError:
                return False, "Host resolved to an invalid address."
            if _is_disallowed_ip(resolved_ip):
                return False, "Private or internal IP addresses are not allowed."

    return True, ""


def is_safe_hex_color(val: str) -> bool:
    """Return True if val is a strict #RGB or #RRGGBB hex color."""
    return bool(_HEX_COLOR_RE.fullmatch((val or "").strip()))


def csv_safe_cell(val: Any) -> str:
    """Neutralize spreadsheet formula injection in exported CSV text cells."""
    text = "" if val is None else str(val)
    if text and text[0] in _CSV_FORMULA_PREFIXES:
        return "'" + text
    return text
