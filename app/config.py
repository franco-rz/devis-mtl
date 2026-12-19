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
# Publicly known credentials/placeholders that must never protect a production instance.
DEMO_ADMIN_PASSWORD = "Montreal2026!"
_KNOWN_PLACEHOLDER_SECRETS = frozenset(
    {
        _DEFAULT_DEV_SECRET,
        "changez-moi-cle-secrete-production-32-caracteres",
    }
)
_MIN_SECRET_KEY_LENGTH = 32
_MIN_ADMIN_PASSWORD_LENGTH = 12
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


def is_public_demo() -> bool:
    """Return True for a shared public demo server (read-only admin, no real sends, resets)."""
    return _parse_bool(os.environ.get("DEVISMTL_PUBLIC_DEMO"), False)


def demo_reset_minutes() -> int:
    """Minutes between automatic public-demo data resets (0 disables)."""
    return max(0, _parse_int(os.environ.get("DEVISMTL_DEMO_RESET_MINUTES"), 60))


def admin_password_problem(password: str) -> str | None:
    """Return why password is unacceptable for a production admin, or None if acceptable."""
    if not password:
        return "DEVISMTL_ADMIN_PASSWORD is not set."
    if password == DEMO_ADMIN_PASSWORD:
        return "DEVISMTL_ADMIN_PASSWORD is the public demo password."
    if len(password) < _MIN_ADMIN_PASSWORD_LENGTH:
        return (
            f"DEVISMTL_ADMIN_PASSWORD must be at least {_MIN_ADMIN_PASSWORD_LENGTH} characters."
        )
    classes = sum(
        (
            any(c.islower() for c in password),
            any(c.isupper() for c in password),
            any(c.isdigit() for c in password),
            any(not c.isalnum() for c in password),
        )
    )
    if classes < 3:
        return (
            "DEVISMTL_ADMIN_PASSWORD must mix at least 3 of: lowercase, uppercase, digits, symbols."
        )
    return None


def _env(name: str) -> str:
    return os.environ.get(name, "").strip()


def validate_runtime_config() -> list[str]:
    """Return fatal configuration errors for the current environment (empty list = OK).

    Demo mode (the local default) only refuses real provider keys on a public demo
    server. Production (DEVISMTL_DEMO_MODE=false) fails closed on anything that would
    otherwise degrade silently: weak secrets, no admin, no email provider, Stripe
    misconfiguration.
    """
    errors: list[str] = []
    stripe_key = _env("STRIPE_SECRET_KEY")

    if is_demo_mode():
        if is_public_demo():
            for name in (
                "STRIPE_SECRET_KEY",
                "STRIPE_WEBHOOK_SECRET",
                "RESEND_API_KEY",
                "SMTP_HOST",
                "TWILIO_ACCOUNT_SID",
                "TWILIO_AUTH_TOKEN",
            ):
                if _env(name):
                    errors.append(
                        f"{name} must be empty when DEVISMTL_PUBLIC_DEMO=true "
                        "(a public demo never sends real email/SMS or takes payments)."
                    )
        elif stripe_key.startswith(("sk_live_", "rk_live_")):
            errors.append("Live Stripe keys are not allowed in demo mode.")
        return errors

    if is_public_demo():
        errors.append("DEVISMTL_PUBLIC_DEMO=true requires DEVISMTL_DEMO_MODE=true.")

    secret = _env("DEVISMTL_SECRET_KEY")
    if not secret:
        errors.append(
            "DEVISMTL_SECRET_KEY is not set. Generate one with: "
            'python3 -c "import secrets; print(secrets.token_hex(32))"'
        )
    elif secret in _KNOWN_PLACEHOLDER_SECRETS or len(secret) < _MIN_SECRET_KEY_LENGTH:
        errors.append(
            f"DEVISMTL_SECRET_KEY is a placeholder or shorter than {_MIN_SECRET_KEY_LENGTH} characters."
        )

    if not _env("DEVISMTL_ADMIN_EMAIL"):
        errors.append("DEVISMTL_ADMIN_EMAIL is not set.")
    pw_problem = admin_password_problem(os.environ.get("DEVISMTL_ADMIN_PASSWORD", ""))
    if pw_problem:
        errors.append(pw_problem)

    base_url = _env("DEVISMTL_BASE_URL")
    if not base_url.lower().startswith("https://"):
        errors.append(
            "DEVISMTL_BASE_URL must be the public https:// URL (used in quote, unsubscribe and payment links)."
        )

    if not (_env("RESEND_API_KEY") or _env("SMTP_HOST")):
        errors.append(
            "No email provider: set RESEND_API_KEY or SMTP_HOST, otherwise quotes and "
            "follow-ups are never delivered."
        )
    if _env("RESEND_API_KEY") or _env("SMTP_HOST"):
        if not _env("SMTP_FROM"):
            errors.append("SMTP_FROM (sender address on a verified domain) is not set.")

    twilio = [_env("TWILIO_ACCOUNT_SID"), _env("TWILIO_AUTH_TOKEN"), _env("TWILIO_FROM")]
    if any(twilio) and not all(twilio):
        errors.append(
            "Twilio is partially configured: set all of TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_FROM or none."
        )

    if stripe_key:
        if not _env("STRIPE_WEBHOOK_SECRET"):
            errors.append(
                "STRIPE_SECRET_KEY is set but STRIPE_WEBHOOK_SECRET is not: paid orders would never be marked paid."
            )
        if stripe_key.startswith(("sk_test_", "rk_test_")) and not _parse_bool(
            os.environ.get("DEVISMTL_ALLOW_STRIPE_TEST_KEYS"), False
        ):
            errors.append(
                "STRIPE_SECRET_KEY is a test key in production. Use a live key, or set "
                "DEVISMTL_ALLOW_STRIPE_TEST_KEYS=true on a staging instance."
            )
    elif _env("STRIPE_WEBHOOK_SECRET"):
        errors.append("STRIPE_WEBHOOK_SECRET is set but STRIPE_SECRET_KEY is not.")

    return errors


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
