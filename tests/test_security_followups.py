"""Unit tests for security helpers, follow-up scheduling, dispatch, and CASL opt-out."""

from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from app.db import (
    get_connection,
    get_tenant_by_slug,
    insert_lead,
    list_followups,
    mark_lead_opted_out,
    seed_demo_data,
)
from app.followups import (
    cancel_pending_followups_for_lead,
    process_due_followups,
    render_template,
    schedule_lead_followups,
)
from app.pricing import calculate_quote
from app.security import (
    SlidingWindowRateLimiter,
    hash_ip,
    hash_password,
    sign_webhook_payload,
    verify_password,
)


class TestSecurityHelpers(unittest.TestCase):
    def test_pbkdf2_password_hash_and_verify(self) -> None:
        pw_hash = hash_password("Montreal2026!")
        self.assertTrue(pw_hash.startswith("pbkdf2_sha256$200000$"))
        self.assertTrue(verify_password("Montreal2026!", pw_hash))
        self.assertFalse(verify_password("WrongPassword", pw_hash))
        self.assertFalse(verify_password("Montreal2026!", "corrupted-hash"))

    def test_rate_limiter_enforces_limit(self) -> None:
        limiter = SlidingWindowRateLimiter(max_requests=3, window_seconds=60)
        self.assertTrue(limiter.allow("10.0.0.1"))
        self.assertTrue(limiter.allow("10.0.0.1"))
        self.assertTrue(limiter.allow("10.0.0.1"))
        self.assertFalse(limiter.allow("10.0.0.1"))
        self.assertTrue(limiter.allow("10.0.0.2"))

    def test_webhook_hmac_and_ip_hash(self) -> None:
        sig1 = sign_webhook_payload("secret123", b'{"event":"lead.created"}')
        sig2 = sign_webhook_payload("secret123", b'{"event":"lead.created"}')
        sig3 = sign_webhook_payload("other", b'{"event":"lead.created"}')
        self.assertEqual(sig1, sig2)
        self.assertNotEqual(sig1, sig3)
        self.assertEqual(len(sig1), 64)

        hashed = hash_ip("192.168.1.50", "secret123")
        self.assertEqual(len(hashed), 24)
        self.assertNotIn("192.168", hashed)


class TestFollowUpEngineAndCasl(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmp.name) / "test.db"
        seed_demo_data(self.db_path)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_render_template_merge_tags(self) -> None:
        out = render_template(
            "Bonjour {{ customer_name }}, réf {{reference}} — {{missing}}",
            {"customer_name": "Élodie", "reference": "MTL-2026-9999"},
        )
        self.assertEqual(out, "Bonjour Élodie, réf MTL-2026-9999 — ")

    def test_schedule_dispatch_and_casl_optout_cancels_future_steps(self) -> None:
        conn = get_connection(self.db_path)
        try:
            tenant = get_tenant_by_slug(conn, "menage-montreal")
            assert tenant is not None
            svc_id = tenant["services"][0]["id"]
            quote = calculate_quote(tenant["config"], svc_id, {}, [], "H2J 1K3", "fr")
            lead = insert_lead(
                conn,
                {
                    "tenant_id": tenant["id"],
                    "service_id": svc_id,
                    "lang": "fr",
                    "customer_name": "Élodie Roy",
                    "customer_email": "elodie@exemple.ca",
                    "customer_phone": "514-555-9900",
                    "postal_code": "H2J 1K3",
                    "answers": {},
                    "addons": [],
                    "quote": quote,
                },
            )
            scheduled = schedule_lead_followups(
                conn, tenant, lead, "http://127.0.0.1:8080"
            )
            conn.commit()
            self.assertGreaterEqual(scheduled, 4)
        finally:
            conn.close()

        res = process_due_followups(self.db_path, tenant_id=tenant["id"], force_all=False)
        self.assertGreaterEqual(res["sent"], 2)

        conn = get_connection(self.db_path)
        try:
            lead_fups = [
                f for f in list_followups(conn, tenant["id"]) if f["lead_id"] == lead["id"]
            ]
            sent_steps = [f for f in lead_fups if f["status"] == "sent"]
            pending_steps = [f for f in lead_fups if f["status"] == "pending"]
            self.assertGreaterEqual(len(sent_steps), 2)
            self.assertGreaterEqual(len(pending_steps), 2)

            opted = mark_lead_opted_out(conn, lead["optout_token"])
            assert opted is not None
            self.assertTrue(opted["opted_out"])

            after_fups = [
                f for f in list_followups(conn, tenant["id"]) if f["lead_id"] == lead["id"]
            ]
            still_pending = [
                f
                for f in after_fups
                if f["status"] == "pending" and f["audience"] == "customer"
            ]
            cancelled = [f for f in after_fups if f["status"] == "cancelled"]
            self.assertEqual(len(still_pending), 0)
            self.assertGreaterEqual(len(cancelled), 2)
        finally:
            conn.close()

    def test_cancel_pending_on_booked_status(self) -> None:
        conn = get_connection(self.db_path)
        try:
            tenant = get_tenant_by_slug(conn, "deneigement-nord")
            assert tenant is not None
            svc_id = tenant["services"][0]["id"]
            quote = calculate_quote(tenant["config"], svc_id, {}, [], "H7V 2B4", "fr")
            lead = insert_lead(
                conn,
                {
                    "tenant_id": tenant["id"],
                    "service_id": svc_id,
                    "lang": "fr",
                    "customer_name": "Luc Pelletier",
                    "customer_email": "luc@exemple.ca",
                    "postal_code": "H7V 2B4",
                    "answers": {},
                    "addons": [],
                    "quote": quote,
                },
            )
            schedule_lead_followups(conn, tenant, lead, "http://localhost:8080")
            conn.commit()

            cancelled_cnt = cancel_pending_followups_for_lead(
                conn, lead["id"], reason="lead_booked"
            )
            conn.commit()
            self.assertGreaterEqual(cancelled_cnt, 3)
        finally:
            conn.close()


if __name__ == "__main__":
    unittest.main()
