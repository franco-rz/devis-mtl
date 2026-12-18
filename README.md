<div align="center">
  <img src="marketing/assets/logo.png" alt="DevisMTL Logo" width="110" />
  <h1>DevisMTL</h1>
  <p>
    <strong>Instant Quoting, Quebec Postal Zone Pricing & Automated Follow-Ups SaaS</strong><br/>
    <em>Plateforme SaaS de soumissions instantanées, tarification par code postal et suivis automatisés pour les entreprises de services du Québec.</em>
  </p>
  <p>
    <img src="https://img.shields.io/badge/Python-3.12%20Stdlib-0f766e?style=flat-square" alt="Python 3.12 Stdlib" />
    <img src="https://img.shields.io/badge/Dependencies-Zero%20External-1d4ed8?style=flat-square" alt="Zero Dependencies" />
  </p>
</div>

---

## Visual Walkthroughs / Démonstrations

Recorded from the real running app: 1920×1080, 30 fps, H.264 (CRF 14), real cursor motion and live UI transitions. Click a preview to play the MP4.

### 1. Customer Quote Flow (service → details → postal zone → consent → confirmed quote)
[![DevisMTL Widget Flow](marketing/assets/demo-widget-flow.jpg)](marketing/assets/demo-widget-flow.mp4)

### 2. Landing Page, Live Simulator & Self-Serve CAD Checkout
[![DevisMTL Platform Tour](marketing/assets/demo-platform-tour.jpg)](marketing/assets/demo-platform-tour.mp4)

### 3. Multi-Tenant Admin, Conversion Funnel, CRM & Billing
[![DevisMTL Admin CRM](marketing/assets/demo-admin-crm.jpg)](marketing/assets/demo-admin-crm.mp4)

### Screenshots

| Landing page | Live simulator |
| :---: | :---: |
| ![Landing page](marketing/assets/preview-landing.png) | ![Simulator](marketing/assets/preview-simulator.png) |
| **Self-serve checkout** | **Admin dashboard** |
| ![Checkout](marketing/assets/preview-checkout.png) | ![Admin](marketing/assets/preview-admin.png) |

---

## Why DevisMTL Exists (The Problem & Solution)

In Greater Montreal and across Quebec, **60%+ of homeowners hire the first contractor who gives them a clear price**. Most local service businesses still rely on dead-end *"Contact Us"* forms that take 24–48 hours to answer—losing hot leads to competitors.

**DevisMTL** replaces static contact forms with a **1-line Shadow DOM quote calculator** that:
1. **Calculates realistic price ranges in 45 seconds** with live **Pre-tax / + TPS (5%) + TVQ (9.975%)** toggle.
2. **Detects all 422 Quebec postal FSAs (`G`, `H`, `J`)**—automatically applying borough/regional travel surcharges (Montreal Island, Laval, South Shore, North Shore, Quebec City, Estrie, Outaouais).
3. **Boosts average ticket size** with native **Good / Better / Best (`Essentiel` / `Recommandé` / `Premium`)** package cards and optional add-ons.
4. **Captures job photos** directly in the browser (auto-resized client-side) and issues an official **Printable PDF Quote with RBQ License**.
5. **Follows up automatically** via Email, SMS, and HMAC-SHA256 Webhooks (`+5 min`, `+24h`, `+72h`)—stopping immediately when a customer books or clicks 1-click CASL unsubscribe.
6. **Complies out of the box** with **Bill 96** (French-first + instant EN switch), **Law 25** (explicit consent, timestamped audit log, anonymized IP, 1-click delete), and **CASL (LCAP)**.

---

### DevisMTL Pricing Tiers ($ CAD + TPS/TVQ)

| Plan | Monthly | Annual (`-20%`) | Included |
| :--- | :---: | :---: | :--- |
| **Essentiel** | **$29 / mo** | **$23.20 / mo** (`$278.40/yr`) | 1 bilingual Shadow DOM widget, up to 100 quotes/mo, all 422 QC FSAs, exact TPS/TVQ, CSV export, Law 25 audit log |
| **Pro** | **$79 / mo** | **$63.20 / mo** (`$758.40/yr`) | **Unlimited quotes**, Good/Better/Best tiers, job photos, RBQ PDF quotes, white-label, automated Email + SMS follow-ups, CRM, HMAC webhooks, truck QR |

---

## Live Implementation & Embedding Guide

### Option 1 — Universal Floating Launcher (1 Line — WordPress, Wix, Squarespace, Shopify, HTML)
```html
<script src="https://your-domain.ca/widget.js" data-tenant="menage-montreal" async></script>
```

### Option 2 — Inline Embed Section
```html
<div data-devis-mtl-inline data-tenant="menage-montreal"></div>
<script src="https://your-domain.ca/widget.js" async></script>
```

### Option 3 — Auto-Resizing Iframe (Supports `theme`, `color`, `radius`, `reveal`, `hide_branding`)
```html
<iframe id="devismtl-embed-menage-montreal"
        src="https://your-domain.ca/embed/menage-montreal?lang=fr&theme=light"
        style="width:100%;border:0;min-height:620px;"
        loading="lazy"></iframe>
<script>
  window.addEventListener('message', function (e) {
    if (e.data && e.data.type === 'devis-mtl:resize' && e.data.height) {
      var f = document.getElementById('devismtl-embed-menage-montreal');
      if (f) f.style.height = e.data.height + 'px';
    }
  });
</script>
```

### Option 4 — Programmatic JavaScript API (React / Next.js / SPA)
```js
window.DevisMTL.mount(document.getElementById('quote-root'), {
  tenant: 'menage-montreal',
  mode: 'inline',
  lang: 'fr'
});
// Switch language dynamically (Bill 96):
window.DevisMTL.setLang('en');
```

### Option 5 — Direct Link & Printable Truck QR
Every tenant gets a shareable landing URL (`/q/<slug>`) and a vector SVG QR code inside `/admin` → **Installation** for vehicles, door hangers, and invoices.

---

## Quickstart & Local Testing

### 1. Run Locally (Zero `pip install` Required)
```bash
python3 run.py
```
Starts on `http://127.0.0.1:8080` and initializes `data/devismtl.db` with 6 Montreal demo businesses and realistic leads/orders.

Requires only Python 3.12+ (no `pip install`, no virtualenv). To customize settings, copy the example config first: `cp .env.example .env`. The defaults run in **demo mode** with simulated email/SMS/payments, so no third-party accounts are needed to try it.

### 1b. Run with Docker
```bash
docker build -t devismtl .
docker run --rm -p 8080:8080 \
  -e DEVISMTL_SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')" \
  -v devismtl-data:/var/data -e DEVISMTL_DB=/var/data/devismtl.db \
  devismtl
```
The image runs as non-root UID 1001 and exposes a health check at `/api/public/health`. Add `--env-file .env` to pass the full configuration (Stripe/Twilio/Resend keys stay in your local `.env`, which is git-ignored — never commit real keys).

### 2. Run Full Test Suite
```bash
python3 -m unittest discover -s tests -v
```
All **30 unit and HTTP integration tests** pass (`test_montreal_pricing.py`, `test_security_followups.py`, `test_api_integration.py`, `test_audit_fixes.py`).

### 3. Main Routes
| Route | Purpose |
| :--- | :--- |
| `/` | Bilingual landing page with live `widget.js` demo, ROI calculator, competitor matrix, annual/monthly toggle & FAQ |
| `/simulator` | Interactive SaaS sales simulator (Desktop/Tablet/Mobile preview, 422 QC FSA tester, live embed code generator) |
| `/checkout` | Self-serve CAD checkout (`Essentiel $29` / `Pro $79` / `Multi $149`, `-20%` annual, `$199` setup, promos, TPS/TVQ, Stripe) |
| `/admin` | 7-tab SaaS dashboard (demo mode only: seeded `admin@devismtl.ca` / `Montreal2026!` + 1-click demo login; outside demo mode no default admin exists unless `DEVISMTL_ADMIN_PASSWORD` is set) |
| `/demo-hosts` | CSS isolation lab simulating aggressive WordPress, Wix, Shopify & Bootstrap themes |
| `/q/<slug>` | Standalone shareable quote page |
| `/quote/<ref>?token=...` | Printable client PDF quote with RBQ license & GST/QST split |
| `/order/<num>?token=...` | Official invoice & license activation page |

---

## Architecture & Production Deployment

- **Zero external runtime dependencies**: Python 3.12 stdlib HTTP server + SQLite (WAL mode) + vanilla HTML/CSS/JS + Shadow DOM.
- **Security**: PBKDF2-HMAC-SHA256 password hashing, HMAC-SHA256 signed session tokens & webhook payloads, Stripe `Stripe-Signature` replay protection (`300s` window), per-IP rate limiting, XSS-safe escaping, parameterized SQL.
- **One-Click Cloud Deploy**: Includes [`Dockerfile`](Dockerfile), [`render.yaml`](render.yaml) (with persistent `/var/data` SQLite disk & `/api/public/health` check), and [`.env.example`](.env.example).

> **Before public production**: Set `DEVISMTL_DEMO_MODE=false`, generate a strong `DEVISMTL_SECRET_KEY`, change `DEVISMTL_ADMIN_PASSWORD`, set `DEVISMTL_BASE_URL` to your HTTPS domain, and configure `STRIPE_SECRET_KEY` / `STRIPE_WEBHOOK_SECRET` + `RESEND_API_KEY` (or `SMTP_*`) + `TWILIO_*`.

---

## Technical Reference

### About the Icon / Logo
The DevisMTL logo is the file [`marketing/assets/logo.png`](marketing/assets/logo.png), shown at the top of this README. A copy is served by the app from [`app/static/logo.png`](app/static/logo.png) and used by the landing page, admin dashboard, and quote/order pages for branding. Marketing creatives that reuse it live in [`marketing/assets/`](marketing/assets/).

### How It Works End-to-End
1. **Embed** — A business pastes one `<script src=".../widget.js" data-tenant="slug">` line (or iframe / `/q/<slug>` link / QR). `widget.js` renders the calculator inside a **Shadow DOM** so host-site CSS cannot break it.
2. **Configure** — The widget loads `GET /api/public/tenants/<slug>/config` (services, questions, add-ons, tiers, zones, branding, language).
3. **Price** — Each step calls `POST /api/public/tenants/<slug>/calculate`. `app/pricing.py` computes a min/max range from the service rate card, answers, add-ons and the Good/Better/Best tier; `app/montreal.py` + `app/quebec_fsas.py` map the postal code (first 3 chars, FSA) to a zone and travel surcharge; TPS 5% and TVQ 9.975% are computed server-side. The client never supplies prices.
4. **Capture** — `POST .../leads` stores the lead with Law 25 consent text, timestamp and an HMAC-anonymized IP, plus up to 3 photos (max 2 MiB each, validated server-side).
5. **Follow up** — On lead creation, `app/followups.py` renders merge-tag templates (`{{name}}` etc., delay in minutes, e.g. +5 min / +24 h / +72 h) into `followups` rows. A background `FollowUpWorker` thread delivers them via Resend/SMTP (email), Twilio (SMS) or an HMAC-signed webhook; without provider credentials messages go to an `outbox` provider (safe in dev).
6. **Stop conditions** — A pending customer follow-up is cancelled if the lead opted out (`/optout/<token>`, CASL one-click) or is `booked`/`lost`.
7. **Admin** — `/admin` (session-cookie auth) manages tenants, rate cards/presets, leads (status, notes, CSV export with formula-injection protection), follow-up templates, stats/funnel, and SaaS orders.
8. **Sell** — `/checkout` creates an `orders` row (plans, promo codes, TPS/TVQ) and optionally a Stripe session; `/api/public/stripe-webhook` confirms payment.

### Directory Layout
```
run.py                 CLI entry point (--host, --port, --db, --no-worker); starts server + FollowUpWorker
app/
  config.py            Env/.env loading, secret key, trusted proxies, allowed hosts, base-URL inference
  server.py            ThreadingHTTPServer + request handler: routing, headers, CSRF/origin checks, rate limits
  db.py                SQLite schema, indexes, queries, demo seeding
  pricing.py           Quote engine (ranges, tiers, add-ons, taxes)
  montreal.py          Zones, boroughs, surcharges
  quebec_fsas.py       422 Quebec FSA directory (G/H/J)
  presets.py           Per-industry presets + default bilingual follow-up templates
  followups.py         Template rendering, delivery, atomic claim, webhooks, background worker
  billing.py           Plans, promos, tax math, Stripe checkout + webhook signature verification
  security.py          PBKDF2, tokens, rate limiter, HMAC, SSRF-safe URL validation, CSV/HTML sanitizing
  static/              HTML/CSS/JS UI (landing, admin, checkout, simulator, widget.js, embed, order, quote-pdf, optout, logo.png)
tests/                 unittest suites (pricing, security/follow-ups, API integration, audit regressions)
marketing/assets/      Logo, demo videos (MP4) + posters, UI previews
Dockerfile, render.yaml, .env.example
```

### Setup & Configuration
Requires Python 3.12+ (stdlib only). `cp .env.example .env`, edit, then `python3 run.py [--host H] [--port P] [--db PATH] [--no-worker]`. Variables (environment overrides `.env`):

| Variable | Purpose | Default |
| :--- | :--- | :--- |
| `DEVISMTL_HOST` / `DEVISMTL_PORT` | Bind address | `127.0.0.1` / `8080` |
| `DEVISMTL_DB` | SQLite path | `data/devismtl.db` |
| `DEVISMTL_BASE_URL` | Public HTTPS URL for links; when set, header-derived URLs are ignored | inferred from `Host` |
| `DEVISMTL_SECRET_KEY` | Signing/HMAC secret; if unset a random key is generated and stored with `0600` permissions next to the DB | generated |
| `DEVISMTL_DEMO_MODE` | Demo login/seed shortcuts (**set `false` in production**) | `true` |
| `DEVISMTL_ADMIN_EMAIL` / `DEVISMTL_ADMIN_PASSWORD` | Initial admin seed; without a password outside demo mode no admin is created | empty |
| `DEVISMTL_TRUSTED_PROXIES` | Comma list of IPs/CIDRs allowed to set `X-Forwarded-For`/`-Proto` | `127.0.0.1,::1` |
| `DEVISMTL_ALLOWED_HOSTS` | Allowlist of acceptable `Host` values | empty |
| `SMTP_HOST/PORT/USER/PASS/FROM`, `RESEND_API_KEY` | Email delivery | empty (outbox) |
| `TWILIO_ACCOUNT_SID/AUTH_TOKEN/FROM` | SMS delivery | empty (outbox) |
| `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`, `STRIPE_PUBLIC_KEY` | Payments | empty (instant/demo checkout) |

Deploy: [`Dockerfile`](Dockerfile) or [`render.yaml`](render.yaml) (persistent disk at `/var/data`, health check `/api/public/health`).

### API Routes
**Public** (CORS `*`, rate limited): `GET /api/public/health`, `/plans`, `/postal-directory`; `POST /postal-check`, `/checkout`, `/checkout/preview`, `/stripe-webhook` (signature-verified); `GET /tenants/<slug>/config`; `POST /tenants/<slug>/calculate`, `/postal-check`, `/events`, `/leads`; `GET /quotes/<ref>/photos/<file>?token=` ; `GET|POST /optout/<token>`.

**Auth**: `POST /api/auth/login` (stricter rate limit), `POST /api/auth/logout`, `GET /api/auth/me`.

**Admin** (session cookie required; state-changing calls also pass the Origin/Referer check): `/api/admin/tenants` (+ `/<slug>`, `/apply-preset`, `/zone-scope`, `/leads`, `/leads/<id>`, `/leads.csv`, `/stats`, `/followups`, `/followups/run`, `/followup-templates`), `/api/admin/presets`, `/api/admin/orders` (+ `/<id>`).

**Pages**: `/`, `/simulator`, `/checkout`, `/admin`, `/demo-hosts`, `/embed/<slug>`, `/q/<slug>`, `/quote/<ref>?token=`, `/order/<num>?token=`, `/optout/<token>`, `/widget.js`.

### Database Schema (SQLite, WAL, foreign keys ON)
- `users`, `sessions` (token, expiry; cascade on user delete)
- `tenants` (slug, bilingual names, branding, webhook URL/secret, `config_json`)
- `leads` (quote snapshot, cents-based min/max totals, consent text/timestamp/IP hash, `optout_token` UNIQUE, status)
- `followups` (step, audience, channel, status `pending→processing→sent|failed|cancelled`, `scheduled_for`)
- `widget_events` (funnel analytics), `orders` (plan, taxes, Stripe ids, license key, `access_token` UNIQUE)

Indexes: `leads(tenant_id, status)`, `leads(tenant_id, id DESC)`, `followups(status, scheduled_for)`, `followups(tenant_id, lead_id)`, `followups(lead_id, status)`, `widget_events(tenant_id, event_type)`, `orders(payment_status)`, `orders(tenant_id)`, `users(LOWER(email))`, `sessions(user_id)`, `sessions(expires_at)`. UNIQUE columns (`optout_token`, `access_token`) are implicitly indexed. All SQL is parameterized.

### Follow-Up Processing
`process_due_followups` selects due `pending` rows in bounded batches (default 50). Each row is claimed with `UPDATE ... SET status='processing' WHERE id=? AND status='pending'` and committed *before* sending; only the caller whose update changes a row proceeds, so concurrent workers or manual `/followups/run` calls cannot double-send. Results (`sent`/`failed` + error) are committed per row. Webhooks are signed with HMAC-SHA256, validated against SSRF rules, never follow redirects, and log only the destination host.

### Security Controls
- **Auth**: PBKDF2-HMAC-SHA256 (200k iterations, per-password salt), random session tokens, HttpOnly cookies, login rate limiting.
- **CSRF**: state-changing admin requests with an `Origin`/`Referer` must match the `Host` or inferred base URL, else 403.
- **Proxy trust**: `X-Forwarded-For`/`-Proto` honored only from `DEVISMTL_TRUSTED_PROXIES`; `Host` checked against a safe pattern and optional allowlist.
- **Headers**: `nosniff`, `Referrer-Policy: no-referrer`, `Permissions-Policy`, HSTS on HTTPS, `frame-ancestors` (denied for admin/auth, open only for embed routes), CORS limited to widget/public API.
- **Input/Output**: body size caps (1 MiB JSON, photos bounded), strict photo validation, HTML escaping, hex-color validation, CSV formula neutralization, SSRF-safe webhook URL validation.
- **Privacy**: Law 25 consent audit trail, HMAC-anonymized IPs, CASL one-click opt-out, 1-click delete.
- **Payments**: Stripe signature with 300 s replay window; prices computed server-side.
- **Accessibility**: modals use ARIA dialog roles, close on Escape, and show `:focus-visible` outlines.

### Running Tests
```bash
python3 -m unittest discover -s tests -v
python3 -m compileall app tests
```
