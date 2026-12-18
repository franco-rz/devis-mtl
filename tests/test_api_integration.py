"""End-to-end HTTP integration tests against a live ephemeral DevisMTLServer."""

from __future__ import annotations

import http.cookiejar
import json
from pathlib import Path
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

from app.server import create_app_server


class TestDevisMTLIntegration(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmp.name) / "integration.db"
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

    def _req(
        self,
        method: str,
        path: str,
        body: dict | None = None,
        use_cookies: bool = True,
        extra_headers: dict[str, str] | None = None,
    ) -> tuple[int, dict[str, str], bytes]:
        data = None if body is None else json.dumps(body).encode("utf-8")
        headers = {"Content-Type": "application/json"} if body is not None else {}
        if extra_headers:
            headers.update(extra_headers)
        req = urllib.request.Request(
            f"{self.base}{path}", data=data, headers=headers, method=method
        )
        opener = self.opener if use_cookies else urllib.request.build_opener()
        try:
            with opener.open(req, timeout=5) as resp:
                return resp.status, {k.lower(): v for k, v in resp.headers.items()}, resp.read()
        except urllib.error.HTTPError as err:
            try:
                return err.code, {k.lower(): v for k, v in err.headers.items()}, err.read()
            finally:
                err.close()

    def test_cors_gzip_etag_and_framing_security_headers(self) -> None:
        import gzip

        # Widget JS CORS + content-type + gzip + ETag 304
        status, headers, body = self._req(
            "GET",
            "/widget.js",
            use_cookies=False,
            extra_headers={"Accept-Encoding": "gzip"},
        )
        self.assertEqual(status, 200)
        self.assertEqual(headers.get("access-control-allow-origin"), "*")
        self.assertIn("javascript", headers.get("content-type", ""))
        self.assertEqual(headers.get("content-encoding"), "gzip")
        etag = headers.get("etag", "")
        self.assertTrue(etag)
        raw_js = gzip.decompress(body)
        self.assertIn(b"window.DevisMTL", raw_js)

        st_304, _, body_304 = self._req(
            "GET",
            "/widget.js",
            use_cookies=False,
            extra_headers={"Accept-Encoding": "gzip", "If-None-Match": etag},
        )
        self.assertEqual(st_304, 304)
        self.assertEqual(body_304, b"")

        # Preflight OPTIONS on public endpoint
        status_opt, hdrs_opt, _ = self._req(
            "OPTIONS", "/api/public/tenants/menage-montreal/leads", use_cookies=False
        )
        self.assertEqual(status_opt, 204)
        self.assertEqual(hdrs_opt.get("access-control-allow-origin"), "*")

        # Embed & direct quote routes allow framing anywhere (no X-Frame-Options)
        for embed_path in ("/embed/menage-montreal", "/q/menage-montreal"):
            st, hdrs, html_bytes = self._req("GET", embed_path, use_cookies=False)
            self.assertEqual(st, 200)
            self.assertIn("frame-ancestors *", hdrs.get("content-security-policy", ""))
            self.assertIsNone(hdrs.get("x-frame-options"))
            self.assertIn(b"widget.js", html_bytes)

        # Admin route strictly denies framing
        st_admin, hdrs_admin, _ = self._req("GET", "/admin", use_cookies=False)
        self.assertEqual(st_admin, 200)
        self.assertEqual(hdrs_admin.get("x-frame-options"), "DENY")
        self.assertIn("frame-ancestors 'none'", hdrs_admin.get("content-security-policy", ""))

        # Landing & compatibility lab
        st_land, _, land_bytes = self._req("GET", "/", use_cookies=False)
        self.assertEqual(st_land, 200)
        self.assertIn(b"DevisMTL", land_bytes)

        st_demo, _, demo_bytes = self._req("GET", "/demo-hosts", use_cookies=False)
        self.assertEqual(st_demo, 200)
        self.assertIn(b"data-devis-mtl-inline", demo_bytes)

    def test_public_quote_flow_and_lead_submission(self) -> None:
        st_h, _, raw_h = self._req("GET", "/api/public/health", use_cookies=False)
        self.assertEqual(st_h, 200)
        self.assertTrue(json.loads(raw_h)["ok"])

        st_cfg, _, raw_cfg = self._req(
            "GET", "/api/public/tenants/menage-montreal/config", use_cookies=False
        )
        self.assertEqual(st_cfg, 200)
        cfg = json.loads(raw_cfg)
        self.assertEqual(cfg["slug"], "menage-montreal")
        self.assertTrue(cfg["business_name"])
        self.assertIn("primary_color", cfg["branding"])
        self.assertIn("fr", cfg["consent"])
        self.assertGreaterEqual(len(cfg["services"]), 1)

        st_p, _, raw_p = self._req(
            "POST",
            "/api/public/tenants/menage-montreal/postal-check",
            {"postal_code": "h2j1k3"},
            use_cookies=False,
        )
        self.assertEqual(st_p, 200)
        p_data = json.loads(raw_p)
        self.assertTrue(p_data["valid"])
        self.assertEqual(p_data["normalized"], "H2J 1K3")
        self.assertEqual(p_data["zone_id"], "montreal_island")
        self.assertTrue(p_data["serviced"])

        svc_id = cfg["services"][0]["id"]

        # Reject missing Law 25 consent
        st_no_consent, _, _ = self._req(
            "POST",
            "/api/public/tenants/menage-montreal/leads",
            {
                "service_id": svc_id,
                "postal_code": "H2J 1K3",
                "customer_name": "Test No Consent",
                "customer_email": "noconsent@exemple.ca",
                "consent_granted": False,
            },
            use_cookies=False,
        )
        self.assertEqual(st_no_consent, 400)

        # Reject filled honeypot
        st_bot, _, _ = self._req(
            "POST",
            "/api/public/tenants/menage-montreal/leads",
            {
                "service_id": svc_id,
                "postal_code": "H2J 1K3",
                "customer_name": "Spam Bot",
                "customer_email": "bot@exemple.ca",
                "consent_granted": True,
                "honeypot": "http://spam.example",
            },
            use_cookies=False,
        )
        self.assertEqual(st_bot, 400)

        # Submit valid lead with Premium tier & PNG photo
        tiny_png = (
            "data:image/png;base64,"
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
        )
        # Reject invalid non-image payload
        st_bad_img, _, _ = self._req(
            "POST",
            "/api/public/tenants/menage-montreal/leads",
            {
                "service_id": svc_id,
                "postal_code": "H2J 1K3",
                "customer_name": "Bad Photo",
                "customer_email": "badphoto@exemple.ca",
                "consent_granted": True,
                "photos": [{"filename": "fake.png", "data_url": "data:image/png;base64,bm90YXBuZw=="}],
            },
            use_cookies=False,
        )
        self.assertEqual(st_bad_img, 400)

        st_lead, _, raw_lead = self._req(
            "POST",
            "/api/public/tenants/menage-montreal/leads",
            {
                "service_id": svc_id,
                "package_tier": "premium",
                "answers": {"dwelling_size": "4_half", "cleaning_scope": "deep"},
                "addons": ["pets"],
                "photos": [{"filename": "cuisine.png", "data_url": tiny_png}],
                "source_channel": "inline",
                "postal_code": "H2J 1K3",
                "timeframe": "this_week",
                "lang": "fr",
                "customer_name": "Amélie Gagnon",
                "customer_email": "amelie.gagnon@exemple.ca",
                "customer_phone": "514-555-8822",
                "notes": "Sonner au 2e étage.",
                "consent_granted": True,
                "honeypot": "",
            },
            use_cookies=False,
        )
        self.assertEqual(st_lead, 201)
        created = json.loads(raw_lead)
        self.assertTrue(created["reference"].startswith("MTL-"))
        self.assertEqual(created["package_tier"], "premium")
        self.assertEqual(created["quote"]["package_tier"], "premium")
        self.assertEqual(len(created["photos"]), 1)
        self.assertIn("/quote/", created["quote_pdf_url"])
        self.assertGreater(created["quote"]["tax_min"]["tps_cents"], 0)
        self.assertGreater(created["quote"]["tax_min"]["tvq_cents"], 0)
        self.assertIn("/optout/", created["optout_url"])
        self.assertGreaterEqual(created["scheduled_followups"], 3)

        # Verify printable quote page auth + photo retrieval
        token = created["optout_url"].rsplit("/", 1)[-1]
        st_q_403, _, _ = self._req(
            "GET", f"/quote/{created['reference']}?token=wrong", use_cookies=False
        )
        self.assertEqual(st_q_403, 403)

        st_q_ok, _, q_html = self._req(
            "GET", f"/quote/{created['reference']}?token={token}", use_cookies=False
        )
        self.assertEqual(st_q_ok, 200)
        self.assertIn(b"__DEVISMTL_QUOTE_DOC__", q_html)

        photo_url = created["photos"][0]["url"]
        st_ph, hdr_ph, bytes_ph = self._req("GET", photo_url, use_cookies=False)
        self.assertEqual(st_ph, 200)
        self.assertEqual(hdr_ph.get("content-type"), "image/png")
        self.assertTrue(bytes_ph.startswith(b"\x89PNG\r\n\x1a\n"))

        # Record funnel events & check via stats later
        for ev in ("widget_loaded", "step_2", "step_3", "step_4", "lead_submitted"):
            st_ev, _, _ = self._req(
                "POST",
                "/api/public/tenants/menage-montreal/events",
                {"event_type": ev, "channel": "inline", "session_id": "sess-qa-1"},
                use_cookies=False,
            )
            self.assertEqual(st_ev, 201)

        # Verify CASL opt-out page works via token
        st_opt_api, _, raw_opt_api = self._req(
            "POST", f"/api/public/optout/{token}", {}, use_cookies=False
        )
        self.assertEqual(st_opt_api, 200)
        self.assertTrue(json.loads(raw_opt_api)["ok"])

        st_opt_page, _, html_opt = self._req(
            "GET", f"/optout/{token}", use_cookies=False
        )
        self.assertEqual(st_opt_page, 200)
        self.assertIn(b"__DEVISMTL_OPTOUT__", html_opt)

    def test_admin_auth_crm_followups_and_loi25_delete(self) -> None:
        # Unauthenticated admin request blocked
        st_unauth, _, _ = self._req("GET", "/api/admin/tenants")
        self.assertEqual(st_unauth, 401)

        # Login with demo credentials
        st_login, hdrs_login, raw_login = self._req(
            "POST",
            "/api/auth/login",
            {"email": "admin@devismtl.ca", "password": "Montreal2026!"},
        )
        self.assertEqual(st_login, 200)
        self.assertTrue(json.loads(raw_login)["ok"])
        self.assertIn("devis_mtl_session=", hdrs_login.get("set-cookie", ""))

        # Verify /api/auth/me and tenants list
        st_me, _, _ = self._req("GET", "/api/auth/me")
        self.assertEqual(st_me, 200)
        st_tens, _, raw_tens = self._req("GET", "/api/admin/tenants")
        self.assertEqual(st_tens, 200)
        tenants_list = json.loads(raw_tens)["tenants"]
        self.assertEqual(len(tenants_list), 6)
        self.assertIn("thermopompe-mtl", [t["slug"] for t in tenants_list])

        # Create a brand new Montreal tenant
        st_new_t, _, raw_new_t = self._req(
            "POST",
            "/api/admin/tenants",
            {
                "business_name": "Toiture Ville-Marie Inc.",
                "industry": "pressure_washing",
                "phone": "514-555-9090",
                "email": "devis@toiturevm.ca",
                "default_lang": "fr",
            },
        )
        self.assertEqual(st_new_t, 201)
        new_slug = json.loads(raw_new_t)["tenant"]["slug"]
        self.assertEqual(new_slug, "toiture-ville-marie-inc")

        # Stats, leads, CSV export on seeded tenant
        st_stats, _, raw_stats = self._req("GET", "/api/admin/tenants/menage-montreal/stats")
        self.assertEqual(st_stats, 200)
        stats = json.loads(raw_stats)
        self.assertGreaterEqual(stats["total_leads"], 2)
        self.assertIn("funnel", stats)
        self.assertGreaterEqual(stats["funnel"]["widget_loaded"], 1)

        st_leads, _, raw_leads = self._req("GET", "/api/admin/tenants/menage-montreal/leads")
        self.assertEqual(st_leads, 200)
        leads = json.loads(raw_leads)["leads"]
        target_lead = leads[0]

        st_csv, hdrs_csv, raw_csv = self._req(
            "GET", "/api/admin/tenants/menage-montreal/leads.csv"
        )
        self.assertEqual(st_csv, 200)
        self.assertTrue(raw_csv.startswith(b"\xef\xbb\xbf"))
        self.assertIn("text/csv", hdrs_csv.get("content-type", ""))

        # PATCH lead status + internal_notes
        st_patch, _, raw_patch = self._req(
            "PATCH",
            f"/api/admin/tenants/menage-montreal/leads/{target_lead['id']}",
            {"status": "booked", "internal_notes": "Confirmé pour vendredi matin."},
        )
        self.assertEqual(st_patch, 200)
        patched = json.loads(raw_patch)["lead"]
        self.assertEqual(patched["status"], "booked")
        self.assertEqual(patched["notes"], "Confirmé pour vendredi matin.")

        # Follow-ups run endpoint
        st_run, _, raw_run = self._req(
            "POST",
            "/api/admin/tenants/menage-montreal/followups/run",
            {"force_all": True},
        )
        self.assertEqual(st_run, 200)
        self.assertIn("processed", json.loads(raw_run))

        # Permanent delete (Loi 25)
        st_del, _, _ = self._req(
            "DELETE", f"/api/admin/tenants/menage-montreal/leads/{target_lead['id']}"
        )
        self.assertEqual(st_del, 200)

        st_leads_after, _, raw_leads_after = self._req(
            "GET", "/api/admin/tenants/menage-montreal/leads"
        )
        self.assertEqual(st_leads_after, 200)
        remaining_ids = [l["id"] for l in json.loads(raw_leads_after)["leads"]]
        self.assertNotIn(target_lead["id"], remaining_ids)

        # Logout clears session
        st_out, _, _ = self._req("POST", "/api/auth/logout", {})
        self.assertEqual(st_out, 200)
        st_after_out, _, _ = self._req("GET", "/api/admin/tenants")
        self.assertEqual(st_after_out, 401)

    def test_simulator_checkout_promo_postal_directory_and_orders(self) -> None:
        # New public pages & promotional assets load
        for route in ("/simulator", "/checkout", "/promo", "/static/promo/ad-square.jpg", "/static/promo/ad-story.jpg", "/static/promo/banner-wide.jpg"):
            st, _, body = self._req("GET", route, use_cookies=False)
            self.assertEqual(st, 200, route)
            self.assertGreater(len(body), 100, route)

        # Quebec-wide postal directory & global postal check
        st_dir, _, raw_dir = self._req(
            "GET", "/api/public/postal-directory?q=Brossard", use_cookies=False
        )
        self.assertEqual(st_dir, 200)
        dir_data = json.loads(raw_dir)
        self.assertGreaterEqual(dir_data["total_matches"], 4)
        self.assertGreater(dir_data["total_indexed_fsas"], 250)

        st_gp, _, raw_gp = self._req(
            "POST",
            "/api/public/postal-check",
            {"postal_code": "G1R 4P5", "coverage_scope": "all_quebec"},
            use_cookies=False,
        )
        self.assertEqual(st_gp, 200)
        gp = json.loads(raw_gp)
        self.assertTrue(gp["valid"])
        self.assertTrue(gp["is_quebec"])
        self.assertTrue(gp["serviced"])
        self.assertEqual(gp["zone_id"], "quebec_regions")

        # Plans & checkout preview
        st_pl, _, raw_pl = self._req("GET", "/api/public/plans", use_cookies=False)
        self.assertEqual(st_pl, 200)
        self.assertEqual(len(json.loads(raw_pl)["plans"]), 3)

        st_prev, _, raw_prev = self._req(
            "POST",
            "/api/public/checkout/preview",
            {
                "plan_id": "pro",
                "billing_cycle": "monthly",
                "setup_addon": False,
                "promo_code": "QUEBEC20",
                "billing_postal_code": "H7V 2B4",
                "lang": "fr",
            },
            use_cookies=False,
        )
        self.assertEqual(st_prev, 200)
        prev = json.loads(raw_prev)
        self.assertEqual(prev["promo_discount_pct"], 20)
        self.assertIn("Laval", prev["billing_region"])

        # Self-serve checkout provisions tenant + order + invoice page
        st_ck, _, raw_ck = self._req(
            "POST",
            "/api/public/checkout",
            {
                "plan_id": "pro",
                "billing_cycle": "monthly",
                "setup_addon": True,
                "promo_code": "LAVAL20",
                "business_name": "Émondage Laval & Rive-Sud",
                "customer_name": "Marc-André Roy",
                "customer_email": "marc@emondagelaval.ca",
                "customer_phone": "450-555-0199",
                "billing_postal_code": "H7V 2B4",
                "industry": "landscaping",
                "coverage_scope": "all_quebec",
                "payment_method": "invoice",
                "lang": "fr",
            },
            use_cookies=False,
        )
        self.assertEqual(st_ck, 201)
        ck = json.loads(raw_ck)
        order_num = ck["order"]["order_number"]
        token = ck["order"]["access_token"]
        slug = ck["tenant"]["slug"]
        self.assertEqual(ck["order"]["payment_status"], "pending")
        self.assertTrue(ck["order"]["license_key"].startswith("DMTL-"))

        # Order invoice page token security
        st_ord_403, _, _ = self._req("GET", f"/order/{order_num}?token=bad", use_cookies=False)
        self.assertEqual(st_ord_403, 403)
        st_ord_ok, _, ord_html = self._req(
            "GET", f"/order/{order_num}?token={token}", use_cookies=False
        )
        self.assertEqual(st_ord_ok, 200)
        self.assertIn(b"__DEVISMTL_ORDER_DOC__", ord_html)

        # Newly provisioned tenant works immediately on /q/<slug> & /calculate
        st_q, _, _ = self._req("GET", f"/q/{slug}", use_cookies=False)
        self.assertEqual(st_q, 200)
        st_calc, _, raw_calc = self._req(
            "POST",
            f"/api/public/tenants/{slug}/calculate",
            {"service_id": "lawn_care", "postal_code": "G1R 4P5"},
            use_cookies=False,
        )
        self.assertEqual(st_calc, 200)
        self.assertTrue(json.loads(raw_calc)["serviced"])

        # Simulate Stripe webhook marking invoice paid with valid Stripe-Signature
        import hashlib
        import hmac
        import os
        import time

        wh_secret = "whsec_integration_test_secret"
        old_wh_secret = os.environ.get("STRIPE_WEBHOOK_SECRET")
        os.environ["STRIPE_WEBHOOK_SECRET"] = wh_secret
        try:
            wh_payload = {
                "type": "checkout.session.completed",
                "data": {
                    "object": {
                        "id": "cs_test_123",
                        "customer": "cus_123",
                        "payment_status": "paid",
                        "amount_total": ck["order"]["total_cents"],
                        "metadata": {"order_number": order_num},
                    }
                },
            }
            wh_bytes = json.dumps(wh_payload).encode("utf-8")
            ts = str(int(time.time()))
            v1_sig = hmac.new(
                wh_secret.encode("utf-8"),
                f"{ts}.".encode("utf-8") + wh_bytes,
                hashlib.sha256,
            ).hexdigest()
            req_wh = urllib.request.Request(
                f"{self.base}/api/public/stripe-webhook",
                data=wh_bytes,
                method="POST",
                headers={
                    "Content-Type": "application/json",
                    "Stripe-Signature": f"t={ts},v1={v1_sig}",
                },
            )
            with urllib.request.urlopen(req_wh, timeout=5) as resp_wh:
                st_wh = resp_wh.status
            self.assertEqual(st_wh, 200)
        finally:
            if old_wh_secret is None:
                os.environ.pop("STRIPE_WEBHOOK_SECRET", None)
            else:
                os.environ["STRIPE_WEBHOOK_SECRET"] = old_wh_secret

        # Login as admin and check orders + zone scope preset
        st_login, _, _ = self._req(
            "POST",
            "/api/auth/login",
            {"email": "admin@devismtl.ca", "password": "Montreal2026!"},
        )
        self.assertEqual(st_login, 200)

        st_ords, _, raw_ords = self._req("GET", "/api/admin/orders")
        self.assertEqual(st_ords, 200)
        ords = json.loads(raw_ords)
        matched = [o for o in ords["orders"] if o["order_number"] == order_num]
        self.assertEqual(len(matched), 1)
        self.assertEqual(matched[0]["payment_status"], "paid")
        self.assertGreater(ords["summary"]["mrr_cents"], 0)

        st_scope, _, _ = self._req(
            "POST",
            f"/api/admin/tenants/{slug}/zone-scope",
            {"coverage_scope": "montreal_only"},
        )
        self.assertEqual(st_scope, 200)

        st_calc_after, _, raw_calc_after = self._req(
            "POST",
            f"/api/public/tenants/{slug}/calculate",
            {"service_id": "lawn_care", "postal_code": "H7V 2B4"},
            use_cookies=False,
        )
        self.assertEqual(st_calc_after, 200)
        self.assertFalse(json.loads(raw_calc_after)["serviced"])


if __name__ == "__main__":
    unittest.main()
