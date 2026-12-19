#!/usr/bin/env python3
"""Pre-compute real DevisMTL quotes for the static product website.

This script imports the REAL quote engine (app.pricing / app.montreal /
app.quebec_fsas / app.presets) and runs ``calculate_quote`` for every demo
preset and service across a representative set of options and postal codes.
The results are written to ``site/data/quotes.json``, which the website's
"Try it" playground reads (with one ``site/data/quotes/<preset>.json`` file
per trade, loaded on demand). The website never computes a price itself: if a
combination is not in the file, the page says so.

Usage:
    python3 scripts/build_site_data.py           # write site/data/quotes.json
    python3 scripts/build_site_data.py --check   # exit 1 if the file is stale
"""

from __future__ import annotations

import argparse
import json
import sys
from itertools import combinations, product
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.montreal import TPS_RATE, TVQ_RATE, detect_montreal_zone  # noqa: E402
from app.presets import build_default_tenant_config, list_presets  # noqa: E402
from app.pricing import calculate_quote, resolve_tenant_postal_zone  # noqa: E402

SITE = ROOT / "site"

# One sample postal code per service zone, plus one outside Quebec to show
# the "not served" answer. Neighbourhood names come from the engine itself.
SAMPLE_POSTAL_CODES = [
    "H2T 1S6",  # Island of Montreal (Plateau-Mont-Royal)
    "H7N 5H9",  # Laval
    "J4K 2T5",  # South Shore (Longueuil)
    "J7E 4H4",  # North Shore (Sainte-Thérèse)
    "G1R 4P5",  # Quebec City
    "M5V 3L9",  # Toronto: outside Quebec, not served
]

# Each quote is stored as a positional array to keep the file small:
QUOTE_LAYOUT = [
    "line_items: [[label_index, amount_cents], ...] (labels are in service.labels as [fr, en])",
    "subtotal_min_cents",
    "subtotal_max_cents",
    "tps_min_cents",
    "tps_max_cents",
    "tvq_min_cents",
    "tvq_max_cents",
    "total_min_cents",
    "total_max_cents",
    "zone_surcharge_cents",
    "then one entry per tier (same order as data.tiers): [subtotal_min, subtotal_max, total_min, total_max]",
]

# Add-on combinations: none, or any one add-on.
MAX_ADDONS = 1
# Number fields: every value when the range is small, otherwise this many
# evenly spread values (always including min, default and max).
MAX_NUMBER_VALUES = 5


def _number_values(field: dict[str, Any]) -> list[int | float]:
    lo = field.get("min", 0)
    hi = field.get("max", lo)
    step = field.get("step", 1) or 1
    default = field.get("default", lo)
    count = int((hi - lo) / step) + 1
    if count <= MAX_NUMBER_VALUES:
        values = {lo + i * step for i in range(count)}
    else:
        values = {lo, default, hi}
        # Fill with evenly spread values snapped to the step grid.
        for i in range(1, MAX_NUMBER_VALUES - 1):
            raw = lo + (hi - lo) * i / (MAX_NUMBER_VALUES - 1)
            values.add(lo + round((raw - lo) / step) * step)
            if len(values) >= MAX_NUMBER_VALUES:
                break
    return sorted(values)


def _field_choices(field: dict[str, Any]) -> list[str]:
    if field.get("type", "select") == "select":
        return [str(o["value"]) for o in field.get("options", [])]
    return [str(v) for v in _number_values(field)]


def _addon_sets(addons: list[dict[str, Any]]) -> list[tuple[str, ...]]:
    ids = sorted(str(a["id"]) for a in addons)
    sets: list[tuple[str, ...]] = []
    for size in range(0, min(MAX_ADDONS, len(ids)) + 1):
        sets.extend(combinations(ids, size))
    return sets


def quote_key(field_values: list[str], addon_ids: tuple[str, ...] | list[str], postal: str) -> str:
    """Key format shared with site/js/playground.js."""
    return "|".join([",".join(field_values), "+".join(sorted(addon_ids)), postal])


def _public_field(field: dict[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {
        "id": field["id"],
        "type": field.get("type", "select"),
        "label_fr": field.get("label_fr", field["id"]),
        "label_en": field.get("label_en", field["id"]),
        "default": str(field.get("default", "")),
    }
    if out["type"] == "select":
        out["options"] = [
            {"value": str(o["value"]), "label_fr": o.get("label_fr", ""), "label_en": o.get("label_en", "")}
            for o in field.get("options", [])
        ]
    else:
        out["values"] = _field_choices(field)
    return out


def _pack(q: dict[str, Any], tier_ids: list[str], label_id: Any) -> list[Any]:
    """Compact positional form of one engine result (see QUOTE_LAYOUT)."""
    packed: list[Any] = [
        [[label_id(li["label_fr"], li["label_en"]), li["amount_cents"]] for li in q["line_items"]],
        q["subtotal_min_cents"],
        q["subtotal_max_cents"],
        q["tax_min"]["tps_cents"],
        q["tax_max"]["tps_cents"],
        q["tax_min"]["tvq_cents"],
        q["tax_max"]["tvq_cents"],
        q["tax_min"]["total_cents"],
        q["tax_max"]["total_cents"],
        q["zone_surcharge_cents"],
    ]
    for tid in tier_ids:
        t = q["tier_quotes"][tid]
        packed.append([t["subtotal_min_cents"], t["subtotal_max_cents"], t["total_min_cents"], t["total_max_cents"]])
    return packed


def _build_service(
    tenant: dict[str, Any], service: dict[str, Any], postals: list[dict[str, Any]]
) -> tuple[dict[str, Any], dict[str, Any]]:
    fields = service.get("fields", [])
    labels: list[list[str]] = []
    label_index: dict[tuple[str, str], int] = {}
    quotes: dict[str, Any] = {}

    def label_id(fr: str, en: str) -> int:
        key = (fr, en)
        if key not in label_index:
            label_index[key] = len(labels)
            labels.append([fr, en])
        return label_index[key]

    served = [p for p in postals if p["serviced"]]
    tier_ids = [str(t["id"]) for t in tenant["tiers"]]
    for values in product(*[_field_choices(f) for f in fields]):
        answers = {f["id"]: v for f, v in zip(fields, values)}
        for addon_ids in _addon_sets(service.get("addons", [])):
            for postal in served:
                q = calculate_quote(tenant, service["id"], answers, list(addon_ids), postal["code"], lang="fr")
                assert q["serviced"], postal
                quotes[quote_key(list(values), addon_ids, postal["code"])] = _pack(q, tier_ids, label_id)

    return {
        "id": service["id"],
        "icon": service.get("icon", ""),
        "name_fr": service.get("name_fr", service["id"]),
        "name_en": service.get("name_en", service["id"]),
        "description_fr": service.get("description_fr", ""),
        "description_en": service.get("description_en", ""),
        "fields": [_public_field(f) for f in fields],
        "addons": [
            {"id": str(a["id"]), "label_fr": a.get("label_fr", ""), "label_en": a.get("label_en", "")}
            for a in service.get("addons", [])
        ],
        "labels": labels,
        "quote_count": len(quotes),
    }, quotes


def build_data() -> dict[str, str]:
    """Return {relative path under site/: file text} for every generated file."""
    presets_out = []
    quote_files: dict[str, dict[str, Any]] = {p["id"]: {} for p in list_presets()}
    tiers_out: list[dict[str, Any]] = []
    postals_out: list[dict[str, Any]] = []
    for preset in list_presets():
        tenant = build_default_tenant_config(preset["id"])
        postals = []
        for code in SAMPLE_POSTAL_CODES:
            info = detect_montreal_zone(code)
            serviced, surcharge = resolve_tenant_postal_zone(tenant, info)
            postals.append(
                {
                    "code": info["postal_code"] or code,
                    "zone_id": info["zone_id"],
                    "zone_fr": info["zone_name_fr"],
                    "zone_en": info["zone_name_en"],
                    "place_fr": info["borough_fr"] or info["region_fr"],
                    "place_en": info["borough_en"] or info["region_en"],
                    "serviced": serviced,
                    "surcharge_cents": surcharge,
                }
            )
        if not postals_out:
            postals_out = postals
            tiers_out = [
                {
                    "id": t["id"],
                    "name_fr": t["name_fr"],
                    "name_en": t["name_en"],
                    "badge_fr": t.get("badge_fr", ""),
                    "badge_en": t.get("badge_en", ""),
                    "multiplier": t["multiplier"],
                }
                for t in tenant["tiers"]
            ]
        elif postals != postals_out:
            raise RuntimeError("Presets disagree on postal zones; the site assumes one shared zone table.")
        services = []
        for svc in tenant["services"]:
            meta, quotes = _build_service(tenant, svc, postals)
            services.append(meta)
            quote_files[preset["id"]][svc["id"]] = quotes
        presets_out.append(
            {
                "id": preset["id"],
                "icon": preset.get("icon", ""),
                "name_fr": preset["name_fr"],
                "name_en": preset["name_en"],
                "quotes_file": f"data/quotes/{preset['id']}.json",
                "services": services,
            }
        )

    index = {
        "generator": "scripts/build_site_data.py",
        "note": "Every number below was computed by app.pricing.calculate_quote. Do not edit by hand.",
        "tax": {"tps_rate": str(TPS_RATE), "tvq_rate": str(TVQ_RATE)},
        "max_addons": MAX_ADDONS,
        "quote_layout": QUOTE_LAYOUT,
        "postal_codes": postals_out,
        "tiers": tiers_out,
        "presets": presets_out,
    }
    files = {"data/quotes.json": render(index)}
    for preset_id, by_service in quote_files.items():
        files[f"data/quotes/{preset_id}.json"] = render(by_service)
    return files


def render(data: dict[str, Any]) -> str:
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="fail if site/data/ is out of date")
    args = parser.parse_args(argv)

    files = build_data()
    if args.check:
        stale = [rel for rel, text in files.items() if _read(SITE / rel) != text]
        expected = set(files)
        extra = {p.relative_to(SITE).as_posix() for p in (SITE / "data").rglob("*.json")} - expected
        if stale or extra:
            for rel in stale:
                print(f"out of date: site/{rel}", file=sys.stderr)
            for rel in sorted(extra):
                print(f"not generated (remove it): site/{rel}", file=sys.stderr)
            print("Run: python3 scripts/build_site_data.py", file=sys.stderr)
            return 1
        print(f"site/data is up to date ({len(files)} files).")
        return 0

    for rel, text in files.items():
        path = SITE / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        print(f"Wrote site/{rel} ({len(text) // 1024} KiB)")
    return 0


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


if __name__ == "__main__":
    raise SystemExit(main())
