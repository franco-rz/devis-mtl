"""SQLite database schema, connection management, seeding, and CRUD operations."""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import sqlite3
from typing import Any

from app import config

from app.presets import (
    DEFAULT_FOLLOWUP_TEMPLATES,
    DEFAULT_TIERS,
    DEFAULT_ZONES,
    build_default_tenant_config,
)
from app.pricing import calculate_quote
from app.security import generate_token, hash_ip, hash_password

VALID_LEAD_STATUSES = ("new", "contacted", "quoted", "booked", "lost")
VALID_ORDER_STATUSES = ("paid", "pending", "cancelled")


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).isoformat()


def get_connection(db_path: str | Path) -> sqlite3.Connection:
    """Open a SQLite connection with WAL, foreign keys, busy timeout, and Row factory."""
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), timeout=10.0, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    conn.execute("PRAGMA busy_timeout=5000;")
    return conn


_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'admin',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sessions (
    token TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TEXT NOT NULL,
    expires_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS tenants (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT UNIQUE NOT NULL,
    name_fr TEXT NOT NULL,
    name_en TEXT NOT NULL,
    industry TEXT NOT NULL,
    phone TEXT NOT NULL DEFAULT '',
    email TEXT NOT NULL DEFAULT '',
    booking_url TEXT NOT NULL DEFAULT '',
    webhook_url TEXT NOT NULL DEFAULT '',
    webhook_secret TEXT NOT NULL DEFAULT '',
    brand_color TEXT NOT NULL DEFAULT '#0F766E',
    default_lang TEXT NOT NULL DEFAULT 'fr',
    config_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS leads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reference TEXT UNIQUE NOT NULL,
    tenant_id INTEGER NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    service_id TEXT NOT NULL,
    service_name_fr TEXT NOT NULL,
    service_name_en TEXT NOT NULL,
    lang TEXT NOT NULL DEFAULT 'fr',
    customer_name TEXT NOT NULL,
    customer_email TEXT NOT NULL,
    customer_phone TEXT NOT NULL DEFAULT '',
    postal_code TEXT NOT NULL,
    zone_id TEXT NOT NULL,
    borough TEXT NOT NULL DEFAULT '',
    answers_json TEXT NOT NULL,
    addons_json TEXT NOT NULL,
    quote_json TEXT NOT NULL,
    subtotal_min_cents INTEGER NOT NULL,
    subtotal_max_cents INTEGER NOT NULL,
    total_min_cents INTEGER NOT NULL,
    total_max_cents INTEGER NOT NULL,
    package_tier TEXT NOT NULL DEFAULT 'essential',
    photos_json TEXT NOT NULL DEFAULT '[]',
    source_channel TEXT NOT NULL DEFAULT 'inline',
    notes TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'new',
    consent_granted INTEGER NOT NULL DEFAULT 1,
    consent_text TEXT NOT NULL DEFAULT '',
    consent_ip_hash TEXT NOT NULL DEFAULT '',
    consent_timestamp TEXT NOT NULL,
    optout_token TEXT UNIQUE NOT NULL,
    opted_out INTEGER NOT NULL DEFAULT 0,
    opted_out_at TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS followups (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tenant_id INTEGER NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    lead_id INTEGER NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
    step_index INTEGER NOT NULL,
    audience TEXT NOT NULL DEFAULT 'customer',
    channel TEXT NOT NULL DEFAULT 'email',
    recipient TEXT NOT NULL,
    subject TEXT NOT NULL DEFAULT '',
    body TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    provider TEXT NOT NULL DEFAULT 'outbox',
    error TEXT NOT NULL DEFAULT '',
    scheduled_for TEXT NOT NULL,
    sent_at TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS widget_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tenant_id INTEGER NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    event_type TEXT NOT NULL,
    channel TEXT NOT NULL DEFAULT 'inline',
    session_id TEXT NOT NULL DEFAULT '',
    source_url TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_number TEXT UNIQUE NOT NULL,
    tenant_id INTEGER REFERENCES tenants(id) ON DELETE SET NULL,
    tenant_slug TEXT NOT NULL DEFAULT '',
    plan_id TEXT NOT NULL,
    billing_cycle TEXT NOT NULL DEFAULT 'monthly',
    setup_addon INTEGER NOT NULL DEFAULT 0,
    promo_code TEXT NOT NULL DEFAULT '',
    subtotal_cents INTEGER NOT NULL,
    tps_cents INTEGER NOT NULL,
    tvq_cents INTEGER NOT NULL,
    total_cents INTEGER NOT NULL,
    currency TEXT NOT NULL DEFAULT 'CAD',
    customer_name TEXT NOT NULL,
    customer_email TEXT NOT NULL,
    customer_phone TEXT NOT NULL DEFAULT '',
    business_name TEXT NOT NULL,
    billing_postal_code TEXT NOT NULL DEFAULT '',
    billing_region TEXT NOT NULL DEFAULT '',
    coverage_scope TEXT NOT NULL DEFAULT 'all_quebec',
    lang TEXT NOT NULL DEFAULT 'fr',
    payment_provider TEXT NOT NULL DEFAULT 'instant',
    payment_status TEXT NOT NULL DEFAULT 'paid',
    stripe_session_id TEXT NOT NULL DEFAULT '',
    stripe_customer_id TEXT NOT NULL DEFAULT '',
    license_key TEXT NOT NULL,
    access_token TEXT UNIQUE NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

-- Indexes match the hot query shapes: per-tenant lead lists (status filter /
-- newest-first), follow-up worker scans, and session lookup/expiry cleanup.
-- optout_token and access_token are UNIQUE columns, so they already have an
-- implicit index; the old explicit duplicates are dropped below.
CREATE INDEX IF NOT EXISTS idx_leads_tenant_status ON leads(tenant_id, status);
CREATE INDEX IF NOT EXISTS idx_leads_tenant_id_desc ON leads(tenant_id, id DESC);
CREATE INDEX IF NOT EXISTS idx_followups_status_sched ON followups(status, scheduled_for);
CREATE INDEX IF NOT EXISTS idx_followups_tenant_lead ON followups(tenant_id, lead_id);
CREATE INDEX IF NOT EXISTS idx_followups_lead_status ON followups(lead_id, status);
CREATE INDEX IF NOT EXISTS idx_widget_events_tenant_type ON widget_events(tenant_id, event_type);
CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(payment_status);
CREATE INDEX IF NOT EXISTS idx_orders_tenant_id ON orders(tenant_id);
CREATE INDEX IF NOT EXISTS idx_users_lower_email ON users(LOWER(email));
CREATE INDEX IF NOT EXISTS idx_sessions_user_id ON sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_sessions_expires_at ON sessions(expires_at);
DROP INDEX IF EXISTS idx_leads_optout_token;
DROP INDEX IF EXISTS idx_orders_token;
"""


def init_db(db_path: str | Path) -> None:
    """Create database tables and indexes if they do not exist, and migrate columns."""
    conn = get_connection(db_path)
    try:
        conn.executescript(_SCHEMA_SQL)
        existing_cols = {
            r["name"] for r in conn.execute("PRAGMA table_info(leads)").fetchall()
        }
        migrations = (
            ("package_tier", "TEXT NOT NULL DEFAULT 'essential'"),
            ("photos_json", "TEXT NOT NULL DEFAULT '[]'"),
            ("source_channel", "TEXT NOT NULL DEFAULT 'inline'"),
        )
        for col_name, col_def in migrations:
            if col_name not in existing_cols:
                conn.execute(f"ALTER TABLE leads ADD COLUMN {col_name} {col_def}")

        # Ensure existing tenants get the province-wide Quebec zone entry if missing
        quebec_zone = next(
            (deepcopy(z) for z in DEFAULT_ZONES if z.get("id") == "quebec_regions"),
            None,
        )
        if quebec_zone is not None:
            tenant_rows = conn.execute("SELECT id, config_json FROM tenants").fetchall()
            for row in tenant_rows:
                try:
                    cfg = json.loads(row["config_json"])
                except (TypeError, ValueError):
                    continue
                zones = cfg.get("zones")
                if isinstance(zones, list) and not any(
                    isinstance(z, dict) and z.get("id") == "quebec_regions" for z in zones
                ):
                    zones.append(deepcopy(quebec_zone))
                    cfg["zones"] = zones
                    conn.execute(
                        "UPDATE tenants SET config_json = ? WHERE id = ?",
                        (json.dumps(cfg, ensure_ascii=False), row["id"]),
                    )

        conn.commit()
    finally:
        conn.close()


_DEFAULT_CONSENT: dict[str, str] = {
    "fr": "J'accepte de recevoir mon estimation et des suivis connexes conformément à la Loi 25 et à la LCAP. Désabonnement possible en tout temps.",
    "en": "I agree to receive my estimate and related follow-ups in compliance with Law 25 and CASL. You can unsubscribe at any time.",
}


def _slugify(value: str) -> str:
    import re
    import unicodedata

    normalized = unicodedata.normalize("NFD", value or "")
    ascii_text = "".join(ch for ch in normalized if unicodedata.category(ch) != "Mn")
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-")
    return slug


def _build_branding(row: sqlite3.Row, config: dict[str, Any]) -> dict[str, Any]:
    raw_name = str(row["name_fr"] or row["slug"] or "DM").strip()
    words = [w for w in raw_name.split() if w]
    default_initials = (
        (words[0][0] + words[1][0]).upper()
        if len(words) >= 2
        else raw_name[:2].upper()
    ) or "DM"
    base_branding: dict[str, Any] = {
        "primary_color": row["brand_color"] or "#0F766E",
        "accent_color": "#14B8A6",
        "logo_text": default_initials,
        "position": "bottom-right",
        "launcher_label_fr": "Soumission gratuite",
        "launcher_label_en": "Free Quote",
        "headline_fr": "Estimation instantanée en ligne",
        "headline_en": "Instant online estimate",
        "reveal_mode": "instant",
        "theme": "light",
        "radius": "rounded",
        "rbq_number": "",
        "insured_badge": True,
        "response_sla_fr": "Réponse < 15 min",
        "response_sla_en": "Reply < 15 min",
        "hide_branding": False,
    }
    stored = config.get("branding")
    if isinstance(stored, dict):
        for k, v in stored.items():
            if v is not None and v != "":
                base_branding[k] = v
    return base_branding


def serialize_tenant(row: sqlite3.Row) -> dict[str, Any]:
    """Convert a tenant SQLite row into a structured dictionary."""
    config = json.loads(row["config_json"])
    raw_tax = config.get("tax") if isinstance(config.get("tax"), dict) else {}
    tax = {
        "charge_taxes": bool(raw_tax.get("charge_taxes", True)),
        "tps_rate": 0.05,
        "tvq_rate": 0.09975,
        "tps_number": str(raw_tax.get("tps_number") or ""),
        "tvq_number": str(raw_tax.get("tvq_number") or ""),
    }
    raw_consent = config.get("consent") if isinstance(config.get("consent"), dict) else {}
    consent = {
        "fr": str(raw_consent.get("fr") or _DEFAULT_CONSENT["fr"]),
        "en": str(raw_consent.get("en") or _DEFAULT_CONSENT["en"]),
    }
    branding = _build_branding(row, config)

    return {
        "id": row["id"],
        "slug": row["slug"],
        "business_name": row["name_fr"],
        "name_fr": row["name_fr"],
        "name_en": row["name_en"],
        "industry": row["industry"],
        "phone": row["phone"],
        "email": row["email"],
        "website": str(config.get("website") or ""),
        "booking_url": row["booking_url"],
        "webhook_url": row["webhook_url"],
        "webhook_secret": row["webhook_secret"],
        "brand_color": branding["primary_color"],
        "default_lang": row["default_lang"],
        "branding": branding,
        "consent": consent,
        "config": config,
        "services": config.get("services", []),
        "zones": config.get("zones", DEFAULT_ZONES),
        "tiers": config.get("tiers", deepcopy(DEFAULT_TIERS)),
        "tax": tax,
        "followup_templates": config.get("followup_templates", DEFAULT_FOLLOWUP_TEMPLATES),
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def serialize_lead(row: sqlite3.Row) -> dict[str, Any]:
    """Convert a lead SQLite row into a structured dictionary."""
    return {
        "id": row["id"],
        "reference": row["reference"],
        "tenant_id": row["tenant_id"],
        "service_id": row["service_id"],
        "service_name_fr": row["service_name_fr"],
        "service_name_en": row["service_name_en"],
        "lang": row["lang"],
        "customer_name": row["customer_name"],
        "customer_email": row["customer_email"],
        "customer_phone": row["customer_phone"],
        "postal_code": row["postal_code"],
        "zone_id": row["zone_id"],
        "borough": row["borough"],
        "answers": json.loads(row["answers_json"]),
        "addons": json.loads(row["addons_json"]),
        "quote": json.loads(row["quote_json"]),
        "subtotal_min_cents": row["subtotal_min_cents"],
        "subtotal_max_cents": row["subtotal_max_cents"],
        "total_min_cents": row["total_min_cents"],
        "total_max_cents": row["total_max_cents"],
        "package_tier": row["package_tier"] or "essential",
        "photos": json.loads(row["photos_json"] or "[]"),
        "source_channel": row["source_channel"] or "inline",
        "notes": row["notes"],
        "status": row["status"],
        "consent_granted": bool(row["consent_granted"]),
        "consent_text": row["consent_text"],
        "consent_ip_hash": row["consent_ip_hash"],
        "consent_timestamp": row["consent_timestamp"],
        "optout_token": row["optout_token"],
        "opted_out": bool(row["opted_out"]),
        "opted_out_at": row["opted_out_at"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def serialize_followup(row: sqlite3.Row) -> dict[str, Any]:
    """Convert a followup SQLite row into a structured dictionary."""
    data = {
        "id": row["id"],
        "tenant_id": row["tenant_id"],
        "lead_id": row["lead_id"],
        "step_index": row["step_index"],
        "audience": row["audience"],
        "channel": row["channel"],
        "recipient": row["recipient"],
        "subject": row["subject"],
        "body": row["body"],
        "status": row["status"],
        "provider": row["provider"],
        "error": row["error"],
        "scheduled_for": row["scheduled_for"],
        "sent_at": row["sent_at"],
        "created_at": row["created_at"],
    }
    keys = row.keys()
    if "lead_reference" in keys:
        data["lead_reference"] = row["lead_reference"]
    if "customer_name" in keys:
        data["customer_name"] = row["customer_name"]
    return data


# --- Users & Sessions ---


def get_user_by_email(conn: sqlite3.Connection, email: str) -> sqlite3.Row | None:
    return conn.execute(
        "SELECT * FROM users WHERE LOWER(email) = LOWER(?)", (email.strip(),)
    ).fetchone()


def create_session(
    conn: sqlite3.Connection, user_id: int, ttl_days: int = 7
) -> dict[str, Any]:
    now = datetime.now(timezone.utc)
    expires = now + timedelta(days=ttl_days)
    token = generate_token(32)
    conn.execute(
        "INSERT INTO sessions (token, user_id, created_at, expires_at) VALUES (?, ?, ?, ?)",
        (token, user_id, now.isoformat(), expires.isoformat()),
    )
    conn.commit()
    return {
        "token": token,
        "user_id": user_id,
        "created_at": now.isoformat(),
        "expires_at": expires.isoformat(),
    }


def get_session_user(conn: sqlite3.Connection, token: str) -> dict[str, Any] | None:
    if not token:
        return None
    row = conn.execute(
        """
        SELECT u.id, u.email, u.name, u.role, s.expires_at
        FROM sessions s
        JOIN users u ON u.id = s.user_id
        WHERE s.token = ?
        """,
        (token,),
    ).fetchone()
    if row is None:
        return None
    if row["expires_at"] <= utc_now_iso():
        conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
        conn.commit()
        return None
    return {
        "id": row["id"],
        "email": row["email"],
        "name": row["name"],
        "role": row["role"],
    }


def delete_session(conn: sqlite3.Connection, token: str) -> None:
    conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
    conn.commit()


# --- Tenants ---


def list_tenants(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    rows = conn.execute("SELECT * FROM tenants ORDER BY id ASC").fetchall()
    counts = {
        r["tenant_id"]: r["cnt"]
        for r in conn.execute(
            "SELECT tenant_id, COUNT(*) AS cnt FROM leads GROUP BY tenant_id"
        ).fetchall()
    }
    result = []
    for row in rows:
        item = serialize_tenant(row)
        item["lead_count"] = counts.get(row["id"], 0)
        result.append(item)
    return result


def get_tenant_by_slug(conn: sqlite3.Connection, slug: str) -> dict[str, Any] | None:
    row = conn.execute("SELECT * FROM tenants WHERE slug = ?", (slug,)).fetchone()
    return serialize_tenant(row) if row is not None else None


def get_tenant_by_id(conn: sqlite3.Connection, tenant_id: int) -> dict[str, Any] | None:
    row = conn.execute("SELECT * FROM tenants WHERE id = ?", (tenant_id,)).fetchone()
    return serialize_tenant(row) if row is not None else None


def create_tenant(
    conn: sqlite3.Connection, payload: dict[str, Any], commit: bool = True
) -> dict[str, Any]:
    business_name = str(payload.get("business_name") or "").strip()
    raw_slug = str(payload.get("slug", "")).strip().lower()
    slug = _slugify(raw_slug or business_name or str(payload.get("name_fr") or ""))
    if not slug:
        raise ValueError("Tenant slug is required.")
    if get_tenant_by_slug(conn, slug) is not None:
        raise ValueError(f"Tenant slug already exists: {slug!r}")

    industry = str(payload.get("industry") or payload.get("preset_id") or "cleaning").strip()
    config = payload.get("config")
    if not isinstance(config, dict):
        config = build_default_tenant_config(industry)
    for cfg_key in (
        "services",
        "zones",
        "fsa_overrides",
        "tiers",
        "tax",
        "followup_templates",
        "branding",
        "consent",
        "website",
    ):
        if cfg_key in payload and payload[cfg_key] is not None:
            config[cfg_key] = payload[cfg_key]

    name_fr = str(payload.get("name_fr") or business_name or slug)
    name_en = str(payload.get("name_en") or business_name or payload.get("name_fr") or slug)
    brand_color = str(
        payload.get("brand_color")
        or (payload.get("branding") or {}).get("primary_color")
        or "#0F766E"
    )

    now = utc_now_iso()
    conn.execute(
        """
        INSERT INTO tenants (
            slug, name_fr, name_en, industry, phone, email, booking_url,
            webhook_url, webhook_secret, brand_color, default_lang,
            config_json, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            slug,
            name_fr,
            name_en,
            industry,
            str(payload.get("phone") or ""),
            str(payload.get("email") or ""),
            str(payload.get("booking_url") or ""),
            str(payload.get("webhook_url") or ""),
            str(payload.get("webhook_secret") or generate_token(16)),
            brand_color,
            str(payload.get("default_lang") or "fr"),
            json.dumps(config, ensure_ascii=False),
            now,
            now,
        ),
    )
    if commit:
        conn.commit()
    created = get_tenant_by_slug(conn, slug)
    assert created is not None
    return created


def update_tenant(
    conn: sqlite3.Connection, slug: str, payload: dict[str, Any]
) -> dict[str, Any] | None:
    existing = get_tenant_by_slug(conn, slug)
    if existing is None:
        return None

    config = dict(existing["config"])
    if isinstance(payload.get("config"), dict):
        config.update(payload["config"])
    for cfg_key in (
        "services",
        "zones",
        "fsa_overrides",
        "tiers",
        "tax",
        "followup_templates",
        "sms_enabled",
        "owner_notifications",
        "branding",
        "consent",
        "website",
        "notify_email",
    ):
        if cfg_key in payload and payload[cfg_key] is not None:
            config[cfg_key] = payload[cfg_key]

    new_name_fr = str(
        payload.get("name_fr", payload.get("business_name", existing["name_fr"]))
    )
    new_name_en = str(payload.get("name_en", existing["name_en"]))
    new_brand_color = str(
        payload.get("brand_color")
        or (config.get("branding") or {}).get("primary_color")
        or existing["brand_color"]
    )

    now = utc_now_iso()
    conn.execute(
        """
        UPDATE tenants
        SET name_fr = ?, name_en = ?, industry = ?, phone = ?, email = ?,
            booking_url = ?, webhook_url = ?, webhook_secret = ?,
            brand_color = ?, default_lang = ?, config_json = ?, updated_at = ?
        WHERE slug = ?
        """,
        (
            new_name_fr,
            new_name_en,
            str(payload.get("industry", existing["industry"])),
            str(payload.get("phone", existing["phone"])),
            str(payload.get("email", existing["email"])),
            str(payload.get("booking_url", existing["booking_url"])),
            str(payload.get("webhook_url", existing["webhook_url"])),
            str(payload.get("webhook_secret", existing["webhook_secret"])),
            new_brand_color,
            str(payload.get("default_lang", existing["default_lang"])),
            json.dumps(config, ensure_ascii=False),
            now,
            slug,
        ),
    )
    conn.commit()
    return get_tenant_by_slug(conn, slug)


# --- Leads ---


def generate_lead_reference(conn: sqlite3.Connection) -> str:
    year = datetime.now(timezone.utc).year
    for _ in range(10):
        suffix = generate_token(4).upper().replace("-", "").replace("_", "")[:5]
        ref = f"MTL-{year}-{suffix}"
        exists = conn.execute(
            "SELECT 1 FROM leads WHERE reference = ?", (ref,)
        ).fetchone()
        if exists is None:
            return ref
    return f"MTL-{year}-{int(datetime.now(timezone.utc).timestamp())}"


def insert_lead(conn: sqlite3.Connection, data: dict[str, Any]) -> dict[str, Any]:
    now = utc_now_iso()
    reference = data.get("reference") or generate_lead_reference(conn)
    optout_token = data.get("optout_token") or generate_token(24)
    quote = data["quote"]
    postal_info = quote.get("postal_info", {})
    lang = data.get("lang", "fr")
    borough = (
        postal_info.get("borough_fr")
        if lang == "fr"
        else postal_info.get("borough_en")
    ) or postal_info.get("zone_name_fr", "")

    package_tier = str(data.get("package_tier") or quote.get("package_tier") or "essential")
    photos_json = (
        data["photos_json"]
        if isinstance(data.get("photos_json"), str)
        else json.dumps(data.get("photos") or [], ensure_ascii=False)
    )
    source_channel = str(data.get("source_channel") or "inline")

    cursor = conn.execute(
        """
        INSERT INTO leads (
            reference, tenant_id, service_id, service_name_fr, service_name_en,
            lang, customer_name, customer_email, customer_phone,
            postal_code, zone_id, borough, answers_json, addons_json, quote_json,
            subtotal_min_cents, subtotal_max_cents, total_min_cents, total_max_cents,
            package_tier, photos_json, source_channel,
            notes, status, consent_granted, consent_text, consent_ip_hash,
            consent_timestamp, optout_token, opted_out, opted_out_at,
            created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            reference,
            data["tenant_id"],
            data["service_id"],
            quote["service_name_fr"],
            quote["service_name_en"],
            lang,
            data["customer_name"],
            data["customer_email"],
            data.get("customer_phone", ""),
            postal_info.get("postal_code") or data["postal_code"],
            postal_info.get("zone_id", "outside_area"),
            borough,
            json.dumps(data.get("answers", {}), ensure_ascii=False),
            json.dumps(data.get("addons", []), ensure_ascii=False),
            json.dumps(quote, ensure_ascii=False),
            int(quote["subtotal_min_cents"]),
            int(quote["subtotal_max_cents"]),
            int(quote["tax_min"]["total_cents"]),
            int(quote["tax_max"]["total_cents"]),
            package_tier,
            photos_json,
            source_channel,
            data.get("notes", ""),
            data.get("status", "new"),
            1 if data.get("consent_granted", True) else 0,
            data.get("consent_text", ""),
            data.get("consent_ip_hash", ""),
            data.get("consent_timestamp", now),
            optout_token,
            1 if data.get("opted_out", False) else 0,
            data.get("opted_out_at"),
            data.get("created_at", now),
            data.get("updated_at", now),
        ),
    )
    lead_id = cursor.lastrowid
    row = conn.execute("SELECT * FROM leads WHERE id = ?", (lead_id,)).fetchone()
    assert row is not None
    return serialize_lead(row)


def list_leads(
    conn: sqlite3.Connection,
    tenant_id: int,
    status: str | None = None,
    q: str | None = None,
    zone: str | None = None,
) -> list[dict[str, Any]]:
    sql = "SELECT * FROM leads WHERE tenant_id = ?"
    params: list[Any] = [tenant_id]

    if status:
        sql += " AND status = ?"
        params.append(status.strip())
    if zone:
        sql += " AND zone_id = ?"
        params.append(zone.strip())
    if q:
        like = f"%{q.strip()}%"
        sql += (
            " AND (reference LIKE ? OR customer_name LIKE ? OR customer_email LIKE ? "
            "OR customer_phone LIKE ? OR postal_code LIKE ? OR borough LIKE ?)"
        )
        params.extend([like, like, like, like, like, like])

    sql += " ORDER BY id DESC"
    rows = conn.execute(sql, params).fetchall()
    return [serialize_lead(r) for r in rows]


def get_lead_by_id(
    conn: sqlite3.Connection, tenant_id: int, lead_id: int
) -> dict[str, Any] | None:
    row = conn.execute(
        "SELECT * FROM leads WHERE id = ? AND tenant_id = ?", (lead_id, tenant_id)
    ).fetchone()
    return serialize_lead(row) if row is not None else None


def get_lead_by_reference(
    conn: sqlite3.Connection, reference: str
) -> dict[str, Any] | None:
    row = conn.execute(
        "SELECT * FROM leads WHERE reference = ?", (reference.strip(),)
    ).fetchone()
    return serialize_lead(row) if row is not None else None


def update_lead(
    conn: sqlite3.Connection,
    tenant_id: int,
    lead_id: int,
    status: str | None = None,
    notes: str | None = None,
    commit: bool = True,
) -> dict[str, Any] | None:
    existing = get_lead_by_id(conn, tenant_id, lead_id)
    if existing is None:
        return None

    new_status = existing["status"]
    if status is not None:
        if status not in VALID_LEAD_STATUSES:
            raise ValueError(f"Invalid status: {status!r}")
        new_status = status

    new_notes = existing["notes"] if notes is None else str(notes)
    now = utc_now_iso()
    conn.execute(
        "UPDATE leads SET status = ?, notes = ?, updated_at = ? WHERE id = ? AND tenant_id = ?",
        (new_status, new_notes, now, lead_id, tenant_id),
    )
    if commit:
        conn.commit()
    return get_lead_by_id(conn, tenant_id, lead_id)


def delete_lead(conn: sqlite3.Connection, tenant_id: int, lead_id: int) -> bool:
    cur = conn.execute(
        "DELETE FROM leads WHERE id = ? AND tenant_id = ?", (lead_id, tenant_id)
    )
    conn.commit()
    return cur.rowcount > 0


def mark_lead_opted_out(
    conn: sqlite3.Connection, optout_token: str
) -> dict[str, Any] | None:
    row = conn.execute(
        "SELECT * FROM leads WHERE optout_token = ?", (optout_token,)
    ).fetchone()
    if row is None:
        return None

    now = row["opted_out_at"] or utc_now_iso()
    conn.execute(
        """
        UPDATE leads
        SET opted_out = 1, opted_out_at = COALESCE(opted_out_at, ?), updated_at = ?
        WHERE id = ?
        """,
        (now, utc_now_iso(), row["id"]),
    )
    conn.execute(
        """
        UPDATE followups
        SET status = 'cancelled', error = 'opted_out'
        WHERE lead_id = ? AND audience = 'customer' AND status = 'pending'
        """,
        (row["id"],),
    )
    conn.commit()
    updated = conn.execute("SELECT * FROM leads WHERE id = ?", (row["id"],)).fetchone()
    assert updated is not None
    return serialize_lead(updated)


def record_widget_event(
    conn: sqlite3.Connection,
    tenant_id: int,
    event_type: str,
    channel: str = "inline",
    session_id: str = "",
    source_url: str = "",
) -> None:
    """Record a widget analytics funnel event."""
    conn.execute(
        """
        INSERT INTO widget_events (
            tenant_id, event_type, channel, session_id, source_url, created_at
        ) VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            tenant_id,
            event_type,
            channel or "inline",
            session_id or "",
            source_url or "",
            utc_now_iso(),
        ),
    )
    conn.commit()


def get_funnel_stats(conn: sqlite3.Connection, tenant_id: int) -> dict[str, Any]:
    """Compute widget conversion funnel counts and rates for a tenant."""
    event_keys = (
        "widget_loaded",
        "widget_opened",
        "step_2",
        "step_3",
        "step_4",
        "lead_submitted",
    )
    counts: dict[str, int] = {k: 0 for k in event_keys}
    rows = conn.execute(
        """
        SELECT
            event_type,
            COUNT(DISTINCT CASE WHEN session_id != '' THEN session_id END) AS distinct_sessions,
            SUM(CASE WHEN session_id = '' THEN 1 ELSE 0 END) AS anon_rows
        FROM widget_events
        WHERE tenant_id = ?
        GROUP BY event_type
        """,
        (tenant_id,),
    ).fetchall()
    for r in rows:
        et = r["event_type"]
        if et in counts:
            counts[et] = int(r["distinct_sessions"] or 0) + int(r["anon_rows"] or 0)

    widget_loaded = counts["widget_loaded"]
    step_2 = counts["step_2"]
    lead_submitted = counts["lead_submitted"]
    start_rate = round(step_2 / max(1, widget_loaded) * 100, 1)
    completion_rate = round(lead_submitted / max(1, step_2) * 100, 1)

    return {
        **counts,
        "start_rate": start_rate,
        "completion_rate": completion_rate,
    }


def get_tenant_stats(conn: sqlite3.Connection, tenant_id: int) -> dict[str, Any]:
    rows = conn.execute(
        "SELECT * FROM leads WHERE tenant_id = ? ORDER BY id DESC", (tenant_id,)
    ).fetchall()

    by_status = {s: 0 for s in VALID_LEAD_STATUSES}
    by_zone: dict[str, int] = {}
    pipeline_cents = 0
    booked_cents = 0

    for r in rows:
        st = r["status"]
        by_status[st] = by_status.get(st, 0) + 1
        zid = r["zone_id"]
        by_zone[zid] = by_zone.get(zid, 0) + 1

        midpoint = (int(r["total_min_cents"]) + int(r["total_max_cents"])) // 2
        if st != "lost":
            pipeline_cents += midpoint
        if st == "booked":
            booked_cents += midpoint

    total_leads = len(rows)
    booked_count = by_status.get("booked", 0)
    conversion_rate = round((booked_count / total_leads) * 100.0, 1) if total_leads else 0.0

    f_counts = conn.execute(
        """
        SELECT
            SUM(CASE WHEN status = 'pending' THEN 1 ELSE 0 END) AS pending_cnt,
            SUM(CASE WHEN status = 'sent' THEN 1 ELSE 0 END) AS sent_cnt
        FROM followups
        WHERE tenant_id = ?
        """,
        (tenant_id,),
    ).fetchone()

    return {
        "total_leads": total_leads,
        "pipeline_cents": pipeline_cents,
        "booked_cents": booked_cents,
        "conversion_rate": conversion_rate,
        "pending_followups": int(f_counts["pending_cnt"] or 0) if f_counts else 0,
        "sent_followups": int(f_counts["sent_cnt"] or 0) if f_counts else 0,
        "by_status": by_status,
        "by_zone": by_zone,
        "funnel": get_funnel_stats(conn, tenant_id),
        "recent_leads": [serialize_lead(r) for r in rows[:5]],
    }


def list_followups(conn: sqlite3.Connection, tenant_id: int) -> list[dict[str, Any]]:
    rows = conn.execute(
        """
        SELECT f.*, l.reference AS lead_reference, l.customer_name AS customer_name
        FROM followups f
        JOIN leads l ON l.id = f.lead_id
        WHERE f.tenant_id = ?
        ORDER BY f.id DESC
        """,
        (tenant_id,),
    ).fetchall()
    return [serialize_followup(r) for r in rows]


# --- Commercial Orders & Subscriptions ---


def ensure_unique_slug(conn: sqlite3.Connection, raw_name: str) -> str:
    """Return a clean unique tenant slug derived from a business name."""
    base = _slugify(raw_name) or f"client-{generate_token(4).lower()}"
    if get_tenant_by_slug(conn, base) is None:
        return base
    for idx in range(2, 50):
        cand = f"{base}-{idx}"
        if get_tenant_by_slug(conn, cand) is None:
            return cand
    return f"{base}-{generate_token(3).lower()}"


def serialize_order(row: sqlite3.Row) -> dict[str, Any]:
    """Convert an order SQLite row into a structured dictionary."""
    return {
        "id": row["id"],
        "order_number": row["order_number"],
        "tenant_id": row["tenant_id"],
        "tenant_slug": row["tenant_slug"],
        "plan_id": row["plan_id"],
        "billing_cycle": row["billing_cycle"],
        "setup_addon": bool(row["setup_addon"]),
        "promo_code": row["promo_code"],
        "subtotal_cents": row["subtotal_cents"],
        "tps_cents": row["tps_cents"],
        "tvq_cents": row["tvq_cents"],
        "total_cents": row["total_cents"],
        "currency": row["currency"],
        "customer_name": row["customer_name"],
        "customer_email": row["customer_email"],
        "customer_phone": row["customer_phone"],
        "business_name": row["business_name"],
        "billing_postal_code": row["billing_postal_code"],
        "billing_region": row["billing_region"],
        "coverage_scope": row["coverage_scope"],
        "lang": row["lang"],
        "payment_provider": row["payment_provider"],
        "payment_status": row["payment_status"],
        "stripe_session_id": row["stripe_session_id"],
        "stripe_customer_id": row["stripe_customer_id"],
        "license_key": row["license_key"],
        "access_token": row["access_token"],
        "notes": row["notes"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def generate_order_number(conn: sqlite3.Connection) -> str:
    year = datetime.now(timezone.utc).year
    for _ in range(10):
        suffix = generate_token(4).upper().replace("-", "").replace("_", "")[:5]
        num = f"ORD-{year}-{suffix}"
        exists = conn.execute(
            "SELECT 1 FROM orders WHERE order_number = ?", (num,)
        ).fetchone()
        if exists is None:
            return num
    return f"ORD-{year}-{int(datetime.now(timezone.utc).timestamp())}"


def create_order(
    conn: sqlite3.Connection, data: dict[str, Any], commit: bool = True
) -> dict[str, Any]:
    """Insert a SaaS widget subscription/setup order."""
    now = utc_now_iso()
    order_number = data.get("order_number") or generate_order_number(conn)
    access_token = data.get("access_token") or generate_token(24)
    cursor = conn.execute(
        """
        INSERT INTO orders (
            order_number, tenant_id, tenant_slug, plan_id, billing_cycle,
            setup_addon, promo_code, subtotal_cents, tps_cents, tvq_cents,
            total_cents, currency, customer_name, customer_email, customer_phone,
            business_name, billing_postal_code, billing_region, coverage_scope,
            lang, payment_provider, payment_status, stripe_session_id,
            stripe_customer_id, license_key, access_token, notes,
            created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            order_number,
            data.get("tenant_id"),
            str(data.get("tenant_slug") or ""),
            str(data["plan_id"]),
            str(data.get("billing_cycle") or "monthly"),
            1 if data.get("setup_addon") else 0,
            str(data.get("promo_code") or ""),
            int(data["subtotal_cents"]),
            int(data["tps_cents"]),
            int(data["tvq_cents"]),
            int(data["total_cents"]),
            str(data.get("currency") or "CAD"),
            str(data["customer_name"]),
            str(data["customer_email"]),
            str(data.get("customer_phone") or ""),
            str(data["business_name"]),
            str(data.get("billing_postal_code") or ""),
            str(data.get("billing_region") or ""),
            str(data.get("coverage_scope") or "all_quebec"),
            str(data.get("lang") or "fr"),
            str(data.get("payment_provider") or "instant"),
            str(data.get("payment_status") or "paid"),
            str(data.get("stripe_session_id") or ""),
            str(data.get("stripe_customer_id") or ""),
            str(data["license_key"]),
            access_token,
            str(data.get("notes") or ""),
            data.get("created_at", now),
            data.get("updated_at", now),
        ),
    )
    if commit:
        conn.commit()
    row = conn.execute("SELECT * FROM orders WHERE id = ?", (cursor.lastrowid,)).fetchone()
    assert row is not None
    return serialize_order(row)


def get_order_by_number(
    conn: sqlite3.Connection, order_number: str
) -> dict[str, Any] | None:
    row = conn.execute(
        "SELECT * FROM orders WHERE order_number = ?", (order_number.strip(),)
    ).fetchone()
    return serialize_order(row) if row is not None else None


def list_orders(
    conn: sqlite3.Connection, status: str | None = None
) -> list[dict[str, Any]]:
    sql = "SELECT * FROM orders"
    params: list[Any] = []
    if status:
        sql += " WHERE payment_status = ?"
        params.append(status.strip())
    sql += " ORDER BY id DESC"
    rows = conn.execute(sql, params).fetchall()
    return [serialize_order(r) for r in rows]


def update_order_status(
    conn: sqlite3.Connection,
    order_number: str,
    payment_status: str,
    stripe_session_id: str | None = None,
    stripe_customer_id: str | None = None,
) -> dict[str, Any] | None:
    if payment_status not in VALID_ORDER_STATUSES:
        raise ValueError(f"Invalid payment_status: {payment_status!r}")
    existing = get_order_by_number(conn, order_number)
    if existing is None:
        return None
    now = utc_now_iso()
    conn.execute(
        """
        UPDATE orders
        SET payment_status = ?,
            stripe_session_id = COALESCE(NULLIF(?, ''), stripe_session_id),
            stripe_customer_id = COALESCE(NULLIF(?, ''), stripe_customer_id),
            updated_at = ?
        WHERE order_number = ?
        """,
        (
            payment_status,
            stripe_session_id or "",
            stripe_customer_id or "",
            now,
            order_number.strip(),
        ),
    )
    conn.commit()
    return get_order_by_number(conn, order_number)


def get_billing_summary(conn: sqlite3.Connection) -> dict[str, Any]:
    """Compute SaaS MRR, revenue, and plan counts from orders."""
    rows = conn.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
    mrr_cents = 0
    total_revenue_cents = 0
    paid_count = 0
    pending_count = 0
    by_plan = {"essential": 0, "pro": 0, "multi": 0}
    plan_monthly_rates = {"essential": 2900, "pro": 7900, "multi": 14900}
    plan_annual_monthly_rates = {"essential": 27840 // 12, "pro": 75840 // 12, "multi": 143040 // 12}

    for r in rows:
        st = r["payment_status"]
        if st == "paid":
            paid_count += 1
            total_revenue_cents += int(r["total_cents"] or 0)
            pid = r["plan_id"]
            by_plan[pid] = by_plan.get(pid, 0) + 1
            if str(r["billing_cycle"] or "monthly").strip().lower() == "annual":
                mrr_cents += plan_annual_monthly_rates.get(pid, 0)
            else:
                mrr_cents += plan_monthly_rates.get(pid, 0)
        elif st == "pending":
            pending_count += 1

    return {
        "total_orders": len(rows),
        "paid_orders": paid_count,
        "pending_orders": pending_count,
        "mrr_cents": mrr_cents,
        "total_revenue_cents": total_revenue_cents,
        "by_plan": by_plan,
    }


# --- Demo Seeding ---


def ensure_admin_user(conn: sqlite3.Connection) -> bool:
    """Create the bootstrap admin from env if missing; return True if one was created.

    The public demo password is only used as a fallback in demo mode. Production
    startup refuses weak or missing passwords before this runs (see
    ``config.validate_runtime_config``).
    """
    admin_email = (
        os.environ.get("DEVISMTL_ADMIN_EMAIL")
        or config.DEVISMTL_ADMIN_EMAIL
        or "admin@devismtl.ca"
    ).strip().lower()
    explicit_pass = (
        os.environ.get("DEVISMTL_ADMIN_PASSWORD")
        or config.DEVISMTL_ADMIN_PASSWORD
        or ""
    ).strip()
    admin_pass = explicit_pass or (config.DEMO_ADMIN_PASSWORD if config.is_demo_mode() else "")
    if not (admin_email and admin_pass) or get_user_by_email(conn, admin_email) is not None:
        return False
    conn.execute(
        "INSERT INTO users (email, name, password_hash, role, created_at) VALUES (?, ?, ?, ?, ?)",
        (admin_email, "Équipe DevisMTL", hash_password(admin_pass), "admin", utc_now_iso()),
    )
    conn.commit()
    return True


def find_users_with_password(db_path: str | Path, password: str) -> list[str]:
    """Return emails of users whose stored hash matches password (e.g. the public demo one)."""
    from app.security import verify_password

    conn = get_connection(db_path)
    try:
        rows = conn.execute("SELECT email, password_hash FROM users").fetchall()
    finally:
        conn.close()
    return [r["email"] for r in rows if verify_password(password, r["password_hash"])]


def reset_demo_data(db_path: str | Path, uploads_dir: str | Path | None = None) -> None:
    """Wipe all rows (and uploaded photos) and re-seed demo data. Public demo servers only."""
    import shutil

    init_db(db_path)
    conn = get_connection(db_path)
    try:
        for table in ("followups", "widget_events", "leads", "orders", "sessions", "tenants", "users"):
            conn.execute(f"DELETE FROM {table}")  # noqa: S608 - fixed table names
        conn.execute("DELETE FROM sqlite_sequence")
        conn.commit()
    finally:
        conn.close()
    target = Path(uploads_dir) if uploads_dir is not None else Path(db_path).parent / "uploads"
    if target.is_dir():
        shutil.rmtree(target, ignore_errors=True)
    seed_demo_data(db_path)


def seed_demo_data(db_path: str | Path) -> None:
    """Idempotently seed default admin user, 6 Montreal tenants, 7 realistic leads, and funnel events."""
    init_db(db_path)
    conn = get_connection(db_path)
    try:
        now = datetime.now(timezone.utc)
        now_iso = now.isoformat()

        ensure_admin_user(conn)

        demo_tenants = [
            {
                "slug": "menage-montreal",
                "name_fr": "Ménage Éclat Montréal",
                "name_en": "Montreal Sparkle Cleaning",
                "industry": "cleaning",
                "phone": "514-555-0142",
                "email": "bonjour@menage-eclat.ca",
                "booking_url": "https://cal.example.ca/menage-montreal",
                "brand_color": "#0F766E",
                "default_lang": "fr",
            },
            {
                "slug": "deneigement-nord",
                "name_fr": "Déneigement du Nord & Laval",
                "name_en": "North Shore & Laval Snow",
                "industry": "snow_removal",
                "phone": "450-555-0188",
                "email": "dispatch@deneigement-nord.ca",
                "booking_url": "https://cal.example.ca/deneigement-nord",
                "brand_color": "#1D4ED8",
                "default_lang": "fr",
            },
            {
                "slug": "demenagement-plateau",
                "name_fr": "Déménagement Plateau Express",
                "name_en": "Plateau Express Moving",
                "industry": "moving",
                "phone": "514-555-0199",
                "email": "devis@plateau-express.ca",
                "booking_url": "https://cal.example.ca/plateau-express",
                "brand_color": "#B45309",
                "default_lang": "fr",
            },
            {
                "slug": "paysagement-rive",
                "name_fr": "Paysagement Rive-Montréal",
                "name_en": "Greater Montreal Landscaping",
                "industry": "landscaping",
                "phone": "450-555-0123",
                "email": "info@paysagement-rive.ca",
                "booking_url": "https://cal.example.ca/paysagement-rive",
                "brand_color": "#15803D",
                "default_lang": "fr",
            },
            {
                "slug": "lavage-pro-mtl",
                "name_fr": "Lavage Pro MTL",
                "name_en": "MTL Pro Pressure Washing",
                "industry": "pressure_washing",
                "phone": "514-555-0164",
                "email": "soumissions@lavagepromtl.ca",
                "booking_url": "https://cal.example.ca/lavage-pro-mtl",
                "brand_color": "#0369A1",
                "default_lang": "fr",
            },
            {
                "slug": "thermopompe-mtl",
                "name_fr": "Climatisation & Thermopompes Montréal",
                "name_en": "Montreal Heat Pump & HVAC",
                "industry": "heat_pump",
                "phone": "514-555-0245",
                "email": "devis@thermopompemtl.ca",
                "booking_url": "https://cal.example.ca/thermopompe-mtl",
                "brand_color": "#0284C7",
                "default_lang": "fr",
                "branding": {
                    "primary_color": "#0284C7",
                    "rbq_number": "5814-2209-01",
                },
            },
        ]

        for t_data in demo_tenants:
            if get_tenant_by_slug(conn, t_data["slug"]) is None:
                create_tenant(conn, t_data)

        lead_count = conn.execute("SELECT COUNT(*) FROM leads").fetchone()[0]
        if lead_count == 0:
            demo_leads = [
                {
                    "tenant_slug": "menage-montreal",
                    "reference": "MTL-2026-1001",
                    "service_id": "residential_cleaning",
                    "lang": "fr",
                    "customer_name": "Camille Tremblay",
                    "customer_email": "camille.tremblay@exemple.ca",
                    "customer_phone": "514-555-0211",
                    "postal_code": "H2J 1K3",
                    "answers": {
                        "dwelling_size": "4_half",
                        "cleaning_scope": "deep",
                        "bathrooms": 1,
                        "frequency": "biweekly",
                    },
                    "addons": ["pets", "interior_windows"],
                    "status": "booked",
                    "notes": "Duplex Plateau, entrée ruelle verte.",
                    "hours_ago": 48,
                },
                {
                    "tenant_slug": "deneigement-nord",
                    "reference": "MTL-2026-1002",
                    "service_id": "driveway_snow",
                    "lang": "fr",
                    "customer_name": "Marc-Antoine Gagnon",
                    "customer_email": "ma.gagnon@exemple.ca",
                    "customer_phone": "450-555-0344",
                    "postal_code": "H7V 2B4",
                    "answers": {
                        "driveway_type": "double",
                        "tempo_shelter": "single_tempo",
                        "stairs_walkways": 1,
                        "plan_type": "seasonal",
                    },
                    "addons": ["abrasive"],
                    "status": "quoted",
                    "notes": "Chomedey — abri Tempo déjà installé.",
                    "hours_ago": 26,
                },
                {
                    "tenant_slug": "paysagement-rive",
                    "reference": "MTL-2026-1003",
                    "service_id": "lawn_care",
                    "lang": "fr",
                    "customer_name": "Sophie Bouchard",
                    "customer_email": "sophie.bouchard@exemple.ca",
                    "customer_phone": "450-555-0412",
                    "postal_code": "J4K 1T2",
                    "answers": {
                        "lot_sqft": 4500,
                        "frequency": "biweekly",
                    },
                    "addons": ["edging", "cedar_hedge"],
                    "status": "contacted",
                    "notes": "Longueuil — haie de cèdres arrière 8 pi.",
                    "hours_ago": 18,
                },
                {
                    "tenant_slug": "demenagement-plateau",
                    "reference": "MTL-2026-1004",
                    "service_id": "local_move",
                    "lang": "fr",
                    "customer_name": "Julien Lavoie",
                    "customer_email": "julien.lavoie@exemple.ca",
                    "customer_phone": "514-555-0589",
                    "postal_code": "H3C 2G8",
                    "answers": {
                        "dwelling_size": "5_half",
                        "stairs_flights": 2,
                        "crew_size": "3_movers",
                        "season": "july1_peak",
                    },
                    "addons": ["appliances", "wardrobe_protection"],
                    "status": "new",
                    "notes": "Griffintown vers Rosemont le 1er juillet.",
                    "hours_ago": 4,
                },
                {
                    "tenant_slug": "lavage-pro-mtl",
                    "reference": "MTL-2026-1005",
                    "service_id": "exterior_pressure_wash",
                    "lang": "fr",
                    "customer_name": "Nadia Pelletier",
                    "customer_email": "nadia.pelletier@exemple.ca",
                    "customer_phone": "450-555-0671",
                    "postal_code": "J6W 3P1",
                    "answers": {
                        "building_type": "single_home",
                        "paver_sqft": 600,
                    },
                    "addons": ["polymeric_sand", "gutter_cleaning"],
                    "status": "quoted",
                    "notes": "Terrebonne — allée pavé uni + terrasse arrière.",
                    "hours_ago": 12,
                },
                {
                    "tenant_slug": "menage-montreal",
                    "reference": "MTL-2026-1006",
                    "service_id": "residential_cleaning",
                    "lang": "en",
                    "customer_name": "Daniel Miller",
                    "customer_email": "daniel.miller@example.ca",
                    "customer_phone": "514-555-0730",
                    "postal_code": "H4A 2Z5",
                    "answers": {
                        "dwelling_size": "5_half",
                        "cleaning_scope": "regular",
                        "bathrooms": 2,
                        "frequency": "weekly",
                    },
                    "addons": ["fridge_oven"],
                    "status": "new",
                    "notes": "NDG lower duplex, prefers Friday morning.",
                    "hours_ago": 2,
                },
                {
                    "tenant_slug": "thermopompe-mtl",
                    "reference": "MTL-2026-1007",
                    "service_id": "wall_heat_pump",
                    "lang": "fr",
                    "customer_name": "Éric Beaulieu",
                    "customer_email": "eric.beaulieu@exemple.ca",
                    "customer_phone": "514-555-0891",
                    "postal_code": "H3Y 1R2",
                    "answers": {
                        "capacity": "18000_btu",
                        "indoor_heads": 2,
                    },
                    "addons": ["extended_warranty_10yr"],
                    "package_tier": "recommended",
                    "status": "quoted",
                    "notes": "Westmount — cottage 2 étages, subvention LogisVert demandée.",
                    "hours_ago": 6,
                },
            ]

            for item in demo_leads:
                tenant = get_tenant_by_slug(conn, item["tenant_slug"])
                assert tenant is not None
                pkg_tier = item.get("package_tier", "essential")
                quote = calculate_quote(
                    tenant["config"],
                    item["service_id"],
                    item["answers"],
                    item["addons"],
                    item["postal_code"],
                    lang=item["lang"],
                    package_tier=pkg_tier,
                )
                created_dt = now - timedelta(hours=item["hours_ago"])
                created_iso = created_dt.isoformat()
                lead = insert_lead(
                    conn,
                    {
                        "reference": item["reference"],
                        "tenant_id": tenant["id"],
                        "service_id": item["service_id"],
                        "lang": item["lang"],
                        "customer_name": item["customer_name"],
                        "customer_email": item["customer_email"],
                        "customer_phone": item["customer_phone"],
                        "postal_code": item["postal_code"],
                        "answers": item["answers"],
                        "addons": item["addons"],
                        "quote": quote,
                        "package_tier": pkg_tier,
                        "status": item["status"],
                        "notes": item["notes"],
                        "consent_granted": True,
                        "consent_text": (
                            "J'accepte de recevoir mon estimation et les suivis (Loi 25 / LCAP)."
                            if item["lang"] == "fr"
                            else "I agree to receive my estimate and follow-ups (Law 25 / CASL)."
                        ),
                        "consent_ip_hash": hash_ip("127.0.0.1", "seed"),
                        "consent_timestamp": created_iso,
                        "created_at": created_iso,
                        "updated_at": created_iso,
                    },
                )

                # Seed sample outbox follow-up rows
                svc_name = (
                    quote["service_name_fr"]
                    if item["lang"] == "fr"
                    else quote["service_name_en"]
                )
                total_str = (
                    quote["formatted"]["range_total_fr"]
                    if item["lang"] == "fr"
                    else quote["formatted"]["range_total_en"]
                )
                conn.execute(
                    """
                    INSERT INTO followups (
                        tenant_id, lead_id, step_index, audience, channel,
                        recipient, subject, body, status, provider, error,
                        scheduled_for, sent_at, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        tenant["id"],
                        lead["id"],
                        0,
                        "customer",
                        "email",
                        lead["customer_email"],
                        f"Estimation {svc_name} ({lead['reference']})",
                        f"Estimation : {total_str}",
                        "sent",
                        "outbox",
                        "",
                        created_iso,
                        created_iso,
                        created_iso,
                    ),
                )
                if item["status"] not in ("booked", "lost"):
                    next_sched = (created_dt + timedelta(hours=24)).isoformat()
                    conn.execute(
                        """
                        INSERT INTO followups (
                            tenant_id, lead_id, step_index, audience, channel,
                            recipient, subject, body, status, provider, error,
                            scheduled_for, sent_at, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            tenant["id"],
                            lead["id"],
                            1,
                            "customer",
                            "email",
                            lead["customer_email"],
                            f"Suivi devis {lead['reference']}",
                            f"Votre devis {lead['reference']} ({total_str}) est prêt.",
                            "pending",
                            "outbox",
                            "",
                            next_sched,
                            None,
                            created_iso,
                        ),
                    )
            conn.commit()

        event_count = conn.execute("SELECT COUNT(*) FROM widget_events").fetchone()[0]
        if event_count == 0:
            funnel_seeds = {
                "menage-montreal": [
                    ("widget_loaded", 120),
                    ("widget_opened", 78),
                    ("step_2", 54),
                    ("step_3", 38),
                    ("step_4", 26),
                    ("lead_submitted", 18),
                ],
                "thermopompe-mtl": [
                    ("widget_loaded", 85),
                    ("widget_opened", 52),
                    ("step_2", 36),
                    ("step_3", 24),
                    ("step_4", 16),
                    ("lead_submitted", 10),
                ],
            }
            for t_slug, steps in funnel_seeds.items():
                tenant = get_tenant_by_slug(conn, t_slug)
                if tenant is None:
                    continue
                t_id = int(tenant["id"])
                for ev_type, count in steps:
                    for idx in range(count):
                        conn.execute(
                            """
                            INSERT INTO widget_events (
                                tenant_id, event_type, channel, session_id, source_url, created_at
                            ) VALUES (?, ?, 'inline', ?, '', ?)
                            """,
                            (t_id, ev_type, f"seed-{t_slug}-{idx}", now_iso),
                        )
            conn.commit()

        order_count = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
        if order_count == 0:
            t_menage = get_tenant_by_slug(conn, "menage-montreal")
            t_hvac = get_tenant_by_slug(conn, "thermopompe-mtl")
            if t_menage is not None:
                create_order(
                    conn,
                    {
                        "order_number": "ORD-2026-8101",
                        "tenant_id": t_menage["id"],
                        "tenant_slug": t_menage["slug"],
                        "plan_id": "pro",
                        "billing_cycle": "monthly",
                        "setup_addon": False,
                        "promo_code": "",
                        "subtotal_cents": 7900,
                        "tps_cents": 395,
                        "tvq_cents": 788,
                        "total_cents": 9083,
                        "customer_name": "Émilie Gagné",
                        "customer_email": "bonjour@menage-eclat.ca",
                        "customer_phone": "514-555-0142",
                        "business_name": "Ménage Éclat Montréal",
                        "billing_postal_code": "H2J 1K3",
                        "billing_region": "Plateau-Mont-Royal · Île de Montréal",
                        "coverage_scope": "greater_montreal",
                        "lang": "fr",
                        "payment_provider": "stripe",
                        "payment_status": "paid",
                        "license_key": "DMTL-8101-A4F9",
                        "created_at": (now - timedelta(days=14)).isoformat(),
                        "updated_at": (now - timedelta(days=14)).isoformat(),
                    },
                )
            if t_hvac is not None:
                create_order(
                    conn,
                    {
                        "order_number": "ORD-2026-8102",
                        "tenant_id": t_hvac["id"],
                        "tenant_slug": t_hvac["slug"],
                        "plan_id": "multi",
                        "billing_cycle": "annual",
                        "setup_addon": True,
                        "promo_code": "QUEBEC20",
                        "subtotal_cents": 130352,
                        "tps_cents": 6518,
                        "tvq_cents": 13003,
                        "total_cents": 149873,
                        "customer_name": "Patrice Desrosiers",
                        "customer_email": "devis@thermopompemtl.ca",
                        "customer_phone": "514-555-0245",
                        "business_name": "Climatisation & Thermopompes Montréal",
                        "billing_postal_code": "H7V 2B4",
                        "billing_region": "Chomedey · Laval",
                        "coverage_scope": "all_quebec",
                        "lang": "fr",
                        "payment_provider": "stripe",
                        "payment_status": "paid",
                        "license_key": "DMTL-8102-C9B2",
                        "created_at": (now - timedelta(days=4)).isoformat(),
                        "updated_at": (now - timedelta(days=4)).isoformat(),
                    },
                )
    finally:
        conn.close()
