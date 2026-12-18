"""Configuration and environment loading for DevisMTL."""

from __future__ import annotations

from decimal import Decimal
import ipaddress
import os
from pathlib import Path
import re
import secrets

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = Path(__file__).resolve().parent / "static"

TPS_RATE = Decimal("0.05")
TVQ_RATE = Decimal("0.09975")

_DEFAULT_DEV_SECRET = "devismtl-local-dev-secret-key-2026"
_VALID_HOST_RE = re.compile(
    r"^(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)*|\[[0-9A-Fa-f:]+\])(?::(\d{1,5}))?$"
)


def load_dotenv(env_path: Path | None = None) -> dict[str, str]:
    """Load key=value pairs from an optional .env file without overriding os.environ."""
    path = env_path or (BASE_DIR / ".env")
    loaded: dict[str, str] = {}
    if not path.is_file():
        return loaded

    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return loaded

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if not key:
            continue
        if len(value) >= 2 and (
            (value.startswith('"') and value.endswith('"'))
            or (value.startswith("'") and value.endswith("'"))
        ):
            value = value[1:-1]
        loaded[key] = value
        os.environ.setdefault(key, value)
    return loaded


load_dotenv()


def get_or_create_secret_key(secret_file: Path | None = None) -> str:
    """Return DEVISMTL_SECRET_KEY from env, or persist/read a generated secret if path given."""
    env_secret = os.environ.get("DEVISMTL_SECRET_KEY", "").strip()
    if env_secret:
        return env_secret

    if secret_file is not None:
        try:
            if (secret_file.parent.stat().st_mode & 0o077) != 0:
                os.chmod(secret_file.parent, 0o700)
        except OSError:
            pass
        if secret_file.is_file():
            try:
                if (secret_file.stat().st_mode & 0o077) != 0:
                    os.chmod(secret_file, 0o600)
            except OSError:
                pass
            stored = secret_file.read_text(encoding="utf-8").strip()
            if stored:
                return stored
        secret_file.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.chmod(secret_file.parent, 0o700)
        except OSError:
            pass
        generated = secrets.token_hex(32)
        fd = os.open(secret_file, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(generated)
        try:
            os.chmod(secret_file, 0o600)
        except OSError:
            pass
        return generated

    return _DEFAULT_DEV_SECRET


def _parse_int(raw: str | None, default: int) -> int:
    if raw is None or not raw.strip():
        return default
    try:
        return int(raw.strip())
    except ValueError:
        return default


def _parse_bool(raw: str | None, default: bool) -> bool:
    if raw is None or not raw.strip():
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on")


DEVISMTL_HOST: str = os.environ.get("DEVISMTL_HOST", "127.0.0.1")
DEVISMTL_PORT: int = _parse_int(os.environ.get("DEVISMTL_PORT"), 8080)
DEVISMTL_DB: str = os.environ.get("DEVISMTL_DB", str(BASE_DIR / "data" / "devismtl.db"))
DEVISMTL_BASE_URL: str = os.environ.get("DEVISMTL_BASE_URL", "").strip()
DEVISMTL_SECRET_KEY: str = get_or_create_secret_key()
DEVISMTL_DEMO_MODE: bool = _parse_bool(os.environ.get("DEVISMTL_DEMO_MODE"), True)
DEVISMTL_ADMIN_EMAIL: str = os.environ.get("DEVISMTL_ADMIN_EMAIL", "").strip()
DEVISMTL_ADMIN_PASSWORD: str = os.environ.get("DEVISMTL_ADMIN_PASSWORD", "")
DEVISMTL_TRUSTED_PROXIES: str = os.environ.get(
    "DEVISMTL_TRUSTED_PROXIES", "127.0.0.1,::1"
).strip()
DEVISMTL_ALLOWED_HOSTS: str = os.environ.get("DEVISMTL_ALLOWED_HOSTS", "").strip()

SMTP_HOST: str = os.environ.get("SMTP_HOST", "").strip()
SMTP_PORT: int = _parse_int(os.environ.get("SMTP_PORT"), 587)
SMTP_USER: str = os.environ.get("SMTP_USER", "").strip()
SMTP_PASS: str = os.environ.get("SMTP_PASS", "").strip()
SMTP_FROM: str = os.environ.get("SMTP_FROM", "").strip()

RESEND_API_KEY: str = os.environ.get("RESEND_API_KEY", "").strip()
TWILIO_ACCOUNT_SID: str = os.environ.get("TWILIO_ACCOUNT_SID", "").strip()
TWILIO_AUTH_TOKEN: str = os.environ.get("TWILIO_AUTH_TOKEN", "").strip()
TWILIO_FROM: str = os.environ.get("TWILIO_FROM", "").strip()

STRIPE_SECRET_KEY: str = os.environ.get("STRIPE_SECRET_KEY", "").strip()
STRIPE_WEBHOOK_SECRET: str = os.environ.get("STRIPE_WEBHOOK_SECRET", "").strip()
STRIPE_PUBLIC_KEY: str = os.environ.get("STRIPE_PUBLIC_KEY", "").strip()


def is_demo_mode() -> bool:
    """Return True when demo login/checkout shortcuts are enabled."""
    raw = os.environ.get("DEVISMTL_DEMO_MODE")
    if raw is None:
        return DEVISMTL_DEMO_MODE
    return _parse_bool(raw, DEVISMTL_DEMO_MODE)


def is_trusted_proxy(ip_str: str | None) -> bool:
    """Return True when ip_str is in DEVISMTL_TRUSTED_PROXIES (defaults to loopback)."""
    if not ip_str:
        return False
    try:
        addr = ipaddress.ip_address(ip_str.strip())
    except ValueError:
        return False

    raw = os.environ.get("DEVISMTL_TRUSTED_PROXIES")
    if raw is None:
        raw = DEVISMTL_TRUSTED_PROXIES
    if not raw.strip():
        return False

    for entry in raw.split(","):
        token = entry.strip()
        if not token:
            continue
        try:
            if "/" in token:
                if addr in ipaddress.ip_network(token, strict=False):
                    return True
            elif addr == ipaddress.ip_address(token):
                return True
        except ValueError:
            continue
    return False


def _get_allowed_hosts() -> set[str]:
    """Return lowercase allowed hostnames (without port) for Host header validation."""
    raw = os.environ.get("DEVISMTL_ALLOWED_HOSTS")
    if raw is None:
        raw = DEVISMTL_ALLOWED_HOSTS
    hosts: set[str] = set()
    if raw.strip():
        for entry in raw.split(","):
            token = entry.strip().lower()
            if token:
                hosts.add(token)
        return hosts

    hosts.update({"localhost", "127.0.0.1", "::1", "[::1]"})
    configured_host = DEVISMTL_HOST.strip().lower()
    if configured_host and configured_host not in ("0.0.0.0", "::", "[::]"):
        hosts.add(configured_host)
    return hosts


def infer_base_url(
    host_header: str | None = None,
    forwarded_proto: str | None = None,
    configured_base_url: str | None = None,
    trust_forwarded_proto: bool = False,
) -> str:
    """Resolve the public base URL safely from config or allowlisted HTTP headers."""
    configured = (
        configured_base_url
        if configured_base_url is not None
        else os.environ.get("DEVISMTL_BASE_URL", DEVISMTL_BASE_URL)
    ).strip()
    if configured and configured.lower().startswith(("http://", "https://")):
        return configured.rstrip("/")

    scheme = "http"
    if trust_forwarded_proto and forwarded_proto:
        scheme_raw = forwarded_proto.split(",", 1)[0].strip().lower()
        if scheme_raw in ("http", "https"):
            scheme = scheme_raw

    host = (host_header or "").strip()
    m = _VALID_HOST_RE.fullmatch(host)
    if m and (m.group(1) is None or 1 <= int(m.group(1)) <= 65535):
        hostname = host.rsplit(":", 1)[0] if (m.group(1) is not None) else host
        allowed = _get_allowed_hosts()
        if host.lower() in allowed or hostname.lower() in allowed:
            return f"{scheme}://{host}".rstrip("/")

    fallback_host = DEVISMTL_HOST.strip()
    if not fallback_host or fallback_host in ("0.0.0.0", "::", "[::]"):
        fallback_host = "127.0.0.1"
    return f"http://{fallback_host}:{DEVISMTL_PORT}"
