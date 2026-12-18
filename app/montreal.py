"""Quebec & Greater Montreal postal code routing, TPS/TVQ tax math, and CAD formatting."""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
import re
from typing import Any

from app.config import TPS_RATE, TVQ_RATE
from app.quebec_fsas import QUEBEC_FSA_DIRECTORY, ZONE_CATALOG, get_quebec_fsa_count

_POSTAL_RE = re.compile(r"^[ABCEGHJ-NPRSTVXY]\d[ABCEGHJ-NPRSTV-Z]\d[ABCEGHJ-NPRSTV-Z]\d$")

_ZONE_NAMES: dict[str, tuple[str, str]] = {
    item["id"]: (item["name_fr"], item["name_en"]) for item in ZONE_CATALOG
}


def normalize_postal_code(raw: str) -> str:
    """Normalize a Canadian postal code to 'A1A 1A1' or raise ValueError."""
    if not isinstance(raw, str):
        raise ValueError("Postal code must be a string.")
    cleaned = re.sub(r"[\s-]+", "", raw.strip().upper())
    if not _POSTAL_RE.match(cleaned):
        raise ValueError(f"Invalid Canadian postal code: {raw!r}")
    return f"{cleaned[:3]} {cleaned[3:]}"


def _fallback_quebec_entry(fsa: str) -> dict[str, str] | None:
    """Resolve any valid Quebec FSA prefix (G*, H*, J*) even if newly assigned."""
    if not fsa or fsa == "H0H":
        return None

    first = fsa[0]
    prefix2 = fsa[:2]

    if first == "H":
        if prefix2 == "H7":
            return {
                "zone_id": "laval",
                "region_id": "laval",
                "region_fr": "Laval",
                "region_en": "Laval",
                "city_fr": "Laval",
                "city_en": "Laval",
            }
        if prefix2 in {"H1", "H2", "H3", "H4", "H5", "H8", "H9"}:
            if prefix2 == "H9":
                city_fr, city_en = ("Ouest-de-l'Île", "West Island")
            elif prefix2 == "H1":
                city_fr, city_en = (
                    "Est de Montréal / Anjou / Montréal-Nord",
                    "East Montreal / Anjou / Montréal-Nord",
                )
            else:
                city_fr, city_en = ("Île de Montréal", "Island of Montreal")
            return {
                "zone_id": "montreal_island",
                "region_id": "montreal",
                "region_fr": "Île de Montréal",
                "region_en": "Island of Montreal",
                "city_fr": city_fr,
                "city_en": city_en,
            }
        return {
            "zone_id": "quebec_regions",
            "region_id": "quebec",
            "region_fr": "Québec",
            "region_en": "Quebec",
            "city_fr": f"Secteur {fsa}",
            "city_en": f"Area {fsa}",
        }

    if first == "J":
        if prefix2 in {"J3", "J4", "J5"}:
            return {
                "zone_id": "south_shore",
                "region_id": "monteregie_south_shore",
                "region_fr": "Rive-Sud & Montérégie",
                "region_en": "South Shore & Montérégie",
                "city_fr": "Rive-Sud",
                "city_en": "South Shore",
            }
        if prefix2 in {"J6", "J7"}:
            return {
                "zone_id": "north_shore",
                "region_id": "couronne_nord",
                "region_fr": "Rive-Nord, Couronne & Vaudreuil",
                "region_en": "North Shore & Outer Ring",
                "city_fr": "Rive-Nord",
                "city_en": "North Shore",
            }
        if prefix2 == "J1":
            return {
                "zone_id": "quebec_regions",
                "region_id": "estrie",
                "region_fr": "Estrie (Sherbrooke)",
                "region_en": "Eastern Townships (Sherbrooke)",
                "city_fr": "Estrie",
                "city_en": "Eastern Townships",
            }
        if prefix2 == "J2":
            return {
                "zone_id": "quebec_regions",
                "region_id": "centre_quebec_monteregie",
                "region_fr": "Montérégie / Centre-du-Québec",
                "region_en": "Montérégie / Centre-du-Québec",
                "city_fr": "Montérégie / Centre-du-Québec",
                "city_en": "Montérégie / Centre-du-Québec",
            }
        if prefix2 in {"J8", "J9"}:
            return {
                "zone_id": "quebec_regions",
                "region_id": "outaouais_abitibi",
                "region_fr": "Outaouais / Laurentides / Abitibi",
                "region_en": "Outaouais / Laurentides / Abitibi",
                "city_fr": "Outaouais / Nord-Ouest",
                "city_en": "Outaouais / Northwest QC",
            }
        return {
            "zone_id": "quebec_regions",
            "region_id": "quebec_ouest",
            "region_fr": "Ouest du Québec",
            "region_en": "Western Quebec",
            "city_fr": f"Québec ({fsa})",
            "city_en": f"Quebec ({fsa})",
        }

    if first == "G":
        if prefix2 in {"G1", "G2", "G3"}:
            return {
                "zone_id": "quebec_regions",
                "region_id": "capitale_nationale",
                "region_fr": "Québec / Capitale-Nationale",
                "region_en": "Quebec City / Capitale-Nationale",
                "city_fr": "Québec et environs",
                "city_en": "Quebec City Area",
            }
        if prefix2 in {"G6"}:
            return {
                "zone_id": "quebec_regions",
                "region_id": "chaudiere_appalaches",
                "region_fr": "Lévis / Chaudière-Appalaches",
                "region_en": "Lévis / Chaudière-Appalaches",
                "city_fr": "Lévis / Chaudière-Appalaches",
                "city_en": "Lévis / Chaudière-Appalaches",
            }
        if prefix2 in {"G7"}:
            return {
                "zone_id": "quebec_regions",
                "region_id": "saguenay",
                "region_fr": "Saguenay–Lac-Saint-Jean",
                "region_en": "Saguenay–Lac-Saint-Jean",
                "city_fr": "Saguenay–Lac-Saint-Jean",
                "city_en": "Saguenay–Lac-Saint-Jean",
            }
        if prefix2 in {"G8", "G9"}:
            return {
                "zone_id": "quebec_regions",
                "region_id": "mauricie",
                "region_fr": "Mauricie (Trois-Rivières)",
                "region_en": "Mauricie (Trois-Rivières)",
                "city_fr": "Mauricie / Trois-Rivières",
                "city_en": "Mauricie / Trois-Rivières",
            }
        return {
            "zone_id": "quebec_regions",
            "region_id": "est_quebec",
            "region_fr": "Est du Québec",
            "region_en": "Eastern Quebec",
            "city_fr": f"Est du Québec ({fsa})",
            "city_en": f"Eastern Quebec ({fsa})",
        }

    return None


def detect_montreal_zone(postal_code: str) -> dict[str, Any]:
    """Detect Quebec & Greater Montreal service zone, region, and city/borough from a postal code."""
    try:
        normalized = normalize_postal_code(postal_code or "")
    except ValueError:
        return {
            "valid": False,
            "is_quebec": False,
            "postal_code": "",
            "fsa": "",
            "zone_id": "invalid",
            "zone_name_fr": "Code postal invalide",
            "zone_name_en": "Invalid postal code",
            "region_id": "",
            "region_fr": "",
            "region_en": "",
            "borough_fr": "",
            "borough_en": "",
        }

    fsa = normalized[:3]
    entry: dict[str, str] | None = QUEBEC_FSA_DIRECTORY.get(fsa)
    if entry is None:
        entry = _fallback_quebec_entry(fsa)

    if entry is not None:
        zone_id = entry["zone_id"]
        zone_name_fr, zone_name_en = _ZONE_NAMES.get(
            zone_id, ("Partout au Québec", "All Quebec")
        )
        return {
            "valid": True,
            "is_quebec": True,
            "postal_code": normalized,
            "fsa": fsa,
            "zone_id": zone_id,
            "zone_name_fr": zone_name_fr,
            "zone_name_en": zone_name_en,
            "region_id": entry["region_id"],
            "region_fr": entry["region_fr"],
            "region_en": entry["region_en"],
            "borough_fr": entry["city_fr"],
            "borough_en": entry["city_en"],
        }

    return {
        "valid": True,
        "is_quebec": False,
        "postal_code": normalized,
        "fsa": fsa,
        "zone_id": "outside_area",
        "zone_name_fr": "Hors Québec",
        "zone_name_en": "Outside Quebec",
        "region_id": "outside_qc",
        "region_fr": "Hors Québec",
        "region_en": "Outside Quebec",
        "borough_fr": "",
        "borough_en": "",
    }


detect_quebec_zone = detect_montreal_zone


def search_quebec_postal_directory(
    query: str = "", zone_id: str = "", limit: int = 40
) -> dict[str, Any]:
    """Search indexed Quebec FSAs by FSA prefix, city/borough, or region."""
    q = (query or "").strip().lower()
    z_filter = (zone_id or "").strip()
    max_items = max(1, min(500, int(limit or 40)))

    matches = []
    for fsa in sorted(QUEBEC_FSA_DIRECTORY.keys()):
        item = QUEBEC_FSA_DIRECTORY[fsa]
        if z_filter and item["zone_id"] != z_filter:
            continue
        if q:
            haystack = " ".join(
                (
                    item["fsa"],
                    item["city_fr"],
                    item["city_en"],
                    item["region_fr"],
                    item["region_en"],
                    item["zone_id"],
                )
            ).lower()
            if q not in haystack:
                continue
        zone_fr, zone_en = _ZONE_NAMES.get(item["zone_id"], ("Québec", "Quebec"))
        matches.append(
            {
                **item,
                "zone_name_fr": zone_fr,
                "zone_name_en": zone_en,
                "sample_postal_code": f"{item['fsa']} 1A1",
            }
        )

    return {
        "total_indexed_fsas": get_quebec_fsa_count(),
        "total_matches": len(matches),
        "zones": ZONE_CATALOG,
        "results": matches[:max_items],
    }


def get_postal_coverage_summary() -> dict[str, Any]:
    """Return counts of indexed Quebec FSAs grouped by zone."""
    counts: dict[str, int] = {z["id"]: 0 for z in ZONE_CATALOG}
    for entry in QUEBEC_FSA_DIRECTORY.values():
        zid = entry["zone_id"]
        counts[zid] = counts.get(zid, 0) + 1
    return {
        "total_fsas": get_quebec_fsa_count(),
        "zones": [
            {**z, "fsa_count": counts.get(z["id"], 0)} for z in ZONE_CATALOG
        ],
    }


def calculate_quebec_taxes(
    subtotal_cents: int, charge_taxes: bool = True
) -> dict[str, int]:
    """Compute Quebec TPS (5%) and TVQ (9.975%) in integer cents with ROUND_HALF_UP."""
    subtotal = int(subtotal_cents)
    if not charge_taxes:
        return {
            "subtotal_cents": subtotal,
            "tps_cents": 0,
            "tvq_cents": 0,
            "total_cents": subtotal,
        }

    sub_dec = Decimal(subtotal)
    tps_cents = int((sub_dec * TPS_RATE).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    tvq_cents = int((sub_dec * TVQ_RATE).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    return {
        "subtotal_cents": subtotal,
        "tps_cents": tps_cents,
        "tvq_cents": tvq_cents,
        "total_cents": subtotal + tps_cents + tvq_cents,
    }


def format_cad(cents: int, lang: str = "fr") -> str:
    """Format integer cents as Quebec French ('1 250,50 $') or English ('$1,250.50 CAD')."""
    value = int(cents)
    sign = "-" if value < 0 else ""
    abs_val = abs(value)
    dollars = abs_val // 100
    rem = abs_val % 100

    if (lang or "fr").lower().startswith("en"):
        return f"{sign}${dollars:,}.{rem:02d} CAD"

    int_part = f"{dollars:,}".replace(",", " ")
    return f"{sign}{int_part},{rem:02d} $"
