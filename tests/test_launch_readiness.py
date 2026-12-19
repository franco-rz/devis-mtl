"""Stage 1 launch-readiness tests: fail-closed config, admin bootstrap, public demo,
abuse limits, security headers, legal pages, SMS guards and SQLite backups."""

from __future__ import annotations

import contextlib
import http.cookiejar
import io
import json
import os
from pathlib import Path
import sqlite3
import tempfile
import threading
import unittest
from unittest import mock
import urllib.error
import urllib.request

from app import config
from app.billing import is_stripe_configured
from app.db import (
    find_users_with_password,
    get_connection,
    get_tenant_by_slug,
    get_user_by_email,
    reset_demo_data,
    seed_demo_data,
)
from app.followups import (
    SMS_DAILY_CAP_PER_TENANT,
    _dispatch_message,
    _send_email_smtp,
    normalize_nanp_phone,
    schedule_lead_followups,
)
from app.manage import backup_sqlite, set_admin_password
from app.security import SlidingWindowRateLimiter
from app.server import create_app_server
import run

STRONG_PW = "Tr0ub4dor&3-horse"
PROD_ENV = {
    "DEVISMTL_DEMO_MODE": "false",
    "DEVISMTL_PUBLIC_DEMO": "",
    "DEVISMTL_SECRET_KEY": "a" * 64,
    "DEVISMTL_ADMIN_EMAIL": "ops@example.ca",
    "DEVISMTL_ADMIN_PASSWORD": STRONG_PW,
    "DEVISMTL_BASE_URL": "https://app.example.ca",
    "RESEND_API_KEY": "re_placeholder",
    "SMTP_FROM": "DevisMTL <soumissions@example.ca>",
    "SMTP_HOST": "",
    "TWILIO_ACCOUNT_SID": "",
    "TWILIO_AUTH_TOKEN": "",
    "TWILIO_FROM": "",
    "STRIPE_SECRET_KEY": "",
    "STRIPE_WEBHOOK_SECRET": "",
    "DEVISMTL_ALLOW_STRIPE_TEST_KEYS": "",
}
CLEAN_DEMO_ENV = {k: "" for k in PROD_ENV} | {"DEVISMTL_DEMO_MODE": "true"}


class TestRuntimeConfigValidation(unittest.TestCase):
    def test_local_demo_default_is_valid(self) -> None:
        with mock.patch.dict(os.environ, CLEAN_DEMO_ENV):
            self.assertEqual(config.validate_runtime_config(), [])

    def test_production_complete_config_is_valid(self) -> None:
        with mock.patch.dict(os.environ, PROD_ENV):
            self.assertEqual(config.validate_runtime_config(), [])

    def test_production_missing_everything_lists_each_problem(self) -> None:
        env = {k: "" for k in PROD_ENV} | {"DEVISMTL_DEMO_MODE": "false"}
        with mock.patch.dict(os.environ, env):
            errors = "\n".join(config.validate_runtime_config())
        for needle in (
            "DEVISMTL_SECRET_KEY",
            "DEVISMTL_ADMIN_EMAIL",
            "DEVISMTL_ADMIN_PASSWORD",
            "DEVISMTL_BASE_URL",
            "email provider",
        ):
            self.assertIn(needle, errors)

    def test_production_rejects_weak_or_demo_admin_password(self) -> None:
        for bad in ("", config.DEMO_ADMIN_PASSWORD, "short1A!", "alllowercaseletters"):
            with self.subTest(pw=bad), mock.patch.dict(
                os.environ, PROD_ENV | {"DEVISMTL_ADMIN_PASSWORD": bad}
            ):
                self.assertTrue(
                    any("DEVISMTL_ADMIN_PASSWORD" in e for e in config.validate_runtime_config())
                )

    def test_production_rejects_placeholder_secret(self) -> None:
        for bad in (config._DEFAULT_DEV_SECRET, "changez-moi-cle-secrete-production-32-caracteres", "short"):
            with self.subTest(secret=bad), mock.patch.dict(
                os.environ, PROD_ENV | {"DEVISMTL_SECRET_KEY": bad}
            ):
                self.assertTrue(
                    any("DEVISMTL_SECRET_KEY" in e for e in config.validate_runtime_config())
                )

    def test_stripe_rules(self) -> None:
        with mock.patch.dict(os.environ, PROD_ENV | {"STRIPE_SECRET_KEY": "sk_live_x"}):
            self.assertTrue(any("STRIPE_WEBHOOK_SECRET" in e for e in config.validate_runtime_config()))
        with mock.patch.dict(
            os.environ, PROD_ENV | {"STRIPE_SECRET_KEY": "sk_test_x", "STRIPE_WEBHOOK_SECRET": "whsec_x"}
        ):
            self.assertTrue(any("test key" in e for e in config.validate_runtime_config()))
        with mock.patch.dict(
            os.environ,
            PROD_ENV
            | {
                "STRIPE_SECRET_KEY": "sk_test_x",
                "STRIPE_WEBHOOK_SECRET": "whsec_x",
                "DEVISMTL_ALLOW_STRIPE_TEST_KEYS": "true",
            },
        ):
            self.assertEqual(config.validate_runtime_config(), [])
        with mock.patch.dict(os.environ, CLEAN_DEMO_ENV | {"STRIPE_SECRET_KEY": "sk_live_x"}):
            self.assertTrue(config.validate_runtime_config())

    def test_partial_twilio_is_rejected(self) -> None:
        with mock.patch.dict(os.environ, PROD_ENV | {"TWILIO_ACCOUNT_SID": "AC123"}):
            self.assertTrue(any("Twilio" in e for e in config.validate_runtime_config()))

    def test_public_demo_refuses_real_provider_keys_and_production_mode(self) -> None:
        with mock.patch.dict(
            os.environ, CLEAN_DEMO_ENV | {"DEVISMTL_PUBLIC_DEMO": "true", "RESEND_API_KEY": "re_x"}
        ):
            self.assertTrue(any("RESEND_API_KEY" in e for e in config.validate_runtime_config()))
        with mock.patch.dict(os.environ, PROD_ENV | {"DEVISMTL_PUBLIC_DEMO": "true"}):
            self.assertTrue(any("PUBLIC_DEMO" in e for e in config.validate_runtime_config()))

    def test_run_main_exits_with_clear_message_when_production_secrets_missing(self) -> None:
        env = {k: "" for k in PROD_ENV} | {"DEVISMTL_DEMO_MODE": "false"}
        stderr = io.StringIO()
        with mock.patch.dict(os.environ, env), mock.patch.object(
            run, "create_app_server"
        ) as create, contextlib.redirect_stderr(stderr):
            code = run.main(["--db", "/nonexistent/should-not-be-created.db"])
        self.assertEqual(code, 2)
        create.assert_not_called()
        self.assertIn("Refusing to start", stderr.getvalue())
        self.assertIn("DEVISMTL_SECRET_KEY", stderr.getvalue())

    def test_run_main_refuses_production_db_with_demo_admin_password(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "app.db"
            with mock.patch.dict(os.environ, CLEAN_DEMO_ENV):
                seed_demo_data(db)  # creates admin@devismtl.ca with the public demo password
            stderr = io.StringIO()
            with mock.patch.dict(os.environ, PROD_ENV), contextlib.redirect_stderr(stderr):
                code = run.main(["--db", str(db), "--port", "0", "--no-worker"])
            self.assertEqual(code, 2)
            self.assertIn("public demo password", stderr.getvalue())


class TestAdminBootstrapAndSeeding(unittest.TestCase):
    def test_production_server_creates_admin_but_no_demo_tenants(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, PROD_ENV):
            server = create_app_server(host="127.0.0.1", port=0, db_path=Path(tmp) / "p.db")
            server.server_close()
            conn = get_connection(server.db_path)
            try:
                self.assertIsNotNone(get_user_by_email(conn, "ops@example.ca"))
                self.assertIsNone(get_tenant_by_slug(conn, "menage-montreal"))
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM leads").fetchone()[0], 0)
            finally:
                conn.close()
            self.assertEqual(find_users_with_password(server.db_path, config.DEMO_ADMIN_PASSWORD), [])

    def test_set_admin_password_enforces_strength_and_revokes_sessions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, CLEAN_DEMO_ENV):
            db = Path(tmp) / "a.db"
            seed_demo_data(db)
            with self.assertRaises(ValueError):
                set_admin_password(db, "admin@devismtl.ca", config.DEMO_ADMIN_PASSWORD)
            self.assertFalse(set_admin_password(db, "admin@devismtl.ca", STRONG_PW))
            self.assertEqual(find_users_with_password(db, config.DEMO_ADMIN_PASSWORD), [])
            self.assertEqual(find_users_with_password(db, STRONG_PW), ["admin@devismtl.ca"])


class _LiveServerCase(unittest.TestCase):
    env: dict[str, str] = CLEAN_DEMO_ENV

    def setUp(self) -> None:
        self._env = mock.patch.dict(os.environ, self.env)
        self._env.start()
        self._tmp = tempfile.TemporaryDirectory()
        self.server = create_app_server(
            host="127.0.0.1", port=0, db_path=Path(self._tmp.name) / "t.db", seed=True
        )
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())
        )

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=3)
        self._tmp.cleanup()
        self._env.stop()

    def _req(self, method: str, path: str, body: dict | None = None) -> tuple[int, dict[str, str], bytes]:
        data = None if body is None else json.dumps(body).encode("utf-8")
        headers = {"Content-Type": "application/json"} if body is not None else {}
        req = urllib.request.Request(f"{self.base}{path}", data=data, headers=headers, method=method)
        try:
            with self.opener.open(req, timeout=5) as resp:
                return resp.status, {k.lower(): v for k, v in resp.headers.items()}, resp.read()
        except urllib.error.HTTPError as err:
            try:
                return err.code, {k.lower(): v for k, v in err.headers.items()}, err.read()
            finally:
                err.close()

    def _lead_body(self, email: str, phone: str = "514-555-0100") -> dict:
        _, _, raw = self._req("GET", "/api/public/tenants/menage-montreal/config")
        svc = json.loads(raw)["services"][0]["id"]
        return {
            "service_id": svc,
            "postal_code": "H2J 1K3",
            "customer_name": "Test Client",
            "customer_email": email,
            "customer_phone": phone,
            "consent_granted": True,
            "answers": {},
        }


class TestLegalPagesAndHeaders(_LiveServerCase):
    def test_privacy_and_terms_pages_are_bilingual_templates(self) -> None:
        for path, marker in (
            ("/privacy", "Politique de confidentialité"),
            ("/confidentialite", "Politique de confidentialité"),
            ("/terms", "Conditions d'utilisation"),
            ("/conditions", "Conditions d'utilisation"),
        ):
            with self.subTest(path=path):
                status, headers, raw = self._req("GET", path)
                text = raw.decode("utf-8")
                self.assertEqual(status, 200)
                self.assertIn('lang="fr"', text)
                self.assertIn(marker, text)
                self.assertIn("à faire valider par un avocat", text)
                self.assertIn("to be reviewed by a lawyer", text)
                self.assertIn("default-src 'self'", headers["content-security-policy"])
        _, _, priv = self._req("GET", "/privacy")
        self.assertIn("RESPONSABLE DE LA PROTECTION", priv.decode("utf-8"))

    def test_legal_pages_are_linked_from_landing_checkout_and_widget(self) -> None:
        for path in ("/", "/checkout", "/widget.js"):
            with self.subTest(path=path):
                req = urllib.request.Request(f"{self.base}{path}")  # no Accept-Encoding: plain body
                with urllib.request.urlopen(req, timeout=5) as resp:
                    text = resp.read().decode("utf-8")
                self.assertIn("/privacy", text)
                self.assertIn("/terms", text)

    def test_security_headers(self) -> None:
        _, h_home, _ = self._req("GET", "/")
        self.assertIn("object-src 'none'", h_home["content-security-policy"])
        self.assertIn("frame-ancestors 'self'", h_home["content-security-policy"])
        self.assertEqual(h_home.get("cross-origin-opener-policy"), "same-origin")
        _, h_embed, _ = self._req("GET", "/embed/menage-montreal")
        self.assertIn("frame-ancestors *", h_embed["content-security-policy"])
        self.assertNotIn("cross-origin-opener-policy", h_embed)
        _, h_me, _ = self._req("GET", "/api/auth/me")
        self.assertEqual(h_me.get("cache-control"), "no-store")
        _, h_plans, _ = self._req("GET", "/api/public/plans")
        self.assertNotIn("cache-control", h_plans)

    def test_health_check_reports_database(self) -> None:
        status, _, raw = self._req("GET", "/api/public/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(raw)["db"], "ok")


class TestPublicAbuseLimits(_LiveServerCase):
    def test_same_recipient_is_capped_per_day(self) -> None:
        body = self._lead_body("repeat@exemple.ca")
        for _ in range(5):
            status, _, raw = self._req("POST", "/api/public/tenants/menage-montreal/leads", body)
            self.assertEqual(status, 201, raw)
        status, _, _ = self._req("POST", "/api/public/tenants/menage-montreal/leads", body)
        self.assertEqual(status, 429)

    def test_public_endpoints_have_a_per_ip_cap(self) -> None:
        self.server.public_rate_limiter = SlidingWindowRateLimiter(max_requests=3, window_seconds=60)
        codes = [
            self._req("POST", "/api/public/postal-check", {"postal_code": "H2J1K3"})[0]
            for _ in range(4)
        ]
        self.assertEqual(codes, [200, 200, 200, 429])

    def test_oversized_lead_fields_rejected(self) -> None:
        body = self._lead_body("long@exemple.ca") | {"customer_name": "x" * 500}
        status, _, _ = self._req("POST", "/api/public/tenants/menage-montreal/leads", body)
        self.assertEqual(status, 400)


class TestPublicDemoMode(_LiveServerCase):
    env = CLEAN_DEMO_ENV | {"DEVISMTL_PUBLIC_DEMO": "true"}

    def test_admin_is_read_only(self) -> None:
        status, _, _ = self._req(
            "POST",
            "/api/auth/login",
            {"email": "admin@devismtl.ca", "password": config.DEMO_ADMIN_PASSWORD},
        )
        self.assertEqual(status, 200)
        status_get, _, _ = self._req("GET", "/api/admin/tenants")
        self.assertEqual(status_get, 200)
        status_post, _, raw = self._req("POST", "/api/admin/tenants", {"business_name": "X"})
        self.assertEqual(status_post, 403)
        self.assertIn("lecture seule", json.loads(raw)["error"])
        status_del, _, _ = self._req("DELETE", "/api/admin/tenants/1/leads/1")
        self.assertEqual(status_del, 403)

    def test_widget_config_flags_public_demo(self) -> None:
        status, _, raw = self._req("GET", "/api/public/tenants/menage-montreal/config")
        self.assertEqual(status, 200)
        self.assertIs(json.loads(raw)["public_demo"], True)

    def test_no_real_sends_or_payments(self) -> None:
        with mock.patch.dict(
            os.environ,
            {"STRIPE_SECRET_KEY": "sk_test_x", "RESEND_API_KEY": "re_x", "TWILIO_ACCOUNT_SID": "AC"},
        ), mock.patch("urllib.request.urlopen") as urlopen:
            self.assertFalse(is_stripe_configured())
            self.assertEqual(_dispatch_message("email", "a@b.ca", "s", "b"), "outbox")
            self.assertEqual(_dispatch_message("sms", "+15145550100", "", "b"), "outbox")
            urlopen.assert_not_called()

    def test_reset_restores_seed_data(self) -> None:
        status, _, _ = self._req(
            "POST",
            "/api/public/tenants/menage-montreal/leads",
            self._lead_body("visitor@exemple.ca"),
        )
        self.assertEqual(status, 201)
        uploads = self.server.db_path.parent / "uploads" / "menage-montreal"
        uploads.mkdir(parents=True, exist_ok=True)
        (uploads / "x.jpg").write_bytes(b"x")
        conn = get_connection(self.server.db_path)
        before = conn.execute("SELECT COUNT(*) FROM leads").fetchone()[0]
        conn.close()

        reset_demo_data(self.server.db_path)

        conn = get_connection(self.server.db_path)
        try:
            after = conn.execute("SELECT COUNT(*) FROM leads").fetchone()[0]
            self.assertEqual(after, before - 1)
            self.assertIsNone(
                conn.execute(
                    "SELECT 1 FROM leads WHERE customer_email = 'visitor@exemple.ca'"
                ).fetchone()
            )
            self.assertIsNotNone(get_user_by_email(conn, "admin@devismtl.ca"))
        finally:
            conn.close()
        self.assertFalse(uploads.exists())


class TestSmsAndEmailGuards(unittest.TestCase):
    def test_normalize_nanp_phone(self) -> None:
        self.assertEqual(normalize_nanp_phone("514-555-0142"), "+15145550142")
        self.assertEqual(normalize_nanp_phone("+1 (450) 555-0188"), "+14505550188")
        for bad in ("", "123", "+44 20 7946 0958", "011 882 1234 5678", "1-114-555-0142"):
            with self.subTest(bad=bad):
                self.assertEqual(normalize_nanp_phone(bad), "")

    def _schedule(self, conn: sqlite3.Connection, tenant: dict, phone: str, n: int) -> None:
        for i in range(n):
            lead = {
                "id": 1,
                "reference": f"R{i}",
                "lang": "fr",
                "customer_name": "A",
                "customer_email": "a@b.ca",
                "customer_phone": phone,
                "postal_code": "H2J 1K3",
                "quote": {},
                "optout_token": "t",
            }
            schedule_lead_followups(conn, tenant, lead, "https://x")

    def test_sms_only_to_valid_numbers_and_capped_per_tenant(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, CLEAN_DEMO_ENV):
            db = Path(tmp) / "s.db"
            seed_demo_data(db)
            conn = get_connection(db)
            try:
                tenant = get_tenant_by_slug(conn, "menage-montreal")
                tenant["config"]["sms_enabled"] = True
                conn.execute("PRAGMA foreign_keys=OFF")
                sms_count = lambda: conn.execute(  # noqa: E731
                    "SELECT COUNT(*) FROM followups WHERE channel='sms' AND tenant_id=?",
                    (tenant["id"],),
                ).fetchone()[0]
                base = sms_count()
                self._schedule(conn, tenant, "+44 20 7946 0958", 1)
                self.assertEqual(sms_count(), base)
                self._schedule(conn, tenant, "514-555-0100", SMS_DAILY_CAP_PER_TENANT + 5)
                self.assertEqual(sms_count(), SMS_DAILY_CAP_PER_TENANT)
                recipients = {
                    r[0]
                    for r in conn.execute(
                        "SELECT recipient FROM followups WHERE channel='sms' AND tenant_id=?",
                        (tenant["id"],),
                    )
                }
                self.assertIn("+15145550100", recipients)
                self.assertFalse(any("44" in r[:4] for r in recipients))
            finally:
                conn.close()

    def test_custom_templates_always_carry_unsubscribe_link(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, CLEAN_DEMO_ENV):
            db = Path(tmp) / "o.db"
            seed_demo_data(db)
            conn = get_connection(db)
            try:
                tenant = get_tenant_by_slug(conn, "menage-montreal")
                tenant["config"]["followup_templates"] = [
                    {"channel": "email", "delay_minutes": 0, "subject_fr": "S",
                     "body_fr": "Bonjour {{customer_name}}"},
                    {"channel": "sms", "delay_minutes": 0, "body_fr": "Rappel"},
                    {"channel": "email", "delay_minutes": 5, "subject_fr": "S2",
                     "body_fr": "Lien : {{optout_url}}"},
                ]
                conn.execute("PRAGMA foreign_keys=OFF")
                conn.execute("DELETE FROM followups")
                self._schedule(conn, tenant, "514-555-0100", 1)
                rows = conn.execute(
                    "SELECT channel, body FROM followups WHERE audience='customer'"
                ).fetchall()
                self.assertEqual(len(rows), 3)
                for channel, body in rows:
                    with self.subTest(channel=channel, body=body):
                        self.assertEqual(body.count("https://x/optout/t"), 1)
            finally:
                conn.close()

    def test_smtp_refuses_plaintext_when_starttls_fails(self) -> None:
        import smtplib

        smtp = mock.MagicMock()
        smtp.__enter__.return_value = smtp
        smtp.starttls.side_effect = smtplib.SMTPNotSupportedError("no tls")
        with mock.patch("smtplib.SMTP", return_value=smtp), mock.patch.dict(
            os.environ, {"SMTP_PORT": "587", "SMTP_USER": "u", "SMTP_PASS": "p"}
        ):
            with self.assertRaises(smtplib.SMTPNotSupportedError):
                _send_email_smtp("a@b.ca", "s", "b", "smtp.example.ca")
        smtp.login.assert_not_called()
        smtp.send_message.assert_not_called()


    def test_smtp_tls_verifies_server_certificate(self) -> None:
        import ssl

        smtp = mock.MagicMock()
        smtp.__enter__.return_value = smtp
        with mock.patch("smtplib.SMTP", return_value=smtp), mock.patch.dict(
            os.environ, {"SMTP_PORT": "587", "SMTP_USER": "u", "SMTP_PASS": "p"}
        ):
            _send_email_smtp("a@b.ca", "s", "b", "smtp.example.ca")
        ctx = smtp.starttls.call_args.kwargs.get("context")
        self.assertIsInstance(ctx, ssl.SSLContext)
        self.assertEqual(ctx.verify_mode, ssl.CERT_REQUIRED)
        self.assertTrue(ctx.check_hostname)

        smtp_ssl = mock.MagicMock()
        smtp_ssl.__enter__.return_value = smtp_ssl
        with mock.patch("smtplib.SMTP_SSL", return_value=smtp_ssl) as ctor, mock.patch.dict(
            os.environ, {"SMTP_PORT": "465", "SMTP_USER": "u", "SMTP_PASS": "p"}
        ):
            _send_email_smtp("a@b.ca", "s", "b", "smtp.example.ca")
        ctx = ctor.call_args.kwargs.get("context")
        self.assertIsInstance(ctx, ssl.SSLContext)
        self.assertEqual(ctx.verify_mode, ssl.CERT_REQUIRED)


class TestSqliteBackup(unittest.TestCase):
    def test_backup_is_consistent_and_pruned(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, CLEAN_DEMO_ENV):
            db = Path(tmp) / "live.db"
            seed_demo_data(db)
            dest = Path(tmp) / "backups"
            dest.mkdir()
            for i in range(3):
                (dest / f"devismtl-2000010{i}T000000Z.db").write_bytes(b"old")
            target = backup_sqlite(db, dest, keep=2)
            self.assertTrue(target.is_file())
            self.assertEqual(oct(target.stat().st_mode & 0o777), "0o600")
            remaining = sorted(p.name for p in dest.glob("devismtl-*.db"))
            self.assertEqual(len(remaining), 2)
            self.assertIn(target.name, remaining)
            conn = sqlite3.connect(str(target))
            try:
                self.assertGreater(conn.execute("SELECT COUNT(*) FROM tenants").fetchone()[0], 0)
            finally:
                conn.close()


if __name__ == "__main__":
    unittest.main()
