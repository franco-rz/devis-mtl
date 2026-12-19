"""The product website's playground data must come from the real quote engine."""

from __future__ import annotations

import importlib.util
import json
import random
import unittest
from pathlib import Path

from app.presets import build_default_tenant_config
from app.pricing import calculate_quote

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"

_spec = importlib.util.spec_from_file_location("build_site_data", ROOT / "scripts" / "build_site_data.py")
build_site_data = importlib.util.module_from_spec(_spec)
assert _spec.loader is not None
_spec.loader.exec_module(build_site_data)


class TestSiteData(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.index = json.loads((SITE / "data" / "quotes.json").read_text(encoding="utf-8"))
        cls.files = {
            p["id"]: json.loads((SITE / p["quotes_file"]).read_text(encoding="utf-8")) for p in cls.index["presets"]
        }

    def test_committed_data_matches_engine_output(self) -> None:
        """site/data/* is byte-for-byte what the generator produces today."""
        for rel, text in build_site_data.build_data().items():
            with self.subTest(file=rel):
                self.assertEqual((SITE / rel).read_text(encoding="utf-8"), text, "run python3 scripts/build_site_data.py")

    def test_sampled_quotes_match_fresh_engine_calls(self) -> None:
        """Independently re-run calculate_quote for a sample of stored keys."""
        rng = random.Random(96)
        tier_ids = [t["id"] for t in self.index["tiers"]]
        for preset in self.index["presets"]:
            tenant = build_default_tenant_config(preset["id"])
            for svc in preset["services"]:
                stored = self.files[preset["id"]][svc["id"]]
                self.assertEqual(len(stored), svc["quote_count"])
                for key in rng.sample(sorted(stored), min(25, len(stored))):
                    values, addons, postal = key.split("|")
                    answers = dict(zip([f["id"] for f in svc["fields"]], values.split(",")))
                    q = calculate_quote(tenant, svc["id"], answers, addons.split("+") if addons else [], postal)
                    packed = stored[key]
                    with self.subTest(service=svc["id"], key=key):
                        self.assertEqual(packed[1:3], [q["subtotal_min_cents"], q["subtotal_max_cents"]])
                        self.assertEqual(packed[3:5], [q["tax_min"]["tps_cents"], q["tax_max"]["tps_cents"]])
                        self.assertEqual(packed[5:7], [q["tax_min"]["tvq_cents"], q["tax_max"]["tvq_cents"]])
                        self.assertEqual(packed[7:9], [q["tax_min"]["total_cents"], q["tax_max"]["total_cents"]])
                        self.assertEqual(packed[9], q["zone_surcharge_cents"])
                        lines = [[svc["labels"][i][0], amt] for i, amt in packed[0]]
                        self.assertEqual(lines, [[li["label_fr"], li["amount_cents"]] for li in q["line_items"]])
                        for i, tid in enumerate(tier_ids):
                            tq = q["tier_quotes"][tid]
                            self.assertEqual(
                                packed[10 + i],
                                [tq["subtotal_min_cents"], tq["subtotal_max_cents"], tq["total_min_cents"], tq["total_max_cents"]],
                            )

    def test_every_preset_and_unserved_postal_code(self) -> None:
        from app.presets import list_presets

        self.assertEqual([p["id"] for p in self.index["presets"]], [p["id"] for p in list_presets()])
        served = [p for p in self.index["postal_codes"] if p["serviced"]]
        unserved = [p for p in self.index["postal_codes"] if not p["serviced"]]
        self.assertTrue(served and unserved)
        for preset in self.index["presets"]:
            for svc in preset["services"]:
                stored = self.files[preset["id"]][svc["id"]]
                self.assertFalse(any(k.endswith("|" + p["code"]) for p in unserved for k in stored))
                default_key = build_site_data.quote_key([f["default"] for f in svc["fields"]], [], served[0]["code"])
                self.assertIn(default_key, stored, "the playground's initial selection must be pre-computed")


    def test_every_choice_the_playground_offers_is_precomputed(self) -> None:
        """Any combination a visitor can pick (within max_addons) has a stored quote."""
        from itertools import combinations, product

        served = [p["code"] for p in self.index["postal_codes"] if p["serviced"]]
        for preset in self.index["presets"]:
            for svc in preset["services"]:
                stored = self.files[preset["id"]][svc["id"]]
                choices = [
                    [o["value"] for o in f["options"]] if f["type"] == "select" else f["values"] for f in svc["fields"]
                ]
                addon_ids = [a["id"] for a in svc["addons"]]
                addon_sets = [c for n in range(self.index["max_addons"] + 1) for c in combinations(addon_ids, n)]
                expected = {
                    build_site_data.quote_key(list(v), a, code)
                    for v in product(*choices)
                    for a in addon_sets
                    for code in served
                }
                with self.subTest(service=svc["id"]):
                    self.assertEqual(set(stored), expected)

    def test_small_number_ranges_list_every_value(self) -> None:
        field = {"type": "number", "min": 1, "max": 5, "step": 1, "default": 1}
        self.assertEqual(build_site_data._number_values(field), [1, 2, 3, 4, 5])
        wide = build_site_data._number_values({"type": "number", "min": 0, "max": 100, "step": 10, "default": 20})
        self.assertEqual((wide[0], wide[-1]), (0, 100))
        self.assertIn(20, wide)
        self.assertLessEqual(len(wide), build_site_data.MAX_NUMBER_VALUES)


if __name__ == "__main__":
    unittest.main()
