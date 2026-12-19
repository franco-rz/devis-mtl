"""Commercial SaaS plans, Quebec tax checkout math, licensing, and Stripe integration."""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
import hashlib
import hmac
import json
import os
import secrets
import time
from typing import Any
import urllib.parse
import urllib.request

from app import config
from app.montreal import calculate_quebec_taxes, detect_montreal_zone, format_cad

SETUP_ADDON_CENTS = 19900  # $199 CAD one-time turnkey installation

SAAS_PLANS: dict[str, dict[str, Any]] = {
    "essential": {
        "id": "essential",
        "name_fr": "Essentiel",
        "name_en": "Essential",
        "desc_fr": "Moins cher que ConvertCalculator & Jobber — idéal pour travailleur autonome ou petite équipe au Québec.",
        "desc_en": "Cheaper than ConvertCalculator & Jobber — ideal for solo operators or small Quebec crews.",
        "monthly_cents": 2900,
        "annual_cents": 27840,  # 20% off (23.20/mo)
        "quota_label_fr": "Jusqu'à 100 soumissions / mois",
        "quota_label_en": "Up to 100 quotes / month",
        "features_fr": [
            "1 widget Shadow DOM bilingue FR/EN",
            "Tous les codes postaux du Québec (G, H, J)",
            "Calcul automatique TPS (5 %) & TVQ (9,975 %)",
            "Export CSV & journal de consentement Loi 25",
        ],
        "features_en": [
            "1 bilingual FR/EN Shadow DOM widget",
            "All Quebec postal codes (G, H, J)",
            "Automatic GST (5%) & QST (9.975%) math",
            "CSV export & Law 25 consent audit log",
        ],
    },
    "pro": {
        "id": "pro",
        "name_fr": "Pro",
        "name_en": "Pro",
        "desc_fr": "~70 % moins cher que ResponsiBid (~250–320 $ CAD/m) — soumissions illimitées & suivis automatisés.",
        "desc_en": "~70% cheaper than ResponsiBid (~$250–$320 CAD/mo) — unlimited quotes & automated follow-ups.",
        "monthly_cents": 7900,
        "annual_cents": 75840,  # 20% off (63.20/mo)
        "popular": True,
        "quota_label_fr": "Soumissions illimitées",
        "quota_label_en": "Unlimited quotes",
        "features_fr": [
            "Soumissions illimitées, CRM & photos chantier",
            "Séquences de suivis automatisés (Email + SMS)",
            "Soumissions PDF avec licence RBQ & marque blanche",
            "Webhooks HMAC, code QR camion & lien direct /q/...",
        ],
        "features_en": [
            "Unlimited quotes, CRM & job photo uploads",
            "Automated multi-step follow-ups (Email + SMS)",
            "Printable PDF quotes with RBQ license & white-label",
            "HMAC webhooks, truck QR code & direct /q/... link",
        ],
    },
    "multi": {
        "id": "multi",
        "name_fr": "Multi-Équipes",
        "name_en": "Multi-Crew",
        "desc_fr": "Pour franchises, multi-divisions ou agences web gérant plusieurs secteurs du Québec.",
        "desc_en": "For franchises, multi-division crews, or agencies managing multiple Quebec regions.",
        "monthly_cents": 14900,
        "annual_cents": 143040,  # 20% off (119.20/mo)
        "quota_label_fr": "Jusqu'à 5 marques / divisions",
        "quota_label_en": "Up to 5 brands / divisions",
        "features_fr": [
            "Jusqu'à 5 widgets / divisions indépendantes",
            "Routage avancé par code postal (FSA) & régions",
            "SMTP / Resend / Twilio dédiés + webhooks CRM",
            "Support prioritaire d'implantation au Québec",
        ],
        "features_en": [
            "Up to 5 independent brands / divisions",
            "Advanced FSA postal code & Quebec regional routing",
            "Dedicated SMTP / Resend / Twilio + CRM webhooks",
            "Priority Quebec onboarding & support",
        ],
    },
}

PROMO_CODES: dict[str, dict[str, Any]] = {
    "QUEBEC20": {"percent": 20, "label_fr": "Rabais lancement Québec (-20 %)", "label_en": "Quebec launch discount (-20%)"},
    "MONTREAL20": {"percent": 20, "label_fr": "Rabais Grand Montréal (-20 %)", "label_en": "Greater Montreal discount (-20%)"},
    "LAVAL20": {"percent": 20, "label_fr": "Rabais entrepreneurs Laval (-20 %)", "label_en": "Laval contractor discount (-20%)"},
    "RIVESUD20": {"percent": 20, "label_fr": "Rabais Rive-Sud (-20 %)", "label_en": "South Shore discount (-20%)"},
    "LAUNCH25": {"percent": 25, "label_fr": "Offre partenaire (-25 %)", "label_en": "Partner offer (-25%)"},
}


def generate_license_key() -> str:
    """Generate a formatted DevisMTL commercial license key."""
    parts = [secrets.token_hex(2).upper() for _ in range(3)]
    return f"DMTL-{'-'.join(parts)}"


def list_saas_plans() -> list[dict[str, Any]]:
    """Return ordered SaaS plans with formatted CAD pricing."""
    ordered = ("essential", "pro", "multi")
    out = []
    for pid in ordered:
        p = dict(SAAS_PLANS[pid])
        p["monthly_fr"] = format_cad(p["monthly_cents"], "fr")
        p["monthly_en"] = format_cad(p["monthly_cents"], "en")
        p["annual_fr"] = format_cad(p["annual_cents"], "fr")
        p["annual_en"] = format_cad(p["annual_cents"], "en")
        p["annual_monthly_equiv_cents"] = p["annual_cents"] // 12
        out.append(p)
    return out


def calculate_checkout_totals(
    plan_id: str,
    billing_cycle: str = "monthly",
    setup_addon: bool = False,
    promo_code: str = "",
    lang: str = "fr",
) -> dict[str, Any]:
    """Compute authoritative CAD subscription + setup + promo + TPS/TVQ breakdown."""
    clean_plan = (plan_id or "pro").strip().lower()
    if clean_plan not in SAAS_PLANS:
        raise ValueError(f"Unknown plan_id: {plan_id!r}")
    plan = SAAS_PLANS[clean_plan]

    cycle = "annual" if str(billing_cycle).strip().lower() == "annual" else "monthly"
    plan_cents = int(plan["annual_cents"] if cycle == "annual" else plan["monthly_cents"])
    setup_cents = SETUP_ADDON_CENTS if setup_addon else 0
    gross_cents = plan_cents + setup_cents

    clean_promo = (promo_code or "").strip().upper()
    promo_info = PROMO_CODES.get(clean_promo)
    discount_pct = int(promo_info["percent"]) if promo_info else 0
    discount_cents = (
        int(
            (Decimal(gross_cents) * Decimal(discount_pct) / Decimal(100)).quantize(
                Decimal("1"), rounding=ROUND_HALF_UP
            )
        )
        if discount_pct > 0
        else 0
    )
    subtotal_cents = max(0, gross_cents - discount_cents)
    taxes = calculate_quebec_taxes(subtotal_cents, charge_taxes=True)

    return {
        "plan_id": clean_plan,
        "plan_name_fr": plan["name_fr"],
        "plan_name_en": plan["name_en"],
        "billing_cycle": cycle,
        "setup_addon": bool(setup_addon),
        "promo_code": clean_promo if promo_info else "",
        "promo_valid": bool(promo_info) if clean_promo else True,
        "promo_discount_pct": discount_pct,
        "promo_label_fr": promo_info["label_fr"] if promo_info else "",
        "promo_label_en": promo_info["label_en"] if promo_info else "",
        "plan_cents": plan_cents,
        "setup_cents": setup_cents,
        "discount_cents": discount_cents,
        "subtotal_cents": taxes["subtotal_cents"],
        "tps_cents": taxes["tps_cents"],
        "tvq_cents": taxes["tvq_cents"],
        "total_cents": taxes["total_cents"],
        "formatted": {
            "plan": format_cad(plan_cents, lang),
            "setup": format_cad(setup_cents, lang),
            "discount": format_cad(discount_cents, lang),
            "subtotal": format_cad(taxes["subtotal_cents"], lang),
            "tps": format_cad(taxes["tps_cents"], lang),
            "tvq": format_cad(taxes["tvq_cents"], lang),
            "total": format_cad(taxes["total_cents"], lang),
        },
    }


def is_stripe_configured() -> bool:
    """Return True if Stripe secret key is set in environment."""
    if config.is_public_demo():
        return False
    return bool(os.environ.get("STRIPE_SECRET_KEY", config.STRIPE_SECRET_KEY).strip())


def create_stripe_checkout_session(
    order: dict[str, Any],
    pricing: dict[str, Any],
    success_url: str,
    cancel_url: str,
) -> dict[str, Any]:
    """Create a real Stripe Checkout Session via HTTPS API using pure stdlib."""
    secret_key = os.environ.get("STRIPE_SECRET_KEY", config.STRIPE_SECRET_KEY).strip()
    if not secret_key:
        raise RuntimeError("STRIPE_SECRET_KEY is not configured.")

    lang = "fr" if order.get("lang") != "en" else "en"
    plan_label = (
        f"DevisMTL {pricing['plan_name_fr']} ({pricing['billing_cycle']})"
        if lang == "fr"
        else f"DevisMTL {pricing['plan_name_en']} ({pricing['billing_cycle']})"
    )
    if pricing.get("setup_addon"):
        plan_label += " + Implantation clé en main" if lang == "fr" else " + Turnkey setup"
    if pricing.get("promo_code"):
        plan_label += f" · Promo {pricing['promo_code']}"
    tax_label = "TPS (5 %) + TVQ (9,975 %)" if lang == "fr" else "GST (5%) + QST (9.975%)"

    form_pairs: list[tuple[str, str]] = [
        ("mode", "payment"),
        ("success_url", success_url),
        ("cancel_url", cancel_url),
        ("customer_email", str(order["customer_email"])),
        ("client_reference_id", str(order["order_number"])),
        ("locale", lang),
        ("metadata[order_number]", str(order["order_number"])),
        ("metadata[tenant_slug]", str(order.get("tenant_slug", ""))),
        ("line_items[0][price_data][currency]", "cad"),
        ("line_items[0][price_data][product_data][name]", plan_label),
        ("line_items[0][price_data][unit_amount]", str(pricing["subtotal_cents"])),
        ("line_items[0][quantity]", "1"),
        ("line_items[1][price_data][currency]", "cad"),
        ("line_items[1][price_data][product_data][name]", tax_label),
        (
            "line_items[1][price_data][unit_amount]",
            str(pricing["tps_cents"] + pricing["tvq_cents"]),
        ),
        ("line_items[1][quantity]", "1"),
    ]

    encoded = urllib.parse.urlencode(form_pairs).encode("utf-8")
    req = urllib.request.Request(
        "https://api.stripe.com/v1/checkout/sessions",
        data=encoded,
        headers={
            "Authorization": f"Bearer {secret_key}",
            "Content-Type": "application/x-www-form-urlencoded",
            # One Checkout Session per order even if this call is retried.
            "Idempotency-Key": f"devismtl-checkout-{order['order_number']}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return {
        "session_id": str(data.get("id", "")),
        "checkout_url": str(data.get("url", "")),
    }


def verify_stripe_signature(
    payload_bytes: bytes,
    sig_header: str,
    webhook_secret: str,
    tolerance_seconds: int | None = 300,
) -> bool:
    """Verify Stripe-Signature header using pure stdlib HMAC-SHA256 and replay window."""
    if not sig_header or not webhook_secret:
        return False
    timestamp = ""
    signatures: list[str] = []
    for part in sig_header.split(","):
        if "=" not in part:
            continue
        k, v = part.strip().split("=", 1)
        if k == "t":
            timestamp = v
        elif k == "v1":
            signatures.append(v)
    if not timestamp or not signatures:
        return False

    try:
        ts_val = int(timestamp)
    except ValueError:
        return False

    if tolerance_seconds is not None and abs(time.time() - ts_val) > tolerance_seconds:
        return False

    signed_payload = f"{timestamp}.".encode("utf-8") + payload_bytes
    expected = hmac.new(
        webhook_secret.encode("utf-8"), signed_payload, hashlib.sha256
    ).hexdigest()
    return any(hmac.compare_digest(expected, sig) for sig in signatures)


def resolve_billing_region(postal_code: str, lang: str = "fr") -> tuple[str, str]:
    """Normalize billing postal code and return Quebec city/region label."""
    info = detect_montreal_zone(postal_code)
    if not info.get("valid"):
        return "", ""
    norm = str(info.get("postal_code", ""))
    if lang == "en":
        parts = [info.get("borough_en"), info.get("region_en")]
    else:
        parts = [info.get("borough_fr"), info.get("region_fr")]
    label = " · ".join(str(p) for p in parts if p)
    return norm, label
