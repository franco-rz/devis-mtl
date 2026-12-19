"""Pure stdlib ThreadingHTTPServer, static router, and REST APIs for DevisMTL."""

from __future__ import annotations

import base64
import binascii
import csv
from datetime import datetime, timedelta
import gzip
import hashlib
import hmac
from http import cookies
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import ipaddress
import json
import logging
import mimetypes
import os
from pathlib import Path
import re
import sys
from typing import Any
import urllib.parse
import uuid

from app import config
from app.billing import (
    SAAS_PLANS,
    SETUP_ADDON_CENTS,
    calculate_checkout_totals,
    create_stripe_checkout_session,
    generate_license_key,
    is_stripe_configured,
    list_saas_plans,
    resolve_billing_region,
    verify_stripe_signature,
)
from app.db import (
    VALID_LEAD_STATUSES,
    VALID_ORDER_STATUSES,
    create_order,
    create_session,
    create_tenant,
    delete_lead,
    delete_session,
    ensure_admin_user,
    ensure_unique_slug,
    get_billing_summary,
    get_connection,
    get_lead_by_id,
    get_lead_by_reference,
    get_order_by_number,
    get_session_user,
    get_tenant_by_id,
    get_tenant_by_slug,
    get_tenant_stats,
    get_user_by_email,
    init_db,
    insert_lead,
    list_followups,
    list_leads,
    list_orders,
    list_tenants,
    mark_lead_opted_out,
    record_widget_event,
    seed_demo_data,
    update_lead,
    update_order_status,
    update_tenant,
)
from app.followups import (
    cancel_pending_followups_for_lead,
    fire_webhook,
    process_due_followups,
    schedule_lead_followups,
)
from app.montreal import (
    detect_montreal_zone,
    format_cad,
    get_postal_coverage_summary,
    search_quebec_postal_directory,
)
from app.presets import ZONE_SCOPE_PRESETS, build_default_tenant_config, get_preset, list_presets
from app.pricing import calculate_quote, resolve_tenant_postal_zone
from app.security import (
    SlidingWindowRateLimiter,
    csv_safe_cell,
    hash_ip,
    is_safe_hex_color,
    sanitize_html_text,
    validate_http_url_syntax,
    validate_public_http_url,
    verify_password,
)

logger = logging.getLogger(__name__)

SESSION_COOKIE_NAME = "devis_mtl_session"
_MAX_JSON_BODY_BYTES = 1_048_576  # 1 MiB
_MAX_LEAD_BODY_BYTES = 12 * 1024 * 1024  # Allows up to 3 base64-encoded 2 MiB photos
_MAX_PHOTO_BYTES = 2 * 1024 * 1024
_MAX_PHOTOS_COUNT = 3
_VALID_EVENT_TYPES = (
    "widget_loaded",
    "widget_opened",
    "step_2",
    "step_3",
    "step_4",
    "lead_submitted",
)
_DATA_URL_RE = re.compile(
    r"^data:image/(jpeg|jpg|png|webp);base64,([A-Za-z0-9+/=\s]+)$"
)
_HTML_CSP = (
    "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data: blob:; font-src 'self' data:; connect-src 'self'; frame-src 'self'; "
    "object-src 'none'; base-uri 'self'; form-action 'self'"
)
_PUBLIC_DEMO_READONLY_MSG = (
    "Démo publique : lecture seule. / Public demo: read-only."
)
_STORED_NAME_RE = re.compile(r"^[a-zA-Z0-9_-]+\.(jpg|png|webp)$")
_EXT_TO_MIME = {
    "jpg": "image/jpeg",
    "png": "image/png",
    "webp": "image/webp",
}


def _safe_inline_json(payload: Any) -> str:
    """Serialize JSON safely for inline <script> injection."""
    return (
        json.dumps(payload, ensure_ascii=False)
        .replace("</", "<\\/")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )

mimetypes.add_type("application/javascript", ".js")
mimetypes.add_type("text/css", ".css")
mimetypes.add_type("image/svg+xml", ".svg")


class DevisMTLServer(ThreadingHTTPServer):
    """Threaded HTTP server carrying DB path, rate limiter, and secret key."""

    allow_reuse_address = True
    daemon_threads = True

    def __init__(
        self,
        server_address: tuple[str, int],
        db_path: str | Path,
        static_dir: Path | None = None,
        secret_key: str | None = None,
        rate_limiter: SlidingWindowRateLimiter | None = None,
        login_rate_limiter: SlidingWindowRateLimiter | None = None,
        checkout_rate_limiter: SlidingWindowRateLimiter | None = None,
        public_rate_limiter: SlidingWindowRateLimiter | None = None,
        recipient_rate_limiter: SlidingWindowRateLimiter | None = None,
    ) -> None:
        self.db_path = Path(db_path)
        self.static_dir = static_dir or config.STATIC_DIR
        self.secret_key = secret_key or config.get_or_create_secret_key(
            self.db_path.parent / ".secret_key"
        )
        self.rate_limiter = rate_limiter or SlidingWindowRateLimiter(
            max_requests=25, window_seconds=600
        )
        self.login_rate_limiter = login_rate_limiter or SlidingWindowRateLimiter(
            max_requests=10, window_seconds=300
        )
        self.checkout_rate_limiter = checkout_rate_limiter or SlidingWindowRateLimiter(
            max_requests=10, window_seconds=600
        )
        # Coarse per-IP cap on every public POST (postal checks, quotes, events, opt-outs).
        self.public_rate_limiter = public_rate_limiter or SlidingWindowRateLimiter(
            max_requests=120, window_seconds=60
        )
        # Per-recipient cap so one email/phone cannot be flooded with quotes (and SMS)
        # from many IPs.
        self.recipient_rate_limiter = recipient_rate_limiter or SlidingWindowRateLimiter(
            max_requests=5, window_seconds=86_400
        )
        super().__init__(server_address, DevisMTLRequestHandler)


class DevisMTLRequestHandler(BaseHTTPRequestHandler):
    """HTTP request handler for static UI pages and public/auth/admin JSON APIs."""

    server: DevisMTLServer
    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A003
        # Keep stdout clean during automated tests; errors still go to stderr if needed.
        return

    # --- Helpers ---

    def _is_cors_route(self, path: str) -> bool:
        return path == "/widget.js" or path.startswith("/api/public/")

    def _is_admin_route(self, path: str) -> bool:
        return path == "/admin" or path.startswith("/api/admin/")

    def _is_embed_route(self, path: str) -> bool:
        return path.startswith("/embed/") or path.startswith("/q/")

    def _is_https_request(self) -> bool:
        """Decide whether to emit HSTS.

        Only affects a response header, so X-Forwarded-Proto is not gated on a
        trusted proxy here (a spoofed value can at worst add HSTS to an HTTP
        reply, which browsers ignore). Trust-sensitive URL building goes
        through ``_get_base_url`` instead.
        """
        proto = (self.headers.get("X-Forwarded-Proto") or "").split(",", 1)[0].strip().lower()
        if proto == "https":
            return True
        configured = os.environ.get("DEVISMTL_BASE_URL", config.DEVISMTL_BASE_URL).strip().lower()
        return configured.startswith("https://")

    def _is_sensitive_route(self, path: str) -> bool:
        """Responses that carry personal data or session state must never be cached."""
        return (
            self._is_admin_route(path)
            or path.startswith(("/api/auth/", "/order/", "/quote/", "/optout/"))
            or path.startswith(("/api/public/quotes/", "/api/public/optout/"))
            or path == "/api/public/checkout"
            or bool(re.fullmatch(r"/api/public/tenants/[^/]+/leads", path))
        )

    def _send_security_and_cors_headers(self, path: str, content_type: str = "") -> None:
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        if self._is_https_request():
            self.send_header(
                "Strict-Transport-Security", "max-age=31536000; includeSubDomains"
            )
        if self._is_cors_route(path):
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type, Accept")

        if self._is_sensitive_route(path):
            self.send_header("Cache-Control", "no-store")

        if self._is_admin_route(path) or path.startswith("/api/auth/"):
            self.send_header("X-Frame-Options", "DENY")
            frame_ancestors = "frame-ancestors 'none'"
        elif self._is_embed_route(path):
            frame_ancestors = "frame-ancestors *"
        else:
            self.send_header("X-Frame-Options", "SAMEORIGIN")
            frame_ancestors = "frame-ancestors 'self'"
        if content_type.startswith("text/html"):
            # Pages use inline <script>/<style>, so 'unsafe-inline' stays until they are
            # moved to external files; everything else is locked to same-origin.
            self.send_header("Content-Security-Policy", f"{_HTML_CSP}; {frame_ancestors}")
            if not self._is_embed_route(path):
                self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        else:
            self.send_header("Content-Security-Policy", frame_ancestors)

    def _send_bytes(
        self,
        status: int,
        data: bytes,
        content_type: str,
        path: str,
        extra_headers: list[tuple[str, str]] | None = None,
    ) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self._send_security_and_cors_headers(path, content_type)
        if extra_headers:
            for k, v in extra_headers:
                self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def _send_json(
        self,
        status: int,
        payload: Any,
        path: str,
        extra_headers: list[tuple[str, str]] | None = None,
    ) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self._send_bytes(
            status,
            body,
            "application/json; charset=utf-8",
            path,
            extra_headers=extra_headers,
        )

    def _send_error_json(self, status: int, message: str, path: str) -> None:
        self._send_json(status, {"error": message}, path)

    def _read_json_body(self, max_bytes: int = _MAX_JSON_BODY_BYTES) -> dict[str, Any]:
        raw_len = self.headers.get("Content-Length", "0")
        try:
            length = int(raw_len)
        except ValueError as exc:
            raise ValueError("Invalid Content-Length header.") from exc

        if length <= 0:
            return {}
        if length > max_bytes:
            raise ValueError("Request body too large.")

        raw = self.rfile.read(length)
        try:
            parsed = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError("Malformed JSON payload.") from exc

        if not isinstance(parsed, dict):
            raise ValueError("JSON body must be an object.")
        return parsed

    def _get_peer_ip(self) -> str:
        """Return the TCP peer address (never client-controlled)."""
        return self.client_address[0] if self.client_address else "127.0.0.1"

    def _get_client_ip(self) -> str:
        """Return the real client IP.

        X-Forwarded-For is honored only when the TCP peer is a configured
        trusted proxy and the first entry parses as an IP; otherwise the peer
        address is used, so clients cannot spoof IPs to dodge rate limits.
        """
        peer_ip = self._get_peer_ip()
        if config.is_trusted_proxy(peer_ip):
            forwarded = self.headers.get("X-Forwarded-For", "").strip()
            if forwarded:
                candidate = forwarded.split(",", 1)[0].strip()
                try:
                    ipaddress.ip_address(candidate)
                    return candidate
                except ValueError:
                    pass
        return peer_ip

    def _get_base_url(self) -> str:
        """Public base URL; Host is validated and X-Forwarded-Proto is trusted
        only when the peer is a trusted proxy (see ``config.infer_base_url``)."""
        return config.infer_base_url(
            host_header=self.headers.get("Host"),
            forwarded_proto=self.headers.get("X-Forwarded-Proto"),
            trust_forwarded_proto=config.is_trusted_proxy(self._get_peer_ip()),
        )

    def _check_admin_origin(self, path: str) -> bool:
        """CSRF guard for state-changing admin requests.

        Origin (preferred) or Referer, when sent, must be http(s) and match the
        Host header or the inferred base URL's netloc; otherwise respond 403.
        Requests carrying neither header (non-browser clients) pass; they are
        still protected by the session cookie requirement.
        """
        origin = (self.headers.get("Origin") or "").strip()
        referer = (self.headers.get("Referer") or "").strip()
        source = origin or referer
        if not source:
            return True

        parsed = urllib.parse.urlsplit(source)
        if parsed.scheme.lower() not in ("http", "https") or not parsed.netloc:
            self._send_error_json(403, "Cross-origin request blocked.", path)
            return False

        source_host = parsed.netloc.lower()
        expected_hosts: set[str] = set()
        host_hdr = (self.headers.get("Host") or "").strip().lower()
        if host_hdr:
            expected_hosts.add(host_hdr)
        base_netloc = urllib.parse.urlsplit(self._get_base_url()).netloc.lower()
        if base_netloc:
            expected_hosts.add(base_netloc)

        if source_host not in expected_hosts:
            self._send_error_json(403, "Cross-origin request blocked.", path)
            return False
        return True

    def _get_session_token(self) -> str:
        raw_cookie = self.headers.get("Cookie", "")
        if not raw_cookie:
            return ""
        jar = cookies.SimpleCookie()
        try:
            jar.load(raw_cookie)
        except cookies.CookieError:
            return ""
        morsel = jar.get(SESSION_COOKIE_NAME)
        return morsel.value if morsel is not None else ""

    def _require_admin(self, path: str) -> dict[str, Any] | None:
        token = self._get_session_token()
        if not token:
            self._send_error_json(401, "Authentication required.", path)
            return None
        conn = get_connection(self.server.db_path)
        try:
            user = get_session_user(conn, token)
        finally:
            conn.close()
        if user is None:
            self._send_error_json(401, "Invalid or expired session.", path)
            return None
        return user

    def _allow_admin_write(self, path: str) -> bool:
        """Public demo servers expose a known admin password, so admin writes are refused."""
        if config.is_public_demo():
            self._send_error_json(403, _PUBLIC_DEMO_READONLY_MSG, path)
            return False
        return True

    def _serve_static_file(
        self,
        rel_path: str,
        route_path: str,
        content_type_override: str | None = None,
    ) -> bool:
        base_dir = self.server.static_dir.resolve()
        target = (base_dir / rel_path.lstrip("/")).resolve()
        if not target.is_relative_to(base_dir) or not target.is_file():
            return False

        ctype = content_type_override
        if ctype is None:
            guessed, _ = mimetypes.guess_type(str(target))
            ctype = guessed or "application/octet-stream"
            if ctype.startswith("text/") or ctype in (
                "application/javascript",
                "application/json",
            ):
                ctype = f"{ctype}; charset=utf-8"

        data = target.read_bytes()
        self._send_bytes(200, data, ctype, route_path)
        return True

    # --- HTTP Method Dispatch ---

    def do_OPTIONS(self) -> None:
        path = urllib.parse.urlsplit(self.path).path
        if self._is_cors_route(path):
            self.send_response(204)
            self._send_security_and_cors_headers(path)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        self.send_response(405)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_HEAD(self) -> None:
        self.do_GET()

    def _dispatch_with_error_guard(self, handler: Any) -> None:
        path = urllib.parse.urlsplit(self.path).path
        try:
            handler()
        except Exception:
            logger.exception("Unhandled error in %s %s", self.command, path)
            try:
                self._send_error_json(500, "Internal server error.", path)
            except Exception:
                pass

    def do_GET(self) -> None:
        self._dispatch_with_error_guard(self._handle_do_get)

    def _handle_do_get(self) -> None:
        parsed = urllib.parse.urlsplit(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)

        # Static HTML & asset routes
        if path == "/":
            if not self._serve_static_file("landing.html", path, "text/html; charset=utf-8"):
                self._send_error_json(404, "landing.html not found.", path)
            return

        if path == "/admin":
            admin_file = (self.server.static_dir / "admin.html").resolve()
            if not admin_file.is_file():
                self._send_error_json(404, "admin.html not found.", path)
                return
            html_text = admin_file.read_text(encoding="utf-8")
            demo_flag = "true" if config.is_demo_mode() else "false"
            inject = f"<script>window.__DEVISMTL_DEMO_MODE__ = {demo_flag};</script>"
            if "</head>" in html_text:
                html_text = html_text.replace("</head>", f"{inject}\n</head>", 1)
            else:
                html_text = inject + html_text
            self._send_bytes(200, html_text.encode("utf-8"), "text/html; charset=utf-8", path)
            return

        if path == "/demo-hosts":
            if not self._serve_static_file("demo-hosts.html", path, "text/html; charset=utf-8"):
                self._send_error_json(404, "demo-hosts.html not found.", path)
            return

        if path == "/simulator":
            if not self._serve_static_file("simulator.html", path, "text/html; charset=utf-8"):
                self._send_error_json(404, "simulator.html not found.", path)
            return

        if path in ("/privacy", "/confidentialite", "/terms", "/conditions"):
            page = "privacy.html" if path in ("/privacy", "/confidentialite") else "terms.html"
            if not self._serve_static_file(page, path, "text/html; charset=utf-8"):
                self._send_error_json(404, f"{page} not found.", path)
            return

        if path == "/checkout":
            if not self._serve_static_file("checkout.html", path, "text/html; charset=utf-8"):
                self._send_error_json(404, "checkout.html not found.", path)
            return

        if path == "/widget.js":
            self._serve_widget_js(path)
            return

        if path in ("/admin.css", "/admin.js"):
            if not self._serve_static_file(path.lstrip("/"), path):
                self._send_error_json(404, f"{path} not found.", path)
            return

        if path.startswith("/static/"):
            rel = path[len("/static/") :]
            if not self._serve_static_file(rel, path):
                self._send_error_json(404, "Static asset not found.", path)
            return

        m_embed = re.fullmatch(r"/(?:embed|q)/([a-zA-Z0-9_-]+)", path)
        if m_embed:
            if not self._serve_static_file("embed.html", path, "text/html; charset=utf-8"):
                self._send_error_json(404, "embed.html not found.", path)
            return

        m_optout = re.fullmatch(r"/optout/([a-zA-Z0-9_-]+)", path)
        if m_optout:
            self._handle_optout_page(m_optout.group(1), path)
            return

        m_quote_doc = re.fullmatch(r"/quote/([a-zA-Z0-9_-]+)", path)
        if m_quote_doc:
            self._handle_quote_pdf_page(m_quote_doc.group(1), query, path)
            return

        m_order_doc = re.fullmatch(r"/order/([a-zA-Z0-9_-]+)", path)
        if m_order_doc:
            self._handle_order_page(m_order_doc.group(1), query, path)
            return

        # Public APIs
        if path == "/api/public/health":
            try:
                conn = get_connection(self.server.db_path)
                try:
                    conn.execute("SELECT 1 FROM users LIMIT 1").fetchall()
                finally:
                    conn.close()
            except Exception:
                logger.exception("Health check: database unavailable")
                self._send_json(503, {"ok": False, "service": "DevisMTL", "db": "unavailable"}, path)
                return
            self._send_json(
                200,
                {
                    "ok": True,
                    "db": "ok",
                    "public_demo": config.is_public_demo(),
                    "service": "DevisMTL",
                    "version": "1.1.0",
                    "demo_mode": config.is_demo_mode(),
                },
                path,
            )
            return

        if path == "/api/public/postal-directory":
            q_str = (query.get("q") or [""])[0]
            zone_id = (query.get("zone") or [""])[0]
            try:
                limit = int((query.get("limit") or ["40"])[0])
            except ValueError:
                limit = 40
            payload = search_quebec_postal_directory(q_str, zone_id, limit)
            payload["summary"] = get_postal_coverage_summary()
            self._send_json(200, payload, path)
            return

        if path == "/api/public/plans":
            self._send_json(
                200,
                {
                    "plans": list_saas_plans(),
                    "setup_addon_cents": SETUP_ADDON_CENTS,
                    "stripe_configured": is_stripe_configured(),
                    "demo_mode": config.is_demo_mode(),
                    "presets": [
                        {
                            "id": p["id"],
                            "icon": p["icon"],
                            "name_fr": p["name_fr"],
                            "name_en": p["name_en"],
                            "brand_color": p["brand_color"],
                        }
                        for p in list_presets()
                    ],
                    "coverage_scopes": list(ZONE_SCOPE_PRESETS.values()),
                },
                path,
            )
            return

        m_pub_cfg = re.fullmatch(r"/api/public/tenants/([a-zA-Z0-9_-]+)/config", path)
        if m_pub_cfg:
            self._handle_public_tenant_config(m_pub_cfg.group(1), path)
            return

        m_quote_photo = re.fullmatch(
            r"/api/public/quotes/([a-zA-Z0-9_-]+)/photos/([^/]+)", path
        )
        if m_quote_photo:
            self._handle_get_quote_photo(
                m_quote_photo.group(1), m_quote_photo.group(2), query, path
            )
            return

        # Auth APIs
        if path == "/api/auth/me":
            self._handle_auth_me(path)
            return

        # Admin APIs
        if path.startswith("/api/admin/"):
            if self._require_admin(path) is None:
                return
            self._dispatch_admin_get(path, query)
            return

        self._send_error_json(404, "Not found.", path)

    def do_POST(self) -> None:
        self._dispatch_with_error_guard(self._handle_do_post)

    def _handle_do_post(self) -> None:
        path = urllib.parse.urlsplit(self.path).path

        # Public APIs
        if path.startswith("/api/public/") and path != "/api/public/stripe-webhook":
            if not self.server.public_rate_limiter.allow(self._get_client_ip()):
                self._send_error_json(429, "Too many requests. Please slow down.", path)
                return

        if path == "/api/public/postal-check":
            self._handle_global_postal_check(path)
            return

        if path == "/api/public/checkout/preview":
            self._handle_checkout_preview(path)
            return

        if path == "/api/public/checkout":
            self._handle_public_checkout(path)
            return

        if path == "/api/public/stripe-webhook":
            self._handle_stripe_webhook(path)
            return

        m_postal = re.fullmatch(r"/api/public/tenants/([a-zA-Z0-9_-]+)/postal-check", path)
        if m_postal:
            self._handle_postal_check(m_postal.group(1), path)
            return

        m_calc = re.fullmatch(r"/api/public/tenants/([a-zA-Z0-9_-]+)/calculate", path)
        if m_calc:
            self._handle_calculate(m_calc.group(1), path)
            return

        m_leads = re.fullmatch(r"/api/public/tenants/([a-zA-Z0-9_-]+)/leads", path)
        if m_leads:
            self._handle_create_lead(m_leads.group(1), path)
            return

        m_events = re.fullmatch(r"/api/public/tenants/([a-zA-Z0-9_-]+)/events", path)
        if m_events:
            self._handle_record_event(m_events.group(1), path)
            return

        m_optout_api = re.fullmatch(r"/api/public/optout/([a-zA-Z0-9_-]+)", path)
        if m_optout_api:
            self._handle_optout_api(m_optout_api.group(1), path)
            return

        # Auth APIs
        if path == "/api/auth/login":
            self._handle_auth_login(path)
            return

        if path == "/api/auth/logout":
            self._handle_auth_logout(path)
            return

        # Admin APIs
        if path.startswith("/api/admin/"):
            if not self._check_admin_origin(path):
                return
            if self._require_admin(path) is None or not self._allow_admin_write(path):
                return
            self._dispatch_admin_post(path)
            return

        self._send_error_json(404, "Not found.", path)

    def do_PUT(self) -> None:
        self._dispatch_with_error_guard(self._handle_do_put)

    def _handle_do_put(self) -> None:
        path = urllib.parse.urlsplit(self.path).path
        if path.startswith("/api/admin/"):
            if not self._check_admin_origin(path):
                return
            if self._require_admin(path) is None or not self._allow_admin_write(path):
                return
            self._dispatch_admin_put(path)
            return
        self._send_error_json(404, "Not found.", path)

    def do_PATCH(self) -> None:
        self._dispatch_with_error_guard(self._handle_do_patch)

    def _handle_do_patch(self) -> None:
        path = urllib.parse.urlsplit(self.path).path
        if path.startswith("/api/admin/"):
            if not self._check_admin_origin(path):
                return
            if self._require_admin(path) is None or not self._allow_admin_write(path):
                return
            self._dispatch_admin_patch(path)
            return
        self._send_error_json(404, "Not found.", path)

    def do_DELETE(self) -> None:
        self._dispatch_with_error_guard(self._handle_do_delete)

    def _handle_do_delete(self) -> None:
        path = urllib.parse.urlsplit(self.path).path
        if path.startswith("/api/admin/"):
            if not self._check_admin_origin(path):
                return
            if self._require_admin(path) is None or not self._allow_admin_write(path):
                return
            self._dispatch_admin_delete(path)
            return
        self._send_error_json(404, "Not found.", path)

    # --- Public Handlers ---

    def _serve_widget_js(self, path: str) -> None:
        base_dir = self.server.static_dir.resolve()
        target = (base_dir / "widget.js").resolve()
        if not target.is_relative_to(base_dir) or not target.is_file():
            self._send_error_json(404, "widget.js not found.", path)
            return

        raw_data = target.read_bytes()
        digest = hashlib.sha256(raw_data).hexdigest()[:16]

        accept_enc = self.headers.get("Accept-Encoding", "")
        accepted = {
            part.split(";", 1)[0].strip().lower()
            for part in accept_enc.split(",")
            if part.strip()
        }
        use_gzip = "gzip" in accepted
        etag = f'"{digest}-gzip"' if use_gzip else f'"{digest}"'

        if_none_match = self.headers.get("If-None-Match", "").strip()
        if if_none_match:
            candidates = [t.strip() for t in if_none_match.split(",")]
            if "*" in candidates or etag in candidates or f"W/{etag}" in candidates:
                self.send_response(304)
                self._send_security_and_cors_headers(path)
                self.send_header("ETag", etag)
                self.send_header("Cache-Control", "public, max-age=300")
                self.send_header("Vary", "Accept-Encoding")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return

        extra_headers: list[tuple[str, str]] = [
            ("ETag", etag),
            ("Cache-Control", "public, max-age=300"),
            ("Vary", "Accept-Encoding"),
        ]
        payload = raw_data
        if use_gzip:
            payload = gzip.compress(raw_data, compresslevel=6)
            extra_headers.append(("Content-Encoding", "gzip"))

        self._send_bytes(
            200,
            payload,
            "application/javascript; charset=utf-8",
            path,
            extra_headers=extra_headers,
        )

    def _parse_photos(self, raw_photos: Any) -> list[tuple[dict[str, Any], bytes]]:
        if raw_photos is None:
            return []
        if not isinstance(raw_photos, list):
            raise ValueError("photos must be a list.")
        if len(raw_photos) > _MAX_PHOTOS_COUNT:
            raise ValueError(f"Maximum {_MAX_PHOTOS_COUNT} photos allowed.")

        parsed: list[tuple[dict[str, Any], bytes]] = []
        for item in raw_photos:
            if not isinstance(item, dict):
                raise ValueError("Each photo entry must be an object.")
            data_url = str(item.get("data_url") or "").strip()
            m = _DATA_URL_RE.fullmatch(data_url)
            if not m:
                raise ValueError("Invalid photo data_url format.")
            declared_fmt = m.group(1).lower()
            b64_clean = re.sub(r"\s+", "", m.group(2))
            try:
                raw_bytes = base64.b64decode(b64_clean, validate=True)
            except (binascii.Error, ValueError) as exc:
                raise ValueError("Invalid base64 image payload.") from exc

            if len(raw_bytes) == 0:
                raise ValueError("Empty photo payload.")
            if len(raw_bytes) > _MAX_PHOTO_BYTES:
                raise ValueError("Photo exceeds 2 MB size limit.")

            if declared_fmt in ("jpeg", "jpg") and raw_bytes.startswith(b"\xff\xd8\xff"):
                ext, mime = "jpg", "image/jpeg"
            elif declared_fmt == "png" and raw_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
                ext, mime = "png", "image/png"
            elif (
                declared_fmt == "webp"
                and len(raw_bytes) >= 12
                and raw_bytes[:4] == b"RIFF"
                and raw_bytes[8:12] == b"WEBP"
            ):
                ext, mime = "webp", "image/webp"
            else:
                raise ValueError("Photo bytes do not match declared image format.")

            photo_id = uuid.uuid4().hex[:16]
            stored_name = f"{photo_id}.{ext}"
            orig_name = Path(str(item.get("filename") or f"photo.{ext}")).name[:120]
            if not orig_name:
                orig_name = f"photo.{ext}"
            meta = {
                "id": photo_id,
                "filename": orig_name,
                "stored_name": stored_name,
                "mime_type": mime,
                "size_bytes": len(raw_bytes),
            }
            parsed.append((meta, raw_bytes))
        return parsed

    def _is_authorized_for_lead(
        self, conn: Any, lead: dict[str, Any], query: dict[str, list[str]]
    ) -> bool:
        token = (query.get("token") or [""])[0].strip()
        if token and hmac.compare_digest(token, str(lead["optout_token"])):
            return True
        sess_token = self._get_session_token()
        if sess_token and get_session_user(conn, sess_token) is not None:
            return True
        return False

    def _handle_public_tenant_config(self, slug: str, path: str) -> None:
        conn = get_connection(self.server.db_path)
        try:
            tenant = get_tenant_by_slug(conn, slug)
        finally:
            conn.close()

        if tenant is None:
            self._send_error_json(404, "Tenant not found.", path)
            return

        public_cfg = {
            "slug": tenant["slug"],
            "business_name": tenant["business_name"],
            "name_fr": tenant["name_fr"],
            "name_en": tenant["name_en"],
            "industry": tenant["industry"],
            "phone": tenant["phone"],
            "email": tenant["email"],
            "website": tenant["website"],
            "booking_url": tenant["booking_url"],
            "brand_color": tenant["brand_color"],
            "default_lang": tenant["default_lang"],
            "branding": tenant["branding"],
            "consent": tenant["consent"],
            "services": tenant["services"],
            "zones": tenant["zones"],
            "tiers": tenant["tiers"],
            "tax": tenant["tax"],
            # Lets the widget warn visitors that a public demo shares what they type.
            "public_demo": config.is_public_demo(),
        }
        self._send_json(200, public_cfg, path)

    def _build_zone_enabled_list(self, scope: str) -> list[dict[str, Any]]:
        preset = ZONE_SCOPE_PRESETS.get(scope, ZONE_SCOPE_PRESETS["all_quebec"])
        enabled_ids = set(preset["enabled_zones"])
        from app.presets import DEFAULT_ZONES
        from copy import deepcopy

        zones = deepcopy(DEFAULT_ZONES)
        for z in zones:
            z["enabled"] = z["id"] in enabled_ids
        return zones

    def _build_embed_snippets(self, base_url: str, slug: str) -> dict[str, str]:
        clean = (base_url or "").rstrip("/")
        return {
            "floating": f'<script src="{clean}/widget.js" data-tenant="{slug}" async></script>',
            "inline": f'<div data-devis-mtl-inline data-tenant="{slug}"></div>\n<script src="{clean}/widget.js" async></script>',
            "iframe": f'<iframe src="{clean}/embed/{slug}" style="width:100%;border:0;min-height:620px;" loading="lazy"></iframe>',
            "direct_url": f"{clean}/q/{slug}",
        }

    def _validate_tenant_urls_and_color(self, body: dict[str, Any]) -> str | None:
        if "webhook_url" in body:
            wh = str(body.get("webhook_url") or "").strip()
            if wh:
                ok, reason = validate_public_http_url(wh, resolve_dns=True)
                if not ok:
                    return f"Invalid webhook_url: {reason}"
        for field in ("website", "booking_url"):
            if field in body:
                url_val = str(body.get(field) or "").strip()
                if url_val:
                    ok, reason = validate_http_url_syntax(url_val)
                    if not ok:
                        return f"Invalid {field}: {reason}"
        if "brand_color" in body:
            color = str(body.get("brand_color") or "").strip()
            if color and not is_safe_hex_color(color):
                return "Invalid brand_color. Expected hex format like #0F766E."
        return None

    def _provision_tenant_and_order(
        self,
        body: dict[str, Any],
        default_status: str = "paid",
        default_provider: str = "instant",
        allow_status_override: bool = False,
    ) -> dict[str, Any]:
        plan_id = str(body.get("plan_id") or "pro").strip().lower()
        billing_cycle = str(body.get("billing_cycle") or "monthly").strip().lower()
        setup_addon = bool(body.get("setup_addon", False))
        promo_code = str(body.get("promo_code") or "").strip()
        lang = "en" if str(body.get("lang") or "fr").lower().startswith("en") else "fr"

        business_name = str(body.get("business_name") or "").strip()
        customer_name = str(body.get("customer_name") or "").strip()
        customer_email = str(body.get("customer_email") or "").strip()
        customer_phone = str(body.get("customer_phone") or "").strip()
        industry = str(body.get("industry") or "cleaning").strip()
        coverage_scope = str(body.get("coverage_scope") or "all_quebec").strip()
        if coverage_scope not in ZONE_SCOPE_PRESETS:
            coverage_scope = "all_quebec"
        billing_postal = str(body.get("billing_postal_code") or "").strip()
        brand_color = str(body.get("brand_color") or "").strip()
        theme = "dark" if str(body.get("theme") or "light").strip() == "dark" else "light"
        rbq_number = str(body.get("rbq_number") or "").strip()
        website = str(body.get("website") or "").strip()
        notes = str(body.get("notes") or "").strip()

        if not business_name or not customer_name or not customer_email:
            raise ValueError("business_name, customer_name, and customer_email are required.")
        if len(business_name) > 120 or len(customer_name) > 120:
            raise ValueError("business_name and customer_name must be 120 characters or fewer.")
        if len(customer_email) > 254 or "@" not in customer_email or "." not in customer_email.split("@", 1)[-1]:
            raise ValueError("Invalid customer_email format.")
        if len(customer_phone) > 40 or len(rbq_number) > 40 or len(promo_code) > 40 or len(notes) > 1000:
            raise ValueError("Input field exceeds maximum allowed length.")
        if website:
            if len(website) > 500:
                raise ValueError("website must be 500 characters or fewer.")
            ok_web, web_reason = validate_http_url_syntax(website)
            if not ok_web:
                raise ValueError(f"Invalid website URL: {web_reason}")

        pricing = calculate_checkout_totals(
            plan_id,
            billing_cycle=billing_cycle,
            setup_addon=setup_addon,
            promo_code=promo_code,
            lang=lang,
        )
        norm_postal, region_label = (
            resolve_billing_region(billing_postal, lang=lang)
            if billing_postal
            else ("", "")
        )
        if billing_postal and not norm_postal:
            raise ValueError("Invalid billing_postal_code.")

        preset_info = get_preset(industry)
        resolved_color = (
            brand_color
            if (brand_color and is_safe_hex_color(brand_color))
            else str(preset_info.get("brand_color") or "#0F766E")
        )
        zones = self._build_zone_enabled_list(coverage_scope)
        cfg = build_default_tenant_config(industry)
        cfg["zones"] = zones
        cfg["website"] = website
        cfg["branding"] = {
            "primary_color": resolved_color,
            "theme": theme,
            "rbq_number": rbq_number,
            "hide_branding": plan_id in ("pro", "multi") and bool(body.get("hide_branding", False)),
        }

        if allow_status_override:
            payment_status = str(body.get("payment_status") or default_status).strip()
            if payment_status not in VALID_ORDER_STATUSES:
                payment_status = default_status
            payment_provider = str(body.get("payment_provider") or default_provider).strip()
        else:
            payment_status = default_status
            payment_provider = default_provider

        conn = get_connection(self.server.db_path)
        try:
            slug = ensure_unique_slug(conn, str(body.get("slug") or business_name))
            tenant = create_tenant(
                conn,
                {
                    "slug": slug,
                    "business_name": business_name,
                    "name_fr": business_name,
                    "name_en": business_name,
                    "industry": industry,
                    "phone": customer_phone,
                    "email": customer_email,
                    "website": website,
                    "brand_color": resolved_color,
                    "default_lang": lang,
                    "config": cfg,
                },
                commit=False,
            )
            order = create_order(
                conn,
                {
                    "tenant_id": tenant["id"],
                    "tenant_slug": tenant["slug"],
                    "plan_id": pricing["plan_id"],
                    "billing_cycle": pricing["billing_cycle"],
                    "setup_addon": pricing["setup_addon"],
                    "promo_code": pricing["promo_code"],
                    "subtotal_cents": pricing["subtotal_cents"],
                    "tps_cents": pricing["tps_cents"],
                    "tvq_cents": pricing["tvq_cents"],
                    "total_cents": pricing["total_cents"],
                    "customer_name": customer_name,
                    "customer_email": customer_email,
                    "customer_phone": customer_phone,
                    "business_name": business_name,
                    "billing_postal_code": norm_postal or billing_postal,
                    "billing_region": region_label,
                    "coverage_scope": coverage_scope,
                    "lang": lang,
                    "payment_provider": payment_provider,
                    "payment_status": payment_status,
                    "license_key": generate_license_key(),
                    "notes": notes,
                },
                commit=False,
            )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

        base_url = self._get_base_url()
        return {
            "order": order,
            "tenant": tenant,
            "pricing": pricing,
            "invoice_url": f"{base_url}/order/{order['order_number']}?token={order['access_token']}",
            "direct_quote_url": f"{base_url}/q/{tenant['slug']}",
            "simulator_url": f"{base_url}/simulator?tenant={tenant['slug']}",
            "embed_snippets": self._build_embed_snippets(base_url, tenant["slug"]),
        }

    def _handle_global_postal_check(self, path: str) -> None:
        try:
            body = self._read_json_body()
        except ValueError as exc:
            self._send_error_json(400, str(exc), path)
            return

        postal_info = detect_montreal_zone(str(body.get("postal_code", "")))
        scope = str(body.get("coverage_scope") or "all_quebec").strip()
        zones = self._build_zone_enabled_list(scope)
        serviced, surcharge_cents = resolve_tenant_postal_zone({"zones": zones}, postal_info)
        self._send_json(
            200,
            {
                **postal_info,
                "normalized": postal_info.get("postal_code", ""),
                "serviced": serviced,
                "surcharge_cents": surcharge_cents,
                "surcharge_fr": format_cad(surcharge_cents, "fr"),
                "surcharge_en": format_cad(surcharge_cents, "en"),
            },
            path,
        )

    def _handle_checkout_preview(self, path: str) -> None:
        try:
            body = self._read_json_body()
        except ValueError as exc:
            self._send_error_json(400, str(exc), path)
            return

        lang = "en" if str(body.get("lang") or "fr").lower().startswith("en") else "fr"
        try:
            pricing = calculate_checkout_totals(
                str(body.get("plan_id") or "pro"),
                billing_cycle=str(body.get("billing_cycle") or "monthly"),
                setup_addon=bool(body.get("setup_addon", False)),
                promo_code=str(body.get("promo_code") or ""),
                lang=lang,
            )
        except ValueError as exc:
            self._send_error_json(400, str(exc), path)
            return

        postal = str(body.get("billing_postal_code") or "").strip()
        norm_postal, region_label = resolve_billing_region(postal, lang=lang) if postal else ("", "")
        self._send_json(
            200,
            {
                **pricing,
                "billing_postal_code": norm_postal,
                "billing_region": region_label,
                "postal_valid": bool(norm_postal) if postal else True,
            },
            path,
        )

    def _handle_public_checkout(self, path: str) -> None:
        if not self.server.checkout_rate_limiter.allow(self._get_client_ip()):
            self._send_error_json(429, "Too many checkout requests. Please try again later.", path)
            return

        try:
            body = self._read_json_body()
        except ValueError as exc:
            self._send_error_json(400, str(exc), path)
            return

        for hp_key in ("hp_field", "honeypot", "_hp", "website_confirm"):
            if str(body.get(hp_key) or "").strip():
                self._send_error_json(400, "Invalid submission.", path)
                return

        stripe_ready = is_stripe_configured()
        demo_ready = config.is_demo_mode()
        default_method = "stripe" if stripe_ready else ("instant" if demo_ready else "invoice")
        payment_method = str(body.get("payment_method") or default_method).strip().lower()
        if payment_method not in ("instant", "invoice", "stripe"):
            self._send_error_json(400, "Invalid payment_method. Expected instant, invoice, or stripe.", path)
            return
        if payment_method == "instant" and (stripe_ready or not demo_ready):
            self._send_error_json(
                400,
                "Instant activation is unavailable; please select stripe or invoice.",
                path,
            )
            return

        use_stripe = payment_method == "stripe" and stripe_ready
        if use_stripe:
            default_status, default_provider = "pending", "stripe"
        elif payment_method == "instant":
            default_status, default_provider = "paid", "instant_activation"
        else:
            default_status, default_provider = "pending", "invoice"

        try:
            result = self._provision_tenant_and_order(
                body,
                default_status=default_status,
                default_provider=default_provider,
                allow_status_override=False,
            )
        except ValueError as exc:
            self._send_error_json(400, str(exc), path)
            return

        checkout_url = ""
        if use_stripe:
            base_url = self._get_base_url()
            order = result["order"]
            try:
                session = create_stripe_checkout_session(
                    order,
                    result["pricing"],
                    success_url=f"{result['invoice_url']}&stripe_status=success",
                    cancel_url=f"{base_url}/checkout?cancelled=1&plan={order['plan_id']}",
                )
                checkout_url = session.get("checkout_url", "")
                if session.get("session_id"):
                    conn = get_connection(self.server.db_path)
                    try:
                        updated = update_order_status(
                            conn,
                            order["order_number"],
                            "pending",
                            stripe_session_id=session["session_id"],
                        )
                        if updated:
                            result["order"] = updated
                    finally:
                        conn.close()
            except Exception as exc:
                print(
                    f"[DevisMTL] Stripe checkout error for {order['order_number']}: {exc}",
                    file=sys.stderr,
                )
                self._send_error_json(
                    502,
                    "Payment gateway error. Please retry or choose invoice.",
                    path,
                )
                return

        self._send_json(
            201,
            {
                "ok": True,
                **result,
                "checkout_url": checkout_url,
            },
            path,
        )

    def _handle_stripe_webhook(self, path: str) -> None:
        webhook_secret = os.environ.get(
            "STRIPE_WEBHOOK_SECRET", config.STRIPE_WEBHOOK_SECRET
        ).strip()
        if not webhook_secret:
            self._send_error_json(503, "Stripe webhook secret is not configured.", path)
            return

        raw_len = self.headers.get("Content-Length", "0")
        try:
            length = int(raw_len)
        except ValueError:
            self._send_error_json(400, "Invalid Content-Length.", path)
            return
        if length <= 0 or length > _MAX_JSON_BODY_BYTES:
            self._send_error_json(400, "Invalid webhook payload size.", path)
            return
        raw_bytes = self.rfile.read(length)

        sig = self.headers.get("Stripe-Signature", "")
        if not verify_stripe_signature(raw_bytes, sig, webhook_secret, tolerance_seconds=300):
            self._send_error_json(400, "Invalid Stripe-Signature.", path)
            return

        try:
            event = json.loads(raw_bytes.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._send_error_json(400, "Malformed JSON payload.", path)
            return

        if event.get("type") == "checkout.session.completed":
            obj = (event.get("data") or {}).get("object") or {}
            if obj.get("payment_status") == "paid":
                order_number = str(
                    (obj.get("metadata") or {}).get("order_number")
                    or obj.get("client_reference_id")
                    or ""
                ).strip()
                if order_number:
                    conn = get_connection(self.server.db_path)
                    try:
                        order = get_order_by_number(conn, order_number)
                        if order is not None and order["payment_status"] != "paid":
                            amount_ok = True
                            if obj.get("amount_total") is not None:
                                try:
                                    amount_ok = int(obj["amount_total"]) == int(order["total_cents"])
                                except (ValueError, TypeError):
                                    amount_ok = False
                            session_ok = True
                            expected_sid = str(order.get("stripe_session_id") or "")
                            incoming_sid = str(obj.get("id") or "")
                            if expected_sid:
                                session_ok = bool(incoming_sid) and hmac.compare_digest(
                                    expected_sid, incoming_sid
                                )
                            if amount_ok and session_ok:
                                update_order_status(
                                    conn,
                                    order_number,
                                    "paid",
                                    stripe_session_id=incoming_sid,
                                    stripe_customer_id=str(obj.get("customer") or ""),
                                )
                    finally:
                        conn.close()

        self._send_json(200, {"received": True}, path)

    def _handle_order_page(
        self, order_number: str, query: dict[str, list[str]], path: str
    ) -> None:
        token = (query.get("token") or [""])[0].strip()
        conn = get_connection(self.server.db_path)
        try:
            order = get_order_by_number(conn, order_number)
            if order is None:
                self._send_error_json(404, "Order not found.", path)
                return
            authorized = False
            if token and hmac.compare_digest(token, str(order["access_token"])):
                authorized = True
            else:
                sess_token = self._get_session_token()
                if sess_token and get_session_user(conn, sess_token) is not None:
                    authorized = True
            if not authorized:
                self._send_error_json(403, "Forbidden.", path)
                return
            tenant = (
                get_tenant_by_slug(conn, order["tenant_slug"])
                if order.get("tenant_slug")
                else None
            )
        finally:
            conn.close()

        base_url = self._get_base_url()
        plan = SAAS_PLANS.get(order["plan_id"], SAAS_PLANS["pro"])
        payload = {
            "order": order,
            "plan": plan,
            "tenant": {
                "slug": tenant["slug"],
                "business_name": tenant["business_name"],
                "industry": tenant["industry"],
                "default_lang": tenant["default_lang"],
            }
            if tenant
            else None,
            "embed_snippets": self._build_embed_snippets(
                base_url, order["tenant_slug"] or "menage-montreal"
            ),
            "simulator_url": f"{base_url}/simulator?tenant={order['tenant_slug']}",
        }
        safe_json = _safe_inline_json(payload)
        inject = f"<script>window.__DEVISMTL_ORDER_DOC__ = {safe_json};</script>"

        order_file = (self.server.static_dir / "order.html").resolve()
        if order_file.is_file():
            html_text = order_file.read_text(encoding="utf-8")
            if "</head>" in html_text:
                html_text = html_text.replace("</head>", f"{inject}\n</head>", 1)
            else:
                html_text = inject + html_text
            self._send_bytes(200, html_text.encode("utf-8"), "text/html; charset=utf-8", path)
            return

        safe_num = sanitize_html_text(order["order_number"])
        self._send_bytes(
            200,
            f"<!doctype html><html><head>{inject}</head><body><h1>Commande {safe_num}</h1></body></html>".encode("utf-8"),
            "text/html; charset=utf-8",
            path,
        )

    def _handle_postal_check(self, slug: str, path: str) -> None:
        try:
            body = self._read_json_body()
        except ValueError as exc:
            self._send_error_json(400, str(exc), path)
            return

        conn = get_connection(self.server.db_path)
        try:
            tenant = get_tenant_by_slug(conn, slug)
        finally:
            conn.close()

        if tenant is None:
            self._send_error_json(404, "Tenant not found.", path)
            return

        postal_info = detect_montreal_zone(str(body.get("postal_code", "")))
        serviced, surcharge_cents = resolve_tenant_postal_zone(tenant["config"], postal_info)

        resp = {
            **postal_info,
            "normalized": postal_info.get("postal_code", ""),
            "serviced": serviced,
            "surcharge_cents": surcharge_cents,
            "surcharge_fr": format_cad(surcharge_cents, "fr"),
            "surcharge_en": format_cad(surcharge_cents, "en"),
        }
        self._send_json(200, resp, path)

    def _handle_calculate(self, slug: str, path: str) -> None:
        try:
            body = self._read_json_body()
        except ValueError as exc:
            self._send_error_json(400, str(exc), path)
            return

        conn = get_connection(self.server.db_path)
        try:
            tenant = get_tenant_by_slug(conn, slug)
        finally:
            conn.close()

        if tenant is None:
            self._send_error_json(404, "Tenant not found.", path)
            return

        service_id = str(body.get("service_id", "")).strip()
        if not service_id:
            self._send_error_json(400, "service_id is required.", path)
            return

        try:
            quote = calculate_quote(
                tenant["config"],
                service_id,
                body.get("answers"),
                body.get("addons"),
                str(body.get("postal_code", "")),
                lang=str(body.get("lang") or tenant["default_lang"] or "fr"),
                package_tier=body.get("package_tier"),
            )
        except ValueError as exc:
            self._send_error_json(400, str(exc), path)
            return

        self._send_json(200, quote, path)

    def _handle_create_lead(self, slug: str, path: str) -> None:
        client_ip = self._get_client_ip()
        if not self.server.rate_limiter.allow(client_ip):
            self._send_error_json(
                429, "Too many quote requests. Please try again shortly.", path
            )
            return

        try:
            body = self._read_json_body(max_bytes=_MAX_LEAD_BODY_BYTES)
        except ValueError as exc:
            self._send_error_json(400, str(exc), path)
            return

        # Honeypot check
        for hp_key in ("website", "hp_field", "honeypot", "_hp"):
            if str(body.get(hp_key, "")).strip():
                self._send_error_json(400, "Invalid submission.", path)
                return

        if not bool(body.get("consent_granted")):
            self._send_error_json(
                400,
                "Consent is required before submitting (Quebec Law 25 / CASL).",
                path,
            )
            return

        customer_name = str(body.get("customer_name", "")).strip()
        customer_email = str(body.get("customer_email", "")).strip()
        customer_phone = str(body.get("customer_phone", "")).strip()
        service_id = str(body.get("service_id", "")).strip()
        postal_code = str(body.get("postal_code", "")).strip()
        notes = str(body.get("notes", "")).strip()
        source_channel = str(body.get("source_channel") or "inline").strip() or "inline"

        if not customer_name or not customer_email or not service_id or not postal_code:
            self._send_error_json(
                400,
                "customer_name, customer_email, service_id, and postal_code are required.",
                path,
            )
            return
        if (
            len(customer_email) > 254
            or "@" not in customer_email
            or "." not in customer_email.split("@", 1)[-1]
        ):
            self._send_error_json(400, "Invalid customer_email format.", path)
            return
        if len(customer_name) > 120 or len(customer_phone) > 40 or len(notes) > 2000:
            self._send_error_json(400, "Input field exceeds maximum allowed length.", path)
            return

        recipient_keys = [f"email:{customer_email.lower()}"]
        phone_digits = re.sub(r"\D", "", customer_phone)
        if phone_digits:
            recipient_keys.append(f"phone:{phone_digits[-10:]}")
        for key in recipient_keys:
            hashed = hash_ip(f"{slug}|{key}", self.server.secret_key)
            if not self.server.recipient_rate_limiter.allow(hashed):
                self._send_error_json(
                    429,
                    "Too many quote requests for this contact. Please try again tomorrow.",
                    path,
                )
                return

        try:
            parsed_photos = self._parse_photos(body.get("photos"))
        except ValueError as exc:
            self._send_error_json(400, str(exc), path)
            return

        conn = get_connection(self.server.db_path)
        try:
            tenant = get_tenant_by_slug(conn, slug)
            if tenant is None:
                self._send_error_json(404, "Tenant not found.", path)
                return

            lang = "en" if str(body.get("lang") or tenant["default_lang"]).lower().startswith("en") else "fr"
            try:
                quote = calculate_quote(
                    tenant["config"],
                    service_id,
                    body.get("answers"),
                    body.get("addons"),
                    postal_code,
                    lang=lang,
                    package_tier=body.get("package_tier"),
                )
            except ValueError as exc:
                self._send_error_json(400, str(exc), path)
                return

            if not quote["postal_info"].get("valid"):
                self._send_error_json(400, "Invalid Canadian postal code.", path)
                return

            photo_metas: list[dict[str, Any]] = []
            if parsed_photos:
                uploads_dir = (self.server.db_path.parent / "uploads" / slug).resolve()
                uploads_dir.mkdir(parents=True, exist_ok=True)
                for meta, raw_bytes in parsed_photos:
                    target = (uploads_dir / meta["stored_name"]).resolve()
                    if not target.is_relative_to(uploads_dir):
                        raise ValueError("Invalid upload path.")
                    target.write_bytes(raw_bytes)
                    photo_metas.append(meta)

            base_url = self._get_base_url()
            try:
                lead = insert_lead(
                    conn,
                    {
                        "tenant_id": tenant["id"],
                        "service_id": service_id,
                        "lang": lang,
                        "customer_name": customer_name,
                        "customer_email": customer_email,
                        "customer_phone": customer_phone,
                        "postal_code": quote["postal_info"]["postal_code"],
                        "answers": body.get("answers") or {},
                        "addons": body.get("addons") or [],
                        "quote": quote,
                        "package_tier": quote["package_tier"],
                        "photos": photo_metas,
                        "source_channel": source_channel,
                        "notes": notes,
                        "status": "new",
                        "consent_granted": True,
                        "consent_text": str(
                            body.get("consent_text")
                            or (
                                "J'accepte de recevoir mon estimation et les suivis (Loi 25 / LCAP)."
                                if lang == "fr"
                                else "I agree to receive my estimate and follow-ups (Law 25 / CASL)."
                            )
                        ),
                        "consent_ip_hash": hash_ip(client_ip, self.server.secret_key),
                    },
                )
                scheduled_count = schedule_lead_followups(conn, tenant, lead, base_url)
                conn.commit()
            except Exception:
                conn.rollback()
                raise
        finally:
            conn.close()

        # Immediately dispatch Step 0 / due notifications into outbox
        process_due_followups(
            self.server.db_path, tenant_id=tenant["id"], force_all=False
        )
        fire_webhook(tenant, "lead.created", {"lead": lead})

        optout_url = f"{base_url}/optout/{lead['optout_token']}"
        quote_pdf_url = f"{base_url}/quote/{lead['reference']}?token={lead['optout_token']}"
        resp_photos = [
            {
                "id": p["id"],
                "filename": p["filename"],
                "mime_type": p["mime_type"],
                "url": f"/api/public/quotes/{lead['reference']}/photos/{p['stored_name']}?token={lead['optout_token']}",
            }
            for p in lead.get("photos", [])
        ]
        self._send_json(
            201,
            {
                "id": lead["id"],
                "reference": lead["reference"],
                "quote": quote,
                "package_tier": lead["package_tier"],
                "photos": resp_photos,
                "quote_pdf_url": quote_pdf_url,
                "optout_url": optout_url,
                "scheduled_followups": scheduled_count,
            },
            path,
        )

    def _handle_record_event(self, slug: str, path: str) -> None:
        try:
            body = self._read_json_body()
        except ValueError as exc:
            self._send_error_json(400, str(exc), path)
            return

        event_type = str(body.get("event_type", "")).strip()
        if event_type not in _VALID_EVENT_TYPES:
            self._send_error_json(
                400,
                f"Invalid event_type. Expected one of {_VALID_EVENT_TYPES}.",
                path,
            )
            return

        conn = get_connection(self.server.db_path)
        try:
            tenant = get_tenant_by_slug(conn, slug)
            if tenant is None:
                self._send_error_json(404, "Tenant not found.", path)
                return
            record_widget_event(
                conn,
                int(tenant["id"]),
                event_type,
                channel=str(body.get("channel") or "inline")[:32],
                session_id=str(body.get("session_id") or "")[:128],
                source_url=str(body.get("source_url") or "")[:512],
            )
        finally:
            conn.close()

        self._send_json(201, {"ok": True}, path)

    def _handle_quote_pdf_page(
        self, reference: str, query: dict[str, list[str]], path: str
    ) -> None:
        conn = get_connection(self.server.db_path)
        try:
            lead = get_lead_by_reference(conn, reference)
            if lead is None:
                self._send_error_json(404, "Quote not found.", path)
                return
            if not self._is_authorized_for_lead(conn, lead, query):
                self._send_error_json(403, "Forbidden.", path)
                return
            tenant = get_tenant_by_id(conn, int(lead["tenant_id"]))
        finally:
            conn.close()

        if tenant is None:
            self._send_error_json(404, "Tenant not found.", path)
            return

        public_tenant = {
            "slug": tenant["slug"],
            "business_name": tenant["business_name"],
            "name_fr": tenant["name_fr"],
            "name_en": tenant["name_en"],
            "industry": tenant["industry"],
            "phone": tenant["phone"],
            "email": tenant["email"],
            "website": tenant["website"],
            "booking_url": tenant["booking_url"],
            "brand_color": tenant["brand_color"],
            "default_lang": tenant["default_lang"],
            "branding": tenant["branding"],
            "tax": tenant["tax"],
            "zones": tenant["zones"],
            "tiers": tenant["tiers"],
        }
        doc_photos = [
            {
                "id": p.get("id", ""),
                "filename": p.get("filename", ""),
                "stored_name": p.get("stored_name", ""),
                "mime_type": p.get("mime_type", ""),
                "size_bytes": p.get("size_bytes", 0),
                "url": f"/api/public/quotes/{lead['reference']}/photos/{p['stored_name']}?token={lead['optout_token']}",
            }
            for p in lead.get("photos", [])
            if p.get("stored_name")
        ]
        try:
            created_dt = datetime.fromisoformat(lead["created_at"])
            valid_until = (created_dt + timedelta(days=30)).isoformat()
        except (ValueError, TypeError):
            valid_until = ""

        doc_payload = {
            "tenant": public_tenant,
            "lead": lead,
            "quote": lead["quote"],
            "photos": doc_photos,
            "valid_until": valid_until,
        }
        safe_json = _safe_inline_json(doc_payload)
        inject = f"<script>window.__DEVISMTL_QUOTE_DOC__ = {safe_json};</script>"

        pdf_file = (self.server.static_dir / "quote-pdf.html").resolve()
        if pdf_file.is_file():
            html_text = pdf_file.read_text(encoding="utf-8")
            if "</head>" in html_text:
                html_text = html_text.replace("</head>", f"{inject}\n</head>", 1)
            elif "</body>" in html_text:
                html_text = html_text.replace("</body>", f"{inject}\n</body>", 1)
            else:
                html_text = inject + html_text
            self._send_bytes(200, html_text.encode("utf-8"), "text/html; charset=utf-8", path)
            return

        safe_ref = sanitize_html_text(lead["reference"])
        safe_biz = sanitize_html_text(tenant["name_fr"])
        fallback = (
            "<!doctype html><html lang='fr'><head><meta charset='utf-8'>"
            f"<title>Devis {safe_ref} — {safe_biz}</title>{inject}</head>"
            "<body style='font-family:sans-serif;padding:2rem'>"
            f"<h1>Devis {safe_ref}</h1><p>{safe_biz}</p>"
            "</body></html>"
        )
        self._send_bytes(200, fallback.encode("utf-8"), "text/html; charset=utf-8", path)

    def _handle_get_quote_photo(
        self,
        reference: str,
        stored_name: str,
        query: dict[str, list[str]],
        path: str,
    ) -> None:
        m_name = _STORED_NAME_RE.fullmatch(stored_name)
        if not m_name:
            self._send_error_json(400, "Invalid photo filename.", path)
            return
        ext = m_name.group(1)

        conn = get_connection(self.server.db_path)
        try:
            lead = get_lead_by_reference(conn, reference)
            if lead is None:
                self._send_error_json(404, "Quote not found.", path)
                return
            if not self._is_authorized_for_lead(conn, lead, query):
                self._send_error_json(403, "Forbidden.", path)
                return
            tenant = get_tenant_by_id(conn, int(lead["tenant_id"]))
        finally:
            conn.close()

        if tenant is None:
            self._send_error_json(404, "Tenant not found.", path)
            return

        lead_photo = next(
            (p for p in lead.get("photos", []) if p.get("stored_name") == stored_name),
            None,
        )
        if lead_photo is None:
            self._send_error_json(404, "Photo not found.", path)
            return

        uploads_dir = (self.server.db_path.parent / "uploads" / tenant["slug"]).resolve()
        target = (uploads_dir / stored_name).resolve()
        if not target.is_relative_to(uploads_dir) or not target.is_file():
            self._send_error_json(404, "Photo file not found.", path)
            return

        mime_type = str(lead_photo.get("mime_type") or _EXT_TO_MIME.get(ext, "application/octet-stream"))
        self._send_bytes(200, target.read_bytes(), mime_type, path)

    def _handle_optout_api(self, token: str, path: str) -> None:
        conn = get_connection(self.server.db_path)
        try:
            lead = mark_lead_opted_out(conn, token)
        finally:
            conn.close()

        if lead is None:
            self._send_error_json(404, "Opt-out token not found.", path)
            return

        self._send_json(
            200,
            {
                "ok": True,
                "reference": lead["reference"],
                "customer_email": lead["customer_email"],
                "opted_out_at": lead["opted_out_at"],
            },
            path,
        )

    def _handle_optout_page(self, token: str, path: str) -> None:
        conn = get_connection(self.server.db_path)
        try:
            lead = mark_lead_opted_out(conn, token)
        finally:
            conn.close()

        payload = (
            {
                "ok": True,
                "reference": lead["reference"],
                "customer_email": lead["customer_email"],
                "opted_out_at": lead["opted_out_at"],
                "lang": lead["lang"],
            }
            if lead is not None
            else {"ok": False, "error": "Token not found"}
        )

        optout_file = (self.server.static_dir / "optout.html").resolve()
        if optout_file.is_file():
            html_text = optout_file.read_text(encoding="utf-8")
            inject = (
                f"<script>window.__DEVISMTL_OPTOUT__ = "
                f"{_safe_inline_json(payload)};</script>"
            )
            if "</head>" in html_text:
                html_text = html_text.replace("</head>", f"{inject}\n</head>", 1)
            elif "</body>" in html_text:
                html_text = html_text.replace("</body>", f"{inject}\n</body>", 1)
            else:
                html_text = inject + html_text
            status = 200 if lead is not None else 404
            self._send_bytes(status, html_text.encode("utf-8"), "text/html; charset=utf-8", path)
            return

        if lead is None:
            fallback = (
                "<!doctype html><html><body style='font-family:sans-serif;padding:2rem'>"
                "<h1>Lien invalide / Invalid link</h1>"
                "<p>Ce lien de désabonnement est introuvable.</p></body></html>"
            )
            self._send_bytes(404, fallback.encode("utf-8"), "text/html; charset=utf-8", path)
            return

        safe_email = sanitize_html_text(lead["customer_email"])
        safe_ref = sanitize_html_text(lead["reference"])
        fallback = (
            "<!doctype html><html lang='fr'><body style='font-family:sans-serif;padding:2rem'>"
            f"<h1>Désabonnement confirmé / Unsubscribed</h1>"
            f"<p>L'adresse <strong>{safe_email}</strong> (référence {safe_ref}) ne recevra plus de suivis.</p>"
            "</body></html>"
        )
        self._send_bytes(200, fallback.encode("utf-8"), "text/html; charset=utf-8", path)

    # --- Auth Handlers ---

    def _handle_auth_login(self, path: str) -> None:
        if not self.server.login_rate_limiter.allow(self._get_client_ip()):
            self._send_error_json(429, "Too many login attempts. Please wait a few minutes.", path)
            return

        try:
            body = self._read_json_body()
        except ValueError as exc:
            self._send_error_json(400, str(exc), path)
            return

        email = str(body.get("email", "")).strip()
        password = str(body.get("password", ""))
        if not email or not password:
            self._send_error_json(400, "Email and password are required.", path)
            return

        conn = get_connection(self.server.db_path)
        try:
            user = get_user_by_email(conn, email)
            if user is None or not verify_password(password, user["password_hash"]):
                self._send_error_json(401, "Invalid email or password.", path)
                return
            session = create_session(conn, int(user["id"]))
            user_info = {
                "id": user["id"],
                "email": user["email"],
                "name": user["name"],
                "role": user["role"],
            }
        finally:
            conn.close()

        secure_attr = "; Secure" if self._is_https_request() else ""
        cookie_val = (
            f"{SESSION_COOKIE_NAME}={session['token']}; HttpOnly; Path=/; SameSite=Lax{secure_attr}"
        )
        self._send_json(
            200,
            {"ok": True, "user": user_info},
            path,
            extra_headers=[("Set-Cookie", cookie_val)],
        )

    def _handle_auth_logout(self, path: str) -> None:
        token = self._get_session_token()
        if token:
            conn = get_connection(self.server.db_path)
            try:
                delete_session(conn, token)
            finally:
                conn.close()

        secure_attr = "; Secure" if self._is_https_request() else ""
        clear_cookie = f"{SESSION_COOKIE_NAME}=; HttpOnly; Path=/; Max-Age=0; SameSite=Lax{secure_attr}"
        self._send_json(
            200,
            {"ok": True},
            path,
            extra_headers=[("Set-Cookie", clear_cookie)],
        )

    def _handle_auth_me(self, path: str) -> None:
        token = self._get_session_token()
        if not token:
            self._send_json(401, {"authenticated": False}, path)
            return
        conn = get_connection(self.server.db_path)
        try:
            user = get_session_user(conn, token)
        finally:
            conn.close()

        if user is None:
            self._send_json(401, {"authenticated": False}, path)
            return
        self._send_json(200, {"authenticated": True, "user": user}, path)

    # --- Admin Handlers ---

    def _dispatch_admin_get(self, path: str, query: dict[str, list[str]]) -> None:
        if path == "/api/admin/presets":
            self._send_json(200, {"presets": list_presets()}, path)
            return

        if path == "/api/admin/orders":
            conn = get_connection(self.server.db_path)
            try:
                status_filter = (query.get("status") or [None])[0]
                orders = list_orders(conn, status=status_filter)
                summary = get_billing_summary(conn)
            finally:
                conn.close()
            base_url = self._get_base_url()
            for o in orders:
                o["invoice_url"] = (
                    f"{base_url}/order/{o['order_number']}?token={o['access_token']}"
                )
            self._send_json(200, {"orders": orders, "summary": summary}, path)
            return

        if path == "/api/admin/tenants":
            conn = get_connection(self.server.db_path)
            try:
                tenants = list_tenants(conn)
            finally:
                conn.close()
            self._send_json(200, {"tenants": tenants}, path)
            return

        m_tenant = re.fullmatch(r"/api/admin/tenants/([a-zA-Z0-9_-]+)", path)
        if m_tenant:
            conn = get_connection(self.server.db_path)
            try:
                tenant = get_tenant_by_slug(conn, m_tenant.group(1))
            finally:
                conn.close()
            if tenant is None:
                self._send_error_json(404, "Tenant not found.", path)
                return
            self._send_json(200, {"tenant": tenant}, path)
            return

        m_stats = re.fullmatch(r"/api/admin/tenants/([a-zA-Z0-9_-]+)/stats", path)
        if m_stats:
            conn = get_connection(self.server.db_path)
            try:
                tenant = get_tenant_by_slug(conn, m_stats.group(1))
                if tenant is None:
                    self._send_error_json(404, "Tenant not found.", path)
                    return
                stats = get_tenant_stats(conn, int(tenant["id"]))
            finally:
                conn.close()
            self._send_json(200, stats, path)
            return

        m_leads = re.fullmatch(r"/api/admin/tenants/([a-zA-Z0-9_-]+)/leads", path)
        if m_leads:
            conn = get_connection(self.server.db_path)
            try:
                tenant = get_tenant_by_slug(conn, m_leads.group(1))
                if tenant is None:
                    self._send_error_json(404, "Tenant not found.", path)
                    return
                leads = list_leads(
                    conn,
                    int(tenant["id"]),
                    status=(query.get("status") or [None])[0],
                    q=(query.get("q") or [None])[0],
                    zone=(query.get("zone") or [None])[0],
                )
            finally:
                conn.close()
            self._send_json(200, {"leads": leads}, path)
            return

        m_csv = re.fullmatch(r"/api/admin/tenants/([a-zA-Z0-9_-]+)/leads\.csv", path)
        if m_csv:
            slug = m_csv.group(1)
            conn = get_connection(self.server.db_path)
            try:
                tenant = get_tenant_by_slug(conn, slug)
                if tenant is None:
                    self._send_error_json(404, "Tenant not found.", path)
                    return
                leads = list_leads(conn, int(tenant["id"]))
            finally:
                conn.close()

            buf = io.StringIO()
            writer = csv.writer(buf)
            writer.writerow(
                [
                    "reference",
                    "created_at",
                    "status",
                    "customer_name",
                    "customer_email",
                    "customer_phone",
                    "postal_code",
                    "zone_id",
                    "borough",
                    "service_name_fr",
                    "subtotal_min_cad",
                    "subtotal_max_cad",
                    "total_min_cad",
                    "total_max_cad",
                    "opted_out",
                    "notes",
                ]
            )
            for ld in leads:
                writer.writerow(
                    [
                        csv_safe_cell(ld["reference"]),
                        ld["created_at"],
                        csv_safe_cell(ld["status"]),
                        csv_safe_cell(ld["customer_name"]),
                        csv_safe_cell(ld["customer_email"]),
                        csv_safe_cell(ld["customer_phone"]),
                        csv_safe_cell(ld["postal_code"]),
                        csv_safe_cell(ld["zone_id"]),
                        csv_safe_cell(ld["borough"]),
                        csv_safe_cell(ld["service_name_fr"]),
                        f"{ld['subtotal_min_cents'] / 100:.2f}",
                        f"{ld['subtotal_max_cents'] / 100:.2f}",
                        f"{ld['total_min_cents'] / 100:.2f}",
                        f"{ld['total_max_cents'] / 100:.2f}",
                        "yes" if ld["opted_out"] else "no",
                        csv_safe_cell(ld["notes"]),
                    ]
                )
            csv_bytes = ("\ufeff" + buf.getvalue()).encode("utf-8")
            self._send_bytes(
                200,
                csv_bytes,
                "text/csv; charset=utf-8",
                path,
                extra_headers=[
                    (
                        "Content-Disposition",
                        f'attachment; filename="{slug}-leads.csv"',
                    )
                ],
            )
            return

        m_followups = re.fullmatch(
            r"/api/admin/tenants/([a-zA-Z0-9_-]+)/followups", path
        )
        if m_followups:
            conn = get_connection(self.server.db_path)
            try:
                tenant = get_tenant_by_slug(conn, m_followups.group(1))
                if tenant is None:
                    self._send_error_json(404, "Tenant not found.", path)
                    return
                followups = list_followups(conn, int(tenant["id"]))
            finally:
                conn.close()
            self._send_json(
                200,
                {
                    "followups": followups,
                    "templates": tenant["followup_templates"],
                },
                path,
            )
            return

        self._send_error_json(404, "Not found.", path)

    def _dispatch_admin_post(self, path: str) -> None:
        if path == "/api/admin/orders":
            try:
                body = self._read_json_body()
            except ValueError as exc:
                self._send_error_json(400, str(exc), path)
                return

            try:
                result = self._provision_tenant_and_order(
                    body,
                    default_status="pending",
                    default_provider="invoice",
                    allow_status_override=True,
                )
            except ValueError as exc:
                self._send_error_json(400, str(exc), path)
                return
            self._send_json(201, result, path)
            return

        m_scope = re.fullmatch(
            r"/api/admin/tenants/([a-zA-Z0-9_-]+)/zone-scope", path
        )
        if m_scope:
            try:
                body = self._read_json_body()
            except ValueError as exc:
                self._send_error_json(400, str(exc), path)
                return
            scope = str(body.get("coverage_scope") or "").strip()
            if scope not in ZONE_SCOPE_PRESETS:
                self._send_error_json(
                    400,
                    f"Invalid coverage_scope. Expected one of {tuple(ZONE_SCOPE_PRESETS.keys())}.",
                    path,
                )
                return
            enabled_ids = set(ZONE_SCOPE_PRESETS[scope]["enabled_zones"])
            conn = get_connection(self.server.db_path)
            try:
                existing = get_tenant_by_slug(conn, m_scope.group(1))
                if existing is None:
                    self._send_error_json(404, "Tenant not found.", path)
                    return
                zones = list(existing.get("zones") or [])
                for z in zones:
                    z["enabled"] = z.get("id") in enabled_ids
                tenant = update_tenant(conn, m_scope.group(1), {"zones": zones})
            finally:
                conn.close()
            self._send_json(200, {"tenant": tenant, "coverage_scope": scope}, path)
            return

        if path == "/api/admin/tenants":
            try:
                body = self._read_json_body()
            except ValueError as exc:
                self._send_error_json(400, str(exc), path)
                return

            validation_err = self._validate_tenant_urls_and_color(body)
            if validation_err:
                self._send_error_json(400, validation_err, path)
                return

            conn = get_connection(self.server.db_path)
            try:
                tenant = create_tenant(conn, body)
            except ValueError as exc:
                self._send_error_json(400, str(exc), path)
                return
            finally:
                conn.close()
            self._send_json(201, {"tenant": tenant}, path)
            return

        m_preset = re.fullmatch(
            r"/api/admin/tenants/([a-zA-Z0-9_-]+)/apply-preset", path
        )
        if m_preset:
            try:
                body = self._read_json_body()
            except ValueError as exc:
                self._send_error_json(400, str(exc), path)
                return

            preset_id = str(
                body.get("preset_id") or body.get("industry") or ""
            ).strip()
            try:
                preset = get_preset(preset_id)
            except ValueError as exc:
                self._send_error_json(400, str(exc), path)
                return

            conn = get_connection(self.server.db_path)
            try:
                tenant = update_tenant(
                    conn,
                    m_preset.group(1),
                    {
                        "industry": preset_id,
                        "services": preset["services"],
                    },
                )
            finally:
                conn.close()
            if tenant is None:
                self._send_error_json(404, "Tenant not found.", path)
                return
            self._send_json(200, {"tenant": tenant}, path)
            return

        m_run = re.fullmatch(
            r"/api/admin/tenants/([a-zA-Z0-9_-]+)/followups/run", path
        )
        if m_run:
            try:
                body = self._read_json_body()
            except ValueError as exc:
                self._send_error_json(400, str(exc), path)
                return

            conn = get_connection(self.server.db_path)
            try:
                tenant = get_tenant_by_slug(conn, m_run.group(1))
            finally:
                conn.close()
            if tenant is None:
                self._send_error_json(404, "Tenant not found.", path)
                return

            result = process_due_followups(
                self.server.db_path,
                tenant_id=int(tenant["id"]),
                force_all=bool(body.get("force_all", False)),
            )
            self._send_json(200, result, path)
            return

        self._send_error_json(404, "Not found.", path)

    def _dispatch_admin_put(self, path: str) -> None:
        m_tenant = re.fullmatch(r"/api/admin/tenants/([a-zA-Z0-9_-]+)", path)
        if m_tenant:
            try:
                body = self._read_json_body()
            except ValueError as exc:
                self._send_error_json(400, str(exc), path)
                return

            validation_err = self._validate_tenant_urls_and_color(body)
            if validation_err:
                self._send_error_json(400, validation_err, path)
                return

            conn = get_connection(self.server.db_path)
            try:
                tenant = update_tenant(conn, m_tenant.group(1), body)
            finally:
                conn.close()
            if tenant is None:
                self._send_error_json(404, "Tenant not found.", path)
                return
            self._send_json(200, {"tenant": tenant}, path)
            return

        m_tpl = re.fullmatch(
            r"/api/admin/tenants/([a-zA-Z0-9_-]+)/followup-templates", path
        )
        if m_tpl:
            try:
                body = self._read_json_body()
            except ValueError as exc:
                self._send_error_json(400, str(exc), path)
                return

            templates = body.get("templates") or body.get("followup_templates")
            if not isinstance(templates, list):
                self._send_error_json(400, "templates list is required.", path)
                return

            conn = get_connection(self.server.db_path)
            try:
                tenant = update_tenant(
                    conn, m_tpl.group(1), {"followup_templates": templates}
                )
            finally:
                conn.close()
            if tenant is None:
                self._send_error_json(404, "Tenant not found.", path)
                return
            self._send_json(
                200, {"templates": tenant["followup_templates"]}, path
            )
            return

        self._send_error_json(404, "Not found.", path)

    def _dispatch_admin_patch(self, path: str) -> None:
        m_order = re.fullmatch(r"/api/admin/orders/([a-zA-Z0-9_-]+)", path)
        if m_order:
            order_number = m_order.group(1)
            try:
                body = self._read_json_body()
            except ValueError as exc:
                self._send_error_json(400, str(exc), path)
                return
            payment_status = str(body.get("payment_status") or "").strip()
            if payment_status not in VALID_ORDER_STATUSES:
                self._send_error_json(
                    400,
                    f"Invalid payment_status. Expected one of {VALID_ORDER_STATUSES}.",
                    path,
                )
                return
            conn = get_connection(self.server.db_path)
            try:
                updated = update_order_status(conn, order_number, payment_status)
            finally:
                conn.close()
            if updated is None:
                self._send_error_json(404, "Order not found.", path)
                return
            self._send_json(200, {"order": updated}, path)
            return

        m_lead = re.fullmatch(
            r"/api/admin/tenants/([a-zA-Z0-9_-]+)/leads/(\d+)", path
        )
        if m_lead:
            slug = m_lead.group(1)
            lead_id = int(m_lead.group(2))
            try:
                body = self._read_json_body()
            except ValueError as exc:
                self._send_error_json(400, str(exc), path)
                return

            status = body.get("status")
            notes = body.get("notes")
            if notes is None and body.get("internal_notes") is not None:
                notes = body.get("internal_notes")
            if status is not None and status not in VALID_LEAD_STATUSES:
                self._send_error_json(
                    400, f"Invalid status. Expected one of {VALID_LEAD_STATUSES}.", path
                )
                return

            conn = get_connection(self.server.db_path)
            try:
                tenant = get_tenant_by_slug(conn, slug)
                if tenant is None:
                    self._send_error_json(404, "Tenant not found.", path)
                    return
                existing = get_lead_by_id(conn, int(tenant["id"]), lead_id)
                if existing is None:
                    self._send_error_json(404, "Lead not found.", path)
                    return
                try:
                    updated = update_lead(
                        conn,
                        int(tenant["id"]),
                        lead_id,
                        status=status,
                        notes=notes,
                        commit=False,
                    )
                    if status in ("booked", "lost"):
                        cancel_pending_followups_for_lead(
                            conn, lead_id, reason=f"lead_{status}"
                        )
                    conn.commit()
                except Exception:
                    conn.rollback()
                    raise
            finally:
                conn.close()

            assert updated is not None
            if status is not None and status != existing["status"]:
                fire_webhook(tenant, "lead.status_changed", {"lead": updated})
            self._send_json(200, {"lead": updated}, path)
            return

        self._send_error_json(404, "Not found.", path)

    def _dispatch_admin_delete(self, path: str) -> None:
        m_lead = re.fullmatch(
            r"/api/admin/tenants/([a-zA-Z0-9_-]+)/leads/(\d+)", path
        )
        if m_lead:
            slug = m_lead.group(1)
            lead_id = int(m_lead.group(2))
            conn = get_connection(self.server.db_path)
            try:
                tenant = get_tenant_by_slug(conn, slug)
                if tenant is None:
                    self._send_error_json(404, "Tenant not found.", path)
                    return
                existing = get_lead_by_id(conn, int(tenant["id"]), lead_id)
                if existing is None:
                    self._send_error_json(404, "Lead not found.", path)
                    return
                deleted = delete_lead(conn, int(tenant["id"]), lead_id)
            finally:
                conn.close()
            if not deleted:
                self._send_error_json(404, "Lead not found.", path)
                return

            photos = existing.get("photos") or []
            if photos:
                uploads_dir = (self.server.db_path.parent / "uploads" / slug).resolve()
                for photo in photos:
                    stored_name = str(photo.get("stored_name") or "")
                    if not _STORED_NAME_RE.fullmatch(stored_name):
                        continue
                    target = (uploads_dir / stored_name).resolve()
                    if target.is_relative_to(uploads_dir) and target.is_file():
                        target.unlink(missing_ok=True)

            self._send_json(200, {"ok": True}, path)
            return

        self._send_error_json(404, "Not found.", path)


def create_app_server(
    host: str | None = None,
    port: int | None = None,
    db_path: str | Path | None = None,
    seed: bool = True,
) -> DevisMTLServer:
    """Initialize DB (and optionally seed demo data) and create DevisMTLServer."""
    resolved_host = host if host is not None else config.DEVISMTL_HOST
    resolved_port = port if port is not None else config.DEVISMTL_PORT
    resolved_db = Path(db_path if db_path is not None else config.DEVISMTL_DB)

    init_db(resolved_db)
    if seed and config.is_demo_mode():
        seed_demo_data(resolved_db)
    else:
        conn = get_connection(resolved_db)
        try:
            ensure_admin_user(conn)
        finally:
            conn.close()

    return DevisMTLServer((resolved_host, resolved_port), resolved_db)
