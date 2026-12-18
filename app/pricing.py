"""Authoritative server-side quote pricing engine for DevisMTL."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any

from app.montreal import calculate_quebec_taxes, detect_montreal_zone, format_cad
from app.presets import DEFAULT_TIERS


def _to_decimal(val: Any, default: Decimal = Decimal("0")) -> Decimal:
    if val is None or val == "":
        return default
    try:
        return Decimal(str(val))
    except (InvalidOperation, ValueError, TypeError):
        return default


def _format_range(min_cents: int, max_cents: int, lang: str) -> str:
    if min_cents == max_cents:
        return format_cad(min_cents, lang)
    return f"{format_cad(min_cents, lang)} – {format_cad(max_cents, lang)}"


def _find_service(tenant_config: dict[str, Any], service_id: str) -> dict[str, Any]:
    for svc in tenant_config.get("services", []):
        if svc.get("id") == service_id:
            return svc
    raise ValueError(f"Unknown service_id: {service_id!r}")


def resolve_tenant_postal_zone(
    tenant_config: dict[str, Any], postal_info: dict[str, Any]
) -> tuple[bool, int]:
    """Resolve whether a normalized postal_info is serviced and its travel surcharge."""
    if not postal_info.get("valid"):
        return False, 0

    fsa = str(postal_info.get("fsa", "")).upper()
    fsa_overrides = tenant_config.get("fsa_overrides")
    if isinstance(fsa_overrides, dict) and fsa:
        rule = fsa_overrides.get(fsa)
        if isinstance(rule, dict):
            enabled = bool(rule.get("enabled", True))
            surcharge = int(rule.get("surcharge_cents", 0)) if enabled else 0
            return enabled, surcharge
        if isinstance(rule, (int, float)):
            return True, int(rule)

    zone_id = str(postal_info.get("zone_id", ""))
    for zone in tenant_config.get("zones", []):
        if zone.get("id") == zone_id:
            enabled = bool(zone.get("enabled", True))
            surcharge = int(zone.get("surcharge_cents", 0)) if enabled else 0
            return enabled, surcharge

    return False, 0


_resolve_zone = resolve_tenant_postal_zone


def _compute_tier_totals(
    base_subtotal_cents: int,
    spread_pct: Decimal,
    charge_taxes: bool,
    tier_multiplier: Decimal | float | int | str,
) -> tuple[int, int, dict[str, int], dict[str, int]]:
    mult = _to_decimal(tier_multiplier, Decimal("1"))
    if mult <= Decimal("0"):
        mult = Decimal("1")
    sub_min = max(
        0,
        int(
            (Decimal(base_subtotal_cents) * mult).quantize(
                Decimal("1"), rounding=ROUND_HALF_UP
            )
        ),
    )
    sub_max = max(
        sub_min,
        int(
            (Decimal(sub_min) * (Decimal("1") + spread_pct / Decimal("100"))).quantize(
                Decimal("1"), rounding=ROUND_HALF_UP
            )
        ),
    )
    tax_min_full = calculate_quebec_taxes(sub_min, charge_taxes=charge_taxes)
    tax_max_full = calculate_quebec_taxes(sub_max, charge_taxes=charge_taxes)
    tax_min = {
        "tps_cents": tax_min_full["tps_cents"],
        "tvq_cents": tax_min_full["tvq_cents"],
        "total_cents": tax_min_full["total_cents"],
    }
    tax_max = {
        "tps_cents": tax_max_full["tps_cents"],
        "tvq_cents": tax_max_full["tvq_cents"],
        "total_cents": tax_max_full["total_cents"],
    }
    return sub_min, sub_max, tax_min, tax_max


def calculate_quote(
    tenant_config: dict[str, Any],
    service_id: str,
    answers: dict[str, Any] | None,
    addons: list[str] | None,
    postal_code: str,
    lang: str = "fr",
    package_tier: str | None = None,
) -> dict[str, Any]:
    """Calculate an authoritative quote range with Quebec TPS/TVQ breakdown."""
    service = _find_service(tenant_config, service_id)
    answers_map = answers if isinstance(answers, dict) else {}
    selected_addons = {str(a) for a in (addons or [])}

    postal_info = detect_montreal_zone(postal_code)
    serviced, zone_surcharge_cents = _resolve_zone(tenant_config, postal_info)

    line_items: list[dict[str, Any]] = []
    base_cents = int(service.get("base_cents", 0))
    line_items.append(
        {
            "label_fr": f"Tarif de base — {service.get('name_fr', service_id)}",
            "label_en": f"Base rate — {service.get('name_en', service_id)}",
            "amount_cents": base_cents,
        }
    )

    additive_cents = base_cents
    multiplier = Decimal("1")

    for field in service.get("fields", []):
        field_id = field.get("id", "")
        field_type = field.get("type", "select")
        raw_val = answers_map.get(field_id, field.get("default"))

        if field_type == "select":
            options = field.get("options", [])
            chosen = None
            for opt in options:
                if str(opt.get("value")) == str(raw_val):
                    chosen = opt
                    break
            if chosen is None:
                default_val = field.get("default")
                for opt in options:
                    if str(opt.get("value")) == str(default_val):
                        chosen = opt
                        break
            if chosen is None and options:
                chosen = options[0]

            if chosen is not None:
                price_cents = int(chosen.get("price_cents") or 0)
                if price_cents != 0:
                    additive_cents += price_cents
                    line_items.append(
                        {
                            "label_fr": f"{field.get('label_fr', field_id)} : {chosen.get('label_fr', '')}",
                            "label_en": f"{field.get('label_en', field_id)}: {chosen.get('label_en', '')}",
                            "amount_cents": price_cents,
                        }
                    )
                if chosen.get("multiplier") is not None:
                    opt_mult = _to_decimal(chosen.get("multiplier"), Decimal("1"))
                    if opt_mult > Decimal("0") and opt_mult != Decimal("1"):
                        multiplier *= opt_mult

        elif field_type == "number":
            num_val = _to_decimal(raw_val, _to_decimal(field.get("default"), Decimal("0")))
            if field.get("min") is not None:
                num_val = max(_to_decimal(field["min"]), num_val)
            if field.get("max") is not None:
                num_val = min(_to_decimal(field["max"]), num_val)

            base_included = _to_decimal(field.get("base_included"), Decimal("0"))
            billable = max(Decimal("0"), num_val - base_included)
            unit_cents = _to_decimal(field.get("unit_cents"), Decimal("0"))
            amount_cents = int(
                (billable * unit_cents).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
            )
            if amount_cents != 0:
                additive_cents += amount_cents
                display_num = (
                    int(num_val)
                    if num_val == num_val.to_integral_value()
                    else float(num_val)
                )
                line_items.append(
                    {
                        "label_fr": f"{field.get('label_fr', field_id)} ({display_num})",
                        "label_en": f"{field.get('label_en', field_id)} ({display_num})",
                        "amount_cents": amount_cents,
                    }
                )

    for addon in service.get("addons", []):
        if str(addon.get("id")) in selected_addons:
            amt = int(addon.get("price_cents") or 0)
            additive_cents += amt
            line_items.append(
                {
                    "label_fr": addon.get("label_fr", addon.get("id", "")),
                    "label_en": addon.get("label_en", addon.get("id", "")),
                    "amount_cents": amt,
                }
            )

    multiplied_cents = int(
        (Decimal(additive_cents) * multiplier).quantize(
            Decimal("1"), rounding=ROUND_HALF_UP
        )
    )
    if multiplied_cents != additive_cents:
        diff_cents = multiplied_cents - additive_cents
        mult_str = f"{multiplier.normalize():f}"
        line_items.append(
            {
                "label_fr": f"Ajustement tarifaire (×{mult_str})",
                "label_en": f"Rate adjustment (×{mult_str})",
                "amount_cents": diff_cents,
            }
        )

    if serviced and zone_surcharge_cents != 0:
        line_items.append(
            {
                "label_fr": f"Déplacement — {postal_info.get('zone_name_fr', '')}",
                "label_en": f"Travel — {postal_info.get('zone_name_en', '')}",
                "amount_cents": zone_surcharge_cents,
            }
        )

    base_subtotal_cents = max(0, multiplied_cents + zone_surcharge_cents)
    spread_pct = max(Decimal("0"), _to_decimal(service.get("spread_pct"), Decimal("10")))
    charge_taxes = bool(tenant_config.get("tax", {}).get("charge_taxes", True))

    tiers = tenant_config.get("tiers") or DEFAULT_TIERS
    tier_quotes: dict[str, dict[str, Any]] = {}
    tier_map: dict[str, dict[str, Any]] = {}
    for tier in tiers:
        if not isinstance(tier, dict):
            continue
        tid = str(tier.get("id") or "").strip()
        if not tid:
            continue
        tier_map[tid] = tier
        t_mult = _to_decimal(tier.get("multiplier"), Decimal("1"))
        t_sub_min, t_sub_max, t_tax_min, t_tax_max = _compute_tier_totals(
            base_subtotal_cents, spread_pct, charge_taxes, t_mult
        )
        tier_quotes[tid] = {
            "subtotal_min_cents": t_sub_min,
            "subtotal_max_cents": t_sub_max,
            "total_min_cents": t_tax_min["total_cents"],
            "total_max_cents": t_tax_max["total_cents"],
            "range_before_tax_fr": _format_range(t_sub_min, t_sub_max, "fr"),
            "range_before_tax_en": _format_range(t_sub_min, t_sub_max, "en"),
            "range_total_fr": _format_range(
                t_tax_min["total_cents"], t_tax_max["total_cents"], "fr"
            ),
            "range_total_en": _format_range(
                t_tax_min["total_cents"], t_tax_max["total_cents"], "en"
            ),
        }

    requested_tier = str(package_tier).strip() if package_tier is not None else ""
    if requested_tier and requested_tier in tier_map:
        active_tier_id = requested_tier
        active_tier = tier_map[requested_tier]
    elif "essential" in tier_map:
        active_tier_id = "essential"
        active_tier = tier_map["essential"]
    else:
        active_tier_id = "essential"
        active_tier = {
            "id": "essential",
            "multiplier": 1.0,
            "name_fr": "Essentiel",
            "name_en": "Essential",
        }

    tier_mult = _to_decimal(active_tier.get("multiplier"), Decimal("1"))
    if tier_mult <= Decimal("0"):
        tier_mult = Decimal("1")

    subtotal_min_cents, subtotal_max_cents, tax_min, tax_max = _compute_tier_totals(
        base_subtotal_cents, spread_pct, charge_taxes, tier_mult
    )
    subtotal_cents = subtotal_min_cents

    if tier_mult != Decimal("1"):
        tier_diff_cents = subtotal_min_cents - base_subtotal_cents
        tier_mult_str = f"{tier_mult.normalize():f}"
        tier_name_fr = str(active_tier.get("name_fr") or active_tier_id)
        tier_name_en = str(active_tier.get("name_en") or active_tier_id)
        line_items.append(
            {
                "label_fr": f"Forfait {tier_name_fr} (×{tier_mult_str})",
                "label_en": f"Package {tier_name_en} (×{tier_mult_str})",
                "amount_cents": tier_diff_cents,
            }
        )

    formatted = {
        "range_before_tax_fr": _format_range(subtotal_min_cents, subtotal_max_cents, "fr"),
        "range_before_tax_en": _format_range(subtotal_min_cents, subtotal_max_cents, "en"),
        "range_total_fr": _format_range(
            tax_min["total_cents"], tax_max["total_cents"], "fr"
        ),
        "range_total_en": _format_range(
            tax_min["total_cents"], tax_max["total_cents"], "en"
        ),
        "tps_range_fr": _format_range(tax_min["tps_cents"], tax_max["tps_cents"], "fr"),
        "tps_range_en": _format_range(tax_min["tps_cents"], tax_max["tps_cents"], "en"),
        "tvq_range_fr": _format_range(tax_min["tvq_cents"], tax_max["tvq_cents"], "fr"),
        "tvq_range_en": _format_range(tax_min["tvq_cents"], tax_max["tvq_cents"], "en"),
    }

    return {
        "service_id": service_id,
        "service_name_fr": service.get("name_fr", service_id),
        "service_name_en": service.get("name_en", service_id),
        "lang": lang,
        "postal_info": postal_info,
        "serviced": serviced,
        "package_tier": active_tier_id,
        "tier_multiplier": float(tier_mult),
        "tier_quotes": tier_quotes,
        "line_items": line_items,
        "subtotal_cents": subtotal_cents,
        "subtotal_min_cents": subtotal_min_cents,
        "subtotal_max_cents": subtotal_max_cents,
        "zone_surcharge_cents": zone_surcharge_cents,
        "charge_taxes": charge_taxes,
        "tax_min": tax_min,
        "tax_max": tax_max,
        "formatted": formatted,
    }
