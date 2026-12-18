"""Unit and integration tests for security, DB, reliability, and UX audit fixes."""

from __future__ import annotations

import http.cookiejar
import json
import os
from pathlib import Path
import tempfile
import threading
import unittest
from unittest import mock
import urllib.error
import urllib.request

from app import config
from app.db import (
    get_connection,
    get_user_by_email,
    init_db,
    insert_lead,
    seed_demo_data,
    update_lead,
)
from app.followups import (
    cancel_pending_followups_for_lead,
    process_due_followups,
    schedule_lead_followups,
)
from app.pricing import calculate_quote
from app.server import DevisMTLRequestHandler, create_app_server


class TestSecurityAuditFixes(unittest.TestCase):
    def test_infer_base_url_rejects_untrusted_host_and_proto(self) -> None:
        with mock.patch.dict(os.environ, {"DEVISMTL_BASE_URL": "", "DEVISMTL_ALLOWED_HOSTS": ""}):
            # Arbitrary Host must not be reflected
            url = config.infer_base_url(
                host_header="evil.com",
                forwarded_proto="https",
                trust_forwarded_proto=False,
            )
            self.assertEqual(url, f"http://{config.DEVISMTL_HOST}:{config.DEVISMTL_PORT}")

            # Localhost is allowed by default, but untrusted X-Forwarded-Proto is ignored
            local_url = config.infer_base_url(
                host_header="127.0.0.1:8080",
                forwarded_proto="https",
                trust_forwarded_proto=False,
            )
            self.assertEqual(local_url, "http://127.0.0.1:8080")

            # Trusted proxy allows X-Forwarded-Proto
            trusted_url = config.infer_base_url(
                host_header="127.0.0.1:8080",
                forwarded_proto="https",
                trust_forwarded_proto=True,
            )
            self.assertEqual(trusted_url, "https://127.0.0.1:8080")

        with mock.patch.dict(
            os.environ,
            {"DEVISMTL_BASE_URL": "", "DEVISMTL_ALLOWED_HOSTS": "app.devismtl.ca"},
        ):
            allowed = config.infer_base_url(
                host_header="app.devismtl.ca",
                forwarded_proto="https",
                trust_forwarded_proto=True,
            )
            self.assertEqual(allowed, "https://app.devismtl.ca")
            rejected = config.infer_base_url(host_header="attacker.ca")
            self.assertNotIn("attacker.ca", rejected)

    def test_trusted_proxies_validation(self) -> None:
        with mock.patch.dict(os.environ, {"DEVISMTL_TRUSTED_PROXIES": "127.0.0.1,10.0.0.0/8"}):
            self.assertTrue(config.is_trusted_proxy("127.0.0.1"))
            self.assertTrue(config.is_trusted_proxy("10.1.2.3"))
            self.assertFalse(config.is_trusted_proxy("203.0.113.5"))

        with mock.patch.dict(os.environ, {"DEVISMTL_TRUSTED_PROXIES": ""}):
            self.assertFalse(config.is_trusted_proxy("127.0.0.1"))

    def test_seed_demo_data_skips_default_admin_when_demo_false_and_no_password(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "prod.db"
            with mock.patch.dict(
                os.environ,
                {
                    "DEVISMTL_DEMO_MODE": "false",
                    "DEVISMTL_ADMIN_PASSWORD": "",
                    "DEVISMTL_ADMIN_EMAIL": "",
                },
            ):
                seed_demo_data(db_path)
            conn = get_connection(db_path)
            try:
                self.assertIsNone(get_user_by_email(conn, "admin@devismtl.ca"))
            finally:
                conn.close()

    def test_seed_demo_data_seeds_admin_when_password_explicitly_set(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "prod_pw.db"
            with mock.patch.dict(
                os.environ,
                {
                    "DEVISMTL_DEMO_MODE": "false",
                    "DEVISMTL_ADMIN_PASSWORD": "StrongProdPassword!23",
                    "DEVISMTL_ADMIN_EMAIL": "ops@devismtl.ca",
                },
            ):
                seed_demo_data(db_path)
            conn = get_connection(db_path)
            try:
                self.assertIsNotNone(get_user_by_email(conn, "ops@devismtl.ca"))
            finally:
                conn.close()


class TestDbAndReliabilityAuditFixes(unittest.TestCase):
    def test_indexes_created_and_redundant_indexes_dropped(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "idx.db"
            init_db(db_path)
            conn = get_connection(db_path)
            try:
                names = {
                    r["name"]
                    for r in conn.execute(
                        "SELECT name FROM sqlite_master WHERE type = 'index'"
                    ).fetchall()
                }
                for expected in (
                    "idx_leads_tenant_id_desc",
                    "idx_followups_lead_status",
                    "idx_orders_tenant_id",
                    "idx_users_lower_email",
                    "idx_sessions_user_id",
                    "idx_sessions_expires_at",
                ):
                    self.assertIn(expected, names)
                self.assertNotIn("idx_leads_optout_token", names)
                self.assertNotIn("idx_orders_token", names)
            finally:
                conn.close()

    def test_process_due_followups_batch_limit_and_claim(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "fu.db"
            seed_demo_data(db_path)
            conn = get_connection(db_path)
            try:
                from app.db import get_tenant_by_slug

                tenant = get_tenant_by_slug(conn, "menage-montreal")
                assert tenant is not None
                service_id = tenant["services"][0]["id"]
                quote = calculate_quote(tenant, service_id, {}, [], "H2X 1Y4", "fr")
                lead = insert_lead(
                    conn,
                    {
                        "tenant_id": tenant["id"],
                        "service_id": service_id,
                        "lang": "fr",
                        "customer_name": "Test Client",
                        "customer_email": "client@example.ca",
                        "customer_phone": "514-555-0101",
                        "postal_code": "H2X 1Y4",
                        "answers": {},
                        "addons": [],
                        "quote": quote,
                        "consent_granted": True,
                    },
                )
                count = schedule_lead_followups(conn, tenant, lead, "http://127.0.0.1:8080")
                conn.commit()
                self.assertGreater(count, 1)
            finally:
                conn.close()

            # Verify batch_limit=1 only processes 1 row
            res = process_due_followups(db_path, force_all=True, batch_limit=1)
            self.assertEqual(res["processed"], 1)

            # Verify dispatch failure marks status='failed' and logs warning
            with mock.patch("app.followups._dispatch_message", side_effect=RuntimeError("smtp down")):
                res_fail = process_due_followups(db_path, force_all=True, batch_limit=1)
                self.assertEqual(res_fail["failed"], 1)

    def test_update_lead_non_atomic_rollback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "atomic.db"
            seed_demo_data(db_path)
            conn = get_connection(db_path)
            try:
                from app.db import get_lead_by_id, get_tenant_by_slug

                tenant = get_tenant_by_slug(conn, "menage-montreal")
                assert tenant is not None
                lead_row = conn.execute(
                    "SELECT id FROM leads WHERE tenant_id = ? LIMIT 1", (tenant["id"],)
                ).fetchone()
                assert lead_row is not None
                lead_id = int(lead_row["id"])
                before = get_lead_by_id(conn, int(tenant["id"]), lead_id)
                assert before is not None

                try:
                    update_lead(conn, int(tenant["id"]), lead_id, status="booked", commit=False)
                    cancel_pending_followups_for_lead(conn, lead_id, reason="lead_booked")
                    raise RuntimeError("simulated failure")
                except RuntimeError:
                    conn.rollback()

                after = get_lead_by_id(conn, int(tenant["id"]), lead_id)
                assert after is not None
                self.assertEqual(after["status"], before["status"])
            finally:
                conn.close()


class TestHttpAuditFixes(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmp.name) / "http_audit.db"
        self.server = create_app_server(
            host="127.0.0.1", port=0, db_path=self.db_path, seed=True
        )
        self.port = self.server.server_address[1]
        self.base = f"http://127.0.0.1:{self.port}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.cookie_jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(self.cookie_jar)
        )

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=3)
        self._tmp.cleanup()

    def _login(self) -> None:
        req = urllib.request.Request(
            f"{self.base}/api/auth/login",
            data=json.dumps({"email": "admin@devismtl.ca", "password": "Montreal2026!"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.opener.open(req, timeout=5) as resp:
            self.assertEqual(resp.status, 200)

    def test_zone_scope_get_removed_and_origin_enforced(self) -> None:
        self._login()

        # GET /zone-scope must no longer mutate or succeed (404)
        req_get = urllib.request.Request(
            f"{self.base}/api/admin/tenants/menage-montreal/zone-scope",
            method="GET",
        )
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self.opener.open(req_get, timeout=5)
        self.assertEqual(ctx.exception.code, 404)
        ctx.exception.close()

        # Cross-origin POST to admin API must be blocked with 403
        req_csrf = urllib.request.Request(
            f"{self.base}/api/admin/tenants/menage-montreal/zone-scope",
            data=json.dumps({"coverage_scope": "montreal_only"}).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Origin": "https://evil.example.com",
            },
            method="POST",
        )
        with self.assertRaises(urllib.error.HTTPError) as ctx2:
            self.opener.open(req_csrf, timeout=5)
        self.assertEqual(ctx2.exception.code, 403)
        ctx2.exception.close()

        # Same-origin POST succeeds
        req_ok = urllib.request.Request(
            f"{self.base}/api/admin/tenants/menage-montreal/zone-scope",
            data=json.dumps({"coverage_scope": "montreal_only"}).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Origin": self.base,
            },
            method="POST",
        )
        with self.opener.open(req_ok, timeout=5) as resp_ok:
            self.assertEqual(resp_ok.status, 200)

    def test_unhandled_exception_returns_json_500(self) -> None:
        with mock.patch.object(
            DevisMTLRequestHandler,
            "_handle_do_get",
            side_effect=RuntimeError("boom"),
        ):
            req = urllib.request.Request(f"{self.base}/api/public/presets", method="GET")
            with self.assertRaises(urllib.error.HTTPError) as ctx:
                self.opener.open(req, timeout=5)
            self.assertEqual(ctx.exception.code, 500)
            payload = json.loads(ctx.exception.read().decode("utf-8"))
            ctx.exception.close()
            self.assertEqual(payload.get("error"), "Internal server error.")


if __name__ == "__main__":
    unittest.main()
