"""Unit tests for Greater Montreal postal routing, TPS/TVQ math, presets, and pricing."""

from __future__ import annotations

import unittest

from app.billing import calculate_checkout_totals, verify_stripe_signature
from app.montreal import (
    calculate_quebec_taxes,
    detect_montreal_zone,
    format_cad,
    get_postal_coverage_summary,
    normalize_postal_code,
    search_quebec_postal_directory,
)
from app.presets import build_default_tenant_config, get_preset, list_presets
from app.pricing import calculate_quote


class TestMontrealGeographyAndTaxes(unittest.TestCase):
    def test_normalize_postal_code(self) -> None:
        self.assertEqual(normalize_postal_code("h2y1c6"), "H2Y 1C6")
        self.assertEqual(normalize_postal_code("  H7V-2b4 "), "H7V 2B4")
        with self.assertRaises(ValueError):
            normalize_postal_code("12345")
        with self.assertRaises(ValueError):
            normalize_postal_code("")

    def test_detect_montreal_zones(self) -> None:
        plateau = detect_montreal_zone("H2J 1K3")
        self.assertTrue(plateau["valid"])
        self.assertEqual(plateau["zone_id"], "montreal_island")
        self.assertIn("Plateau", plateau["borough_fr"])

        laval = detect_montreal_zone("h7v2b4")
        self.assertTrue(laval["valid"])
        self.assertEqual(laval["zone_id"], "laval")
        self.assertEqual(laval["borough_fr"], "Chomedey")

        south_shore = detect_montreal_zone("J4W 1A1")
        self.assertTrue(south_shore["valid"])
        self.assertEqual(south_shore["zone_id"], "south_shore")
        self.assertEqual(south_shore["borough_fr"], "Brossard")

        north_shore = detect_montreal_zone("J6W 3P1")
        self.assertTrue(north_shore["valid"])
        self.assertEqual(north_shore["zone_id"], "north_shore")
        self.assertEqual(north_shore["borough_fr"], "Terrebonne")

        toronto = detect_montreal_zone("M5V 2T6")
        self.assertTrue(toronto["valid"])
        self.assertEqual(toronto["zone_id"], "outside_area")

        invalid = detect_montreal_zone("INVALID")
        self.assertFalse(invalid["valid"])
        self.assertEqual(invalid["zone_id"], "invalid")

    def test_calculate_quebec_taxes_decimal_precision(self) -> None:
        # $100.00 -> TPS $5.00 (500 cents), TVQ $9.98 (997.5 rounds half-up to 998 cents)
        res = calculate_quebec_taxes(10000, charge_taxes=True)
        self.assertEqual(res["tps_cents"], 500)
        self.assertEqual(res["tvq_cents"], 998)
        self.assertEqual(res["total_cents"], 11498)

        # $200.00 -> TPS $10.00 (1000), TVQ $19.95 (1995)
        res2 = calculate_quebec_taxes(20000, charge_taxes=True)
        self.assertEqual(res2["tps_cents"], 1000)
        self.assertEqual(res2["tvq_cents"], 1995)
        self.assertEqual(res2["total_cents"], 22995)

        # Tax-exempt option
        exempt = calculate_quebec_taxes(15000, charge_taxes=False)
        self.assertEqual(exempt["tps_cents"], 0)
        self.assertEqual(exempt["tvq_cents"], 0)
        self.assertEqual(exempt["total_cents"], 15000)

    def test_format_cad_bilingual(self) -> None:
        self.assertEqual(format_cad(125050, "fr"), "1 250,50 $")
        self.assertEqual(format_cad(125050, "en"), "$1,250.50 CAD")
        self.assertEqual(format_cad(9500, "fr"), "95,00 $")
        self.assertEqual(format_cad(9500, "en"), "$95.00 CAD")


class TestPresetsAndPricingEngine(unittest.TestCase):
    def test_all_six_presets_calculate_cleanly(self) -> None:
        presets = list_presets()
        self.assertEqual(len(presets), 6)
        for preset in presets:
            cfg = build_default_tenant_config(preset["id"])
            svc = cfg["services"][0]
            quote = calculate_quote(
                cfg,
                svc["id"],
                answers={},
                addons=[],
                postal_code="H2J 1K3",
                lang="fr",
            )
            self.assertTrue(quote["serviced"])
            self.assertEqual(quote["zone_surcharge_cents"], 0)
            self.assertEqual(quote["package_tier"], "essential")
            self.assertIn("tier_quotes", quote)
            self.assertEqual(
                set(quote["tier_quotes"].keys()),
                {"essential", "recommended", "premium"},
            )
            self.assertGreater(quote["subtotal_min_cents"], 0)
            self.assertGreaterEqual(
                quote["subtotal_max_cents"], quote["subtotal_min_cents"]
            )
            self.assertGreater(quote["tax_min"]["tps_cents"], 0)
            self.assertGreater(quote["tax_min"]["tvq_cents"], 0)
            self.assertEqual(
                quote["tax_min"]["total_cents"],
                quote["subtotal_min_cents"]
                + quote["tax_min"]["tps_cents"]
                + quote["tax_min"]["tvq_cents"],
            )

    def test_package_tiers_ordering_and_multipliers(self) -> None:
        cfg = build_default_tenant_config("heat_pump")
        svc_id = cfg["services"][0]["id"]
        q_ess = calculate_quote(cfg, svc_id, {}, [], "H3Y 1R2", package_tier="essential")
        q_rec = calculate_quote(cfg, svc_id, {}, [], "H3Y 1R2", package_tier="recommended")
        q_prem = calculate_quote(cfg, svc_id, {}, [], "H3Y 1R2", package_tier="premium")
        self.assertEqual(q_ess["package_tier"], "essential")
        self.assertEqual(q_rec["package_tier"], "recommended")
        self.assertEqual(q_prem["package_tier"], "premium")
        self.assertLess(q_ess["subtotal_min_cents"], q_rec["subtotal_min_cents"])
        self.assertLess(q_rec["subtotal_min_cents"], q_prem["subtotal_min_cents"])
        self.assertEqual(
            q_prem["subtotal_min_cents"],
            q_ess["tier_quotes"]["premium"]["subtotal_min_cents"],
        )

    def test_zone_surcharge_and_multipliers(self) -> None:
        cfg = build_default_tenant_config("moving")
        svc_id = get_preset("moving")["services"][0]["id"]

        mtl_regular = calculate_quote(
            cfg,
            svc_id,
            answers={"dwelling_size": "4_half", "stairs_flights": 2, "season": "regular"},
            addons=["appliances"],
            postal_code="H2J 1K3",
        )
        south_shore_peak = calculate_quote(
            cfg,
            svc_id,
            answers={
                "dwelling_size": "4_half",
                "stairs_flights": 2,
                "season": "july1_peak",
            },
            addons=["appliances"],
            postal_code="J4W 1A1",
        )
        self.assertEqual(mtl_regular["zone_surcharge_cents"], 0)
        self.assertEqual(south_shore_peak["zone_surcharge_cents"], 3000)
        self.assertGreater(
            south_shore_peak["subtotal_min_cents"], mtl_regular["subtotal_min_cents"]
        )

    def test_outside_area_not_serviced(self) -> None:
        cfg = build_default_tenant_config("cleaning")
        svc_id = cfg["services"][0]["id"]
        quote = calculate_quote(cfg, svc_id, {}, [], "M5V 2T6")
        self.assertFalse(quote["serviced"])
        self.assertEqual(quote["zone_surcharge_cents"], 0)

    def test_unknown_service_raises(self) -> None:
        cfg = build_default_tenant_config("cleaning")
        with self.assertRaises(ValueError):
            calculate_quote(cfg, "nonexistent_service", {}, [], "H2J 1K3")

    def test_all_quebec_regions_and_fsa_overrides(self) -> None:
        cases = [
            ("H1A 1A1", "montreal_island", True, "Pointe-aux-Trembles"),
            ("H9R 1A1", "montreal_island", True, "Pointe-Claire"),
            ("H7X 3T1", "laval", True, "Sainte-Dorothée"),
            ("J4K 1T2", "south_shore", True, "Longueuil"),
            ("J6J 1A1", "south_shore", True, "Châteauguay"),
            ("J7V 1A1", "north_shore", True, "Vaudreuil-Dorion"),
            ("G1R 4P5", "quebec_regions", True, "Vieux-Québec"),
            ("G6V 1A1", "quebec_regions", True, "Lévis"),
            ("J1H 1A1", "quebec_regions", True, "Sherbrooke"),
            ("J8X 1A1", "quebec_regions", True, "Gatineau"),
            ("G8Z 1A1", "quebec_regions", True, "Trois-Rivières"),
            ("G7H 1A1", "quebec_regions", True, "Saguenay"),
            ("G5L 1A1", "quebec_regions", True, "Rimouski"),
            ("J9X 1A1", "quebec_regions", True, "Rouyn-Noranda"),
            ("K1A 0A6", "outside_area", False, ""),
        ]
        for postal, expected_zone, expected_qc, expected_city in cases:
            info = detect_montreal_zone(postal)
            self.assertTrue(info["valid"], postal)
            self.assertEqual(info["zone_id"], expected_zone, postal)
            self.assertEqual(info["is_quebec"], expected_qc, postal)
            if expected_city:
                self.assertIn(expected_city, info["borough_fr"], postal)

        summary = get_postal_coverage_summary()
        self.assertGreater(summary["total_fsas"], 250)

        dir_laval = search_quebec_postal_directory(zone_id="laval", limit=50)
        self.assertGreaterEqual(dir_laval["total_matches"], 18)

        cfg = build_default_tenant_config("cleaning")
        svc_id = cfg["services"][0]["id"]
        q_qc = calculate_quote(cfg, svc_id, {}, [], "G1R 4P5")
        self.assertTrue(q_qc["serviced"])
        self.assertEqual(q_qc["zone_surcharge_cents"], 6500)

        cfg["fsa_overrides"] = {"G1R": {"enabled": True, "surcharge_cents": 4500}}
        q_override = calculate_quote(cfg, svc_id, {}, [], "G1R 4P5")
        self.assertEqual(q_override["zone_surcharge_cents"], 4500)

    def test_billing_checkout_math_and_stripe_sig(self) -> None:
        import hashlib
        import hmac
        import time

        res = calculate_checkout_totals(
            "pro", billing_cycle="monthly", setup_addon=True, promo_code="QUEBEC20", lang="fr"
        )
        # 7900 + 19900 = 27800; 20% discount = 5560; subtotal = 22240
        self.assertEqual(res["subtotal_cents"], 22240)
        self.assertEqual(res["tps_cents"], 1112)
        self.assertEqual(res["tvq_cents"], 2218)
        self.assertEqual(res["total_cents"], 25570)

        payload = b'{"type":"checkout.session.completed"}'
        secret = "whsec_test_123"
        ts = str(int(time.time()))
        sig = hmac.new(secret.encode(), f"{ts}.".encode() + payload, hashlib.sha256).hexdigest()
        self.assertTrue(verify_stripe_signature(payload, f"t={ts},v1={sig}", secret))
        self.assertFalse(verify_stripe_signature(payload, f"t={ts},v1=deadbeef", secret))
        old_ts = str(int(time.time()) - 600)
        old_sig = hmac.new(secret.encode(), f"{old_ts}.".encode() + payload, hashlib.sha256).hexdigest()
        self.assertFalse(verify_stripe_signature(payload, f"t={old_ts},v1={old_sig}", secret))


if __name__ == "__main__":
    unittest.main()
