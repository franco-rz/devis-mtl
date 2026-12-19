"""Regression tests for the consent record kept as Law 25 / CASL proof."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import threading
import unittest
import urllib.request

from app.db import _DEFAULT_CONSENT, get_connection
from app.server import create_app_server


class TestConsentRecord(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmp.name) / "consent.db"
        self.server = create_app_server(
            host="127.0.0.1", port=0, db_path=self.db_path, seed=True
        )
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=3)
        self._tmp.cleanup()

    def _post_lead(self, consent_text: str) -> dict:
        with urllib.request.urlopen(
            f"{self.base}/api/public/tenants/menage-montreal/config", timeout=5
        ) as resp:
            cfg = json.loads(resp.read())
        body = {
            "service_id": cfg["services"][0]["id"],
            "postal_code": "H2J 1K3",
            "customer_name": "Consent Test",
            "customer_email": "consent@exemple.ca",
            "consent_granted": True,
            "consent_text": consent_text,
        }
        req = urllib.request.Request(
            f"{self.base}/api/public/tenants/menage-montreal/leads",
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            self.assertIn(resp.status, (200, 201))
            return json.loads(resp.read())

    def _stored_consent_text(self) -> str:
        conn = get_connection(self.db_path)
        try:
            row = conn.execute(
                "SELECT consent_text FROM leads WHERE customer_email = ? ORDER BY id DESC LIMIT 1",
                ("consent@exemple.ca",),
            ).fetchone()
        finally:
            conn.close()
        self.assertIsNotNone(row)
        return row["consent_text"]

    def test_exact_wording_shown_is_stored(self) -> None:
        shown = "J'accepte que Ménage Montréal m'envoie cette estimation."
        self._post_lead(shown)
        self.assertEqual(self._stored_consent_text(), shown)

    def test_consent_text_is_capped(self) -> None:
        self._post_lead("x" * 5000)
        self.assertEqual(len(self._stored_consent_text()), 2000)

    def test_default_consent_names_business_and_withdrawal(self) -> None:
        self.assertIn("{entreprise}", _DEFAULT_CONSENT["fr"])
        self.assertIn("{entreprise}", _DEFAULT_CONSENT["en"])
        self.assertIn("États-Unis", _DEFAULT_CONSENT["fr"])
        self.assertIn("withdraw", _DEFAULT_CONSENT["en"])


if __name__ == "__main__":
    unittest.main()
