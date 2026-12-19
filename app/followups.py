"""Follow-up templating, scheduling, outbox/SMTP/Resend/Twilio dispatch, and webhooks."""

from __future__ import annotations

import base64
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
import json
import logging
import os
from pathlib import Path
import re
import smtplib
import ssl
import threading
from typing import Any
import urllib.parse
import urllib.request

from app import config
from app.db import get_connection, utc_now_iso
from app.presets import DEFAULT_FOLLOWUP_TEMPLATES
from app.security import sign_webhook_payload, validate_public_http_url

logger = logging.getLogger(__name__)

_NANP_RE = re.compile(r"^1?([2-9]\d{2}[2-9]\d{6})$")
# Cap on customer SMS per tenant per rolling 24 h, bounding the cost of SMS-pumping abuse.
SMS_DAILY_CAP_PER_TENANT = 50


def normalize_nanp_phone(raw: str) -> str:
    """Return +1XXXXXXXXXX for a valid North American number, else "" (no SMS sent)."""
    m = _NANP_RE.fullmatch(re.sub(r"\D", "", raw or ""))
    return f"+1{m.group(1)}" if m else ""


def _tenant_sms_quota_left(conn: Any, tenant_id: int) -> int:
    since = (datetime.now(timezone.utc) - timedelta(hours=24)).isoformat()
    used = conn.execute(
        "SELECT COUNT(*) FROM followups WHERE tenant_id = ? AND channel = 'sms' "
        "AND audience = 'customer' AND created_at >= ?",
        (tenant_id, since),
    ).fetchone()[0]
    return max(0, SMS_DAILY_CAP_PER_TENANT - int(used))


_OPTOUT_FOOTER = {
    ("email", "fr"): "\n\n--\nSe désabonner : {url}",
    ("email", "en"): "\n\n--\nUnsubscribe: {url}",
    ("sms", "fr"): " Stop : {url}",
    ("sms", "en"): " Stop: {url}",
}


def ensure_optout_link(body: str, channel: str, lang: str, optout_url: str) -> str:
    """Append an unsubscribe link (CASL) when a customer template omits it."""
    if not optout_url or optout_url in body:
        return body
    key = ("sms" if channel == "sms" else "email", "en" if lang == "en" else "fr")
    return body.rstrip() + _OPTOUT_FOOTER[key].format(url=optout_url)


_MERGE_TAG_RE = re.compile(r"\{\{\s*([a-zA-Z0-9_]+)\s*\}\}")
_ZONE_LABELS_FR = {
    "montreal_island": "Île de Montréal",
    "laval": "Laval",
    "south_shore": "Rive-Sud (Longueuil · Brossard)",
    "north_shore": "Rive-Nord (Laurentides · Lanaudière)",
    "quebec_regions": "Régions du Québec",
}
_ZONE_LABELS_EN = {
    "montreal_island": "Island of Montreal",
    "laval": "Laval",
    "south_shore": "South Shore (Longueuil · Brossard)",
    "north_shore": "North Shore (Laurentides · Lanaudière)",
    "quebec_regions": "Quebec Regions",
}


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Block HTTP redirects on outbound webhook calls to prevent 3xx SSRF bypass."""

    def redirect_request(
        self, req: Any, fp: Any, code: int, msg: str, headers: Any, newurl: str
    ) -> None:
        return None


def render_template(template_str: str, context: dict[str, Any]) -> str:
    """Safely substitute {{key}} merge tags using values from context."""
    if not template_str:
        return ""
    return _MERGE_TAG_RE.sub(
        lambda m: str(context.get(m.group(1), "")), template_str
    )


def build_lead_context(
    tenant: dict[str, Any], lead: dict[str, Any], base_url: str
) -> dict[str, str]:
    """Build merge-tag context dictionary for a lead in its chosen language."""
    lang = "en" if str(lead.get("lang", "fr")).lower().startswith("en") else "fr"
    quote = lead.get("quote", {})
    formatted = quote.get("formatted", {})
    postal_info = quote.get("postal_info", {})

    business_name = tenant.get("name_en") if lang == "en" else tenant.get("name_fr")
    service_name = (
        lead.get("service_name_en") if lang == "en" else lead.get("service_name_fr")
    )
    borough = (
        postal_info.get("borough_en")
        if lang == "en"
        else postal_info.get("borough_fr")
    ) or lead.get("borough") or postal_info.get("zone_name_fr", "")

    clean_base = (base_url or "").rstrip("/")
    optout_path = f"/optout/{lead['optout_token']}"
    optout_url = f"{clean_base}{optout_path}" if clean_base else optout_path
    ref = str(lead.get("reference") or "")
    tok = str(lead.get("optout_token") or "")
    quote_path = f"/quote/{ref}?token={tok}" if ref and tok else ""
    quote_url = f"{clean_base}{quote_path}" if clean_base and quote_path else quote_path

    zone_id = str(lead.get("zone_id") or postal_info.get("zone_id") or "").strip()
    zone_map = _ZONE_LABELS_EN if lang == "en" else _ZONE_LABELS_FR
    zone_name = (
        (postal_info.get("zone_name_en") if lang == "en" else postal_info.get("zone_name_fr"))
        or zone_map.get(zone_id)
        or str(borough)
    )

    suffix = "en" if lang == "en" else "fr"
    return {
        "customer_name": str(lead.get("customer_name", "")),
        "business_name": str(business_name or ""),
        "service_name": str(service_name or ""),
        "reference": ref,
        "range_before_tax": str(formatted.get(f"range_before_tax_{suffix}", "")),
        "tps_range": str(formatted.get(f"tps_range_{suffix}", "")),
        "tvq_range": str(formatted.get(f"tvq_range_{suffix}", "")),
        "range_total": str(formatted.get(f"range_total_{suffix}", "")),
        "borough": str(borough),
        "zone_name": str(zone_name),
        "booking_url": str(tenant.get("booking_url") or clean_base or ""),
        "quote_url": quote_url,
        "phone": str(tenant.get("phone") or ""),
        "optout_url": optout_url,
    }


def schedule_lead_followups(
    conn: Any,
    tenant: dict[str, Any],
    lead: dict[str, Any],
    base_url: str,
) -> int:
    """Insert scheduled customer follow-ups and owner alert for a newly created lead."""
    now = datetime.now(timezone.utc)
    now_iso = now.isoformat()
    lang = "en" if str(lead.get("lang", "fr")).lower().startswith("en") else "fr"
    context = build_lead_context(tenant, lead, base_url)
    cfg = tenant.get("config", {})
    templates = cfg.get("followup_templates") or DEFAULT_FOLLOWUP_TEMPLATES

    scheduled_count = 0
    sms_phone = normalize_nanp_phone(str(lead.get("customer_phone", "")))
    sms_left = _tenant_sms_quota_left(conn, int(tenant["id"])) if sms_phone else 0

    for idx, tpl in enumerate(templates):
        if tpl.get("enabled") is False:
            continue
        step_index = int(tpl.get("step_index", idx))
        delay_minutes = int(tpl.get("delay_minutes", 0))
        channel = str(tpl.get("channel", "email")).lower()
        if channel == "sms":
            if sms_left <= 0:
                continue
            sms_left -= 1
            recipient = sms_phone
        else:
            recipient = lead.get("customer_email", "")
        if not recipient:
            continue

        subj_tpl = tpl.get(f"subject_{lang}") or tpl.get("subject_fr") or ""
        body_tpl = tpl.get(f"body_{lang}") or tpl.get("body_fr") or ""
        subject = render_template(subj_tpl, context)
        body = ensure_optout_link(
            render_template(body_tpl, context), channel, lang, context["optout_url"]
        )
        scheduled_for = (now + timedelta(minutes=delay_minutes)).isoformat()

        conn.execute(
            """
            INSERT INTO followups (
                tenant_id, lead_id, step_index, audience, channel,
                recipient, subject, body, status, provider, error,
                scheduled_for, sent_at, created_at
            ) VALUES (?, ?, ?, 'customer', ?, ?, ?, ?, 'pending', 'outbox', '', ?, NULL, ?)
            """,
            (
                tenant["id"],
                lead["id"],
                step_index,
                channel,
                recipient,
                subject,
                body,
                scheduled_for,
                now_iso,
            ),
        )
        scheduled_count += 1

    # Optional customer SMS confirmation if enabled and phone provided
    if cfg.get("sms_enabled") and sms_phone and sms_left > 0:
        sms_tpl = (
            "{{business_name}} : Votre estimation {{reference}} ({{range_total}}) est prête. "
            "Réserver : {{booking_url}} | Stop : {{optout_url}}"
            if lang == "fr"
            else "{{business_name}}: Your quote {{reference}} ({{range_total}}) is ready. "
            "Book: {{booking_url}} | Stop: {{optout_url}}"
        )
        conn.execute(
            """
            INSERT INTO followups (
                tenant_id, lead_id, step_index, audience, channel,
                recipient, subject, body, status, provider, error,
                scheduled_for, sent_at, created_at
            ) VALUES (?, ?, 0, 'customer', 'sms', ?, '', ?, 'pending', 'outbox', '', ?, NULL, ?)
            """,
            (
                tenant["id"],
                lead["id"],
                sms_phone,
                render_template(sms_tpl, context),
                now_iso,
                now_iso,
            ),
        )
        scheduled_count += 1

    # Owner instant alert
    if cfg.get("owner_notifications", True) and tenant.get("email"):
        owner_subject = (
            f"[DevisMTL] Nouvelle soumission {lead['reference']} — {lead['customer_name']}"
            if lang == "fr"
            else f"[DevisMTL] New lead {lead['reference']} — {lead['customer_name']}"
        )
        owner_body = (
            f"Client : {lead['customer_name']} ({lead['customer_email']}, {lead.get('customer_phone', '')})\n"
            f"Service : {context['service_name']}\n"
            f"Code postal / secteur : {lead['postal_code']} ({context['borough']})\n"
            f"Estimation totale : {context['range_total']}\n"
        )
        conn.execute(
            """
            INSERT INTO followups (
                tenant_id, lead_id, step_index, audience, channel,
                recipient, subject, body, status, provider, error,
                scheduled_for, sent_at, created_at
            ) VALUES (?, ?, -1, 'owner', 'email', ?, ?, ?, 'pending', 'outbox', '', ?, NULL, ?)
            """,
            (
                tenant["id"],
                lead["id"],
                tenant["email"],
                owner_subject,
                owner_body,
                now_iso,
                now_iso,
            ),
        )
        scheduled_count += 1

    return scheduled_count


def cancel_pending_followups_for_lead(
    conn: Any, lead_id: int, reason: str = "cancelled"
) -> int:
    """Cancel all pending customer follow-ups for a given lead."""
    cur = conn.execute(
        """
        UPDATE followups
        SET status = 'cancelled', error = ?
        WHERE lead_id = ? AND audience = 'customer' AND status = 'pending'
        """,
        (reason, lead_id),
    )
    return cur.rowcount


def _send_email_resend(recipient: str, subject: str, body: str, api_key: str) -> str:
    from_addr = os.environ.get("SMTP_FROM", config.SMTP_FROM) or "DevisMTL <onboarding@resend.dev>"
    payload = json.dumps(
        {
            "from": from_addr,
            "to": [recipient],
            "subject": subject,
            "text": body,
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        "https://api.resend.com/emails",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        if resp.status >= 400:
            raise RuntimeError(f"Resend HTTP {resp.status}")
    return "resend"


def _send_email_smtp(recipient: str, subject: str, body: str, smtp_host: str) -> str:
    smtp_port = int(os.environ.get("SMTP_PORT", str(config.SMTP_PORT)) or 587)
    smtp_user = os.environ.get("SMTP_USER", config.SMTP_USER)
    smtp_pass = os.environ.get("SMTP_PASS", config.SMTP_PASS)
    smtp_from = os.environ.get("SMTP_FROM", config.SMTP_FROM) or smtp_user or "no-reply@devismtl.ca"

    msg = EmailMessage()
    msg["From"] = smtp_from
    msg["To"] = recipient
    msg["Subject"] = subject
    msg.set_content(body)

    # Verify the server certificate and hostname; smtplib's default context does not.
    tls_context = ssl.create_default_context()
    if smtp_port == 465:
        with smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=10, context=tls_context) as server:
            if smtp_user and smtp_pass:
                server.login(smtp_user, smtp_pass)
            server.send_message(msg)
        return "smtp"

    with smtplib.SMTP(smtp_host, smtp_port, timeout=10) as server:
        server.ehlo()
        # Fail closed: never send credentials or personal data over plaintext SMTP.
        server.starttls(context=tls_context)
        server.ehlo()
        if smtp_user and smtp_pass:
            server.login(smtp_user, smtp_pass)
        server.send_message(msg)
    return "smtp"


def _send_sms_twilio(recipient: str, body: str, sid: str, token: str, from_num: str) -> str:
    url = f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json"
    form = urllib.parse.urlencode(
        {"To": recipient, "From": from_num, "Body": body}
    ).encode("utf-8")
    auth = base64.b64encode(f"{sid}:{token}".encode("utf-8")).decode("ascii")
    req = urllib.request.Request(
        url,
        data=form,
        headers={
            "Authorization": f"Basic {auth}",
            "Content-Type": "application/x-www-form-urlencoded",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        if resp.status >= 400:
            raise RuntimeError(f"Twilio HTTP {resp.status}")
    return "twilio"


def _dispatch_message(channel: str, recipient: str, subject: str, body: str) -> str:
    if config.is_public_demo():
        return "outbox"
    if channel == "sms":
        sid = os.environ.get("TWILIO_ACCOUNT_SID", config.TWILIO_ACCOUNT_SID)
        token = os.environ.get("TWILIO_AUTH_TOKEN", config.TWILIO_AUTH_TOKEN)
        from_num = os.environ.get("TWILIO_FROM", config.TWILIO_FROM)
        if sid and token and from_num:
            return _send_sms_twilio(recipient, body, sid, token, from_num)
        return "outbox"

    resend_key = os.environ.get("RESEND_API_KEY", config.RESEND_API_KEY)
    if resend_key:
        return _send_email_resend(recipient, subject, body, resend_key)

    smtp_host = os.environ.get("SMTP_HOST", config.SMTP_HOST)
    if smtp_host:
        return _send_email_smtp(recipient, subject, body, smtp_host)

    return "outbox"


def process_due_followups(
    db_path: str | Path,
    tenant_id: int | None = None,
    force_all: bool = False,
    batch_limit: int = 50,
) -> dict[str, int]:
    """Dispatch due follow-ups in bounded batches with per-row commits.

    Concurrency invariant: each row is claimed with a compare-and-set
    (``UPDATE ... WHERE status = 'pending'``) and committed *before* the
    external send. Only the worker whose UPDATE changes a row (rowcount > 0)
    proceeds, so overlapping workers/requests never double-send. Committing
    per row also keeps write locks short and preserves progress on a crash.
    """
    now_iso = utc_now_iso()
    conn = get_connection(db_path)
    processed = 0
    sent = 0
    failed = 0
    skipped = 0

    try:
        sql = """
            SELECT f.*, l.opted_out, l.status AS lead_status
            FROM followups f
            JOIN leads l ON l.id = f.lead_id
            WHERE f.status = 'pending'
        """
        params: list[Any] = []
        if not force_all:
            sql += " AND f.scheduled_for <= ?"
            params.append(now_iso)
        if tenant_id is not None:
            sql += " AND f.tenant_id = ?"
            params.append(tenant_id)
        sql += " ORDER BY f.scheduled_for ASC, f.id ASC LIMIT ?"
        params.append(max(1, int(batch_limit)))

        rows = conn.execute(sql, params).fetchall()
        for row in rows:
            if row["audience"] == "customer" and (
                row["opted_out"] or row["lead_status"] in ("booked", "lost")
            ):
                reason = "opted_out" if row["opted_out"] else f"lead_{row['lead_status']}"
                cur = conn.execute(
                    "UPDATE followups SET status = 'cancelled', error = ? WHERE id = ? AND status = 'pending'",
                    (reason, row["id"]),
                )
                conn.commit()
                if cur.rowcount > 0:
                    processed += 1
                    skipped += 1
                continue

            # Atomic claim: pending -> processing; losers skip the row.
            claim_cur = conn.execute(
                "UPDATE followups SET status = 'processing' WHERE id = ? AND status = 'pending'",
                (row["id"],),
            )
            conn.commit()
            if claim_cur.rowcount == 0:
                continue

            processed += 1
            try:
                provider = _dispatch_message(
                    row["channel"], row["recipient"], row["subject"], row["body"]
                )
                conn.execute(
                    """
                    UPDATE followups
                    SET status = 'sent', provider = ?, sent_at = ?, error = ''
                    WHERE id = ?
                    """,
                    (provider, utc_now_iso(), row["id"]),
                )
                conn.commit()
                sent += 1
            except Exception as exc:
                # Exception text can echo recipient addresses; log only its type.
                logger.warning(
                    "Follow-up dispatch failed for followup_id=%s channel=%s: %s",
                    row["id"],
                    row["channel"],
                    type(exc).__name__,
                )
                conn.execute(
                    "UPDATE followups SET status = 'failed', error = ? WHERE id = ?",
                    (str(exc)[:500], row["id"]),
                )
                conn.commit()
                failed += 1
    finally:
        conn.close()

    return {
        "processed": processed,
        "sent": sent,
        "failed": failed,
        "skipped": skipped,
    }


def fire_webhook(
    tenant: dict[str, Any], event_name: str, payload: dict[str, Any]
) -> None:
    """Send an asynchronous signed webhook POST if tenant.webhook_url is public and valid."""
    webhook_url = str(tenant.get("webhook_url", "")).strip()
    if not webhook_url or config.is_public_demo():
        return
    ok, _ = validate_public_http_url(webhook_url, resolve_dns=True)
    if not ok:
        return

    secret = str(tenant.get("webhook_secret", ""))
    body = json.dumps(
        {
            "event": event_name,
            "timestamp": utc_now_iso(),
            "tenant": tenant.get("slug", ""),
            "data": payload,
        },
        ensure_ascii=False,
    ).encode("utf-8")
    signature = sign_webhook_payload(secret, body)

    def _deliver() -> None:
        req = urllib.request.Request(
            webhook_url,
            data=body,
            headers={
                "Content-Type": "application/json",
                "X-DevisMTL-Event": event_name,
                "X-DevisMTL-Signature": signature,
            },
            method="POST",
        )
        try:
            opener = urllib.request.build_opener(_NoRedirectHandler())
            with opener.open(req, timeout=10):
                pass
        except Exception as exc:
            # Log only the host: webhook URLs may embed secret tokens in the path/query.
            logger.warning(
                "Webhook delivery failed for host=%s event=%s: %s",
                urllib.parse.urlsplit(webhook_url).hostname,
                event_name,
                exc,
            )

    thread = threading.Thread(target=_deliver, daemon=True)
    thread.start()


class FollowUpWorker:
    """Background polling worker that dispatches due follow-up messages."""

    def __init__(self, db_path: str | Path, interval_seconds: float = 30.0) -> None:
        self.db_path = Path(db_path)
        self.interval_seconds = interval_seconds
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        if self._thread is not None and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = threading.Thread(
            target=self._run_loop, name="DevisMTLFollowUpWorker", daemon=True
        )
        self._thread.start()

    def stop(self, timeout: float = 5.0) -> None:
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=timeout)

    def _run_loop(self) -> None:
        while not self._stop_event.is_set():
            try:
                process_due_followups(self.db_path)
            except Exception:
                logger.exception("FollowUpWorker iteration failed")
            self._stop_event.wait(self.interval_seconds)
