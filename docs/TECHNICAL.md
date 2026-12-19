# DevisMTL — Technical Reference

This page is for developers and anyone deploying DevisMTL. For the plain-language overview, see the [main README](../README.md).

## Contents
- [Feature details](#feature-details)
- [Local run details](#local-run-details)
- [Embedding options](#embedding-options)
- [Run with Docker](#run-with-docker)
- [Main pages](#main-pages)
- [Architecture & production deployment](#architecture--production-deployment)
- [How it works end-to-end](#how-it-works-end-to-end)
- [Directory layout](#directory-layout)
- [Setup & configuration](#setup--configuration)
- [API routes](#api-routes)
- [Database schema](#database-schema-sqlite-wal-foreign-keys-on)
- [Follow-up processing](#follow-up-processing)
- [Security controls](#security-controls)
- [Running tests](#running-tests)
- [Screenshots](#screenshots)
- [Logo](#logo)
- [Product website](#product-website)

## Feature Details

- **Quote engine**: price ranges with a live pre-tax / + TPS (5%) + TVQ (9.975%) toggle.
- **Postal zones**: all 422 Quebec FSAs (`G`, `H`, `J`), with borough/regional travel surcharges (Montreal Island, Laval, South Shore, North Shore, Quebec City, Estrie, Outaouais).
- **Packages**: Good / Better / Best (`Essentiel` / `Recommandé` / `Premium`) cards and optional add-ons.
- **Photos & PDF**: job photos captured in the browser (resized client-side, validated server-side) and a printable PDF quote showing the RBQ license.
- **Follow-ups**: Email, SMS and HMAC-SHA256-signed webhooks (e.g. +5 min, +24 h, +72 h), stopped when the customer books or uses the CASL one-click unsubscribe.
- **Compliance**: Bill 96 (French-first with an instant EN switch), Law 25 (explicit consent, timestamped audit log, anonymized IP, one-click delete), CASL (LCAP).
- **Plans & checkout**: plan names, prices, the annual discount, the setup add-on and promo codes are defined in [`app/billing.py`](../app/billing.py) and shown on the app's `/checkout` page.

## Local Run Details

`python3 run.py` starts on `http://127.0.0.1:8080` and creates `data/devismtl.db` with 6 sample Montreal businesses and realistic leads/orders. It needs only Python 3.12+ (no `pip install`, no virtualenv). To customize settings, `cp .env.example .env` first. The defaults run in **demo mode** with simulated email/SMS/payments, so no third-party accounts are needed.

## Embedding Options

Option 1 is the one-line snippet shown in the README. The widget renders inside a Shadow DOM, so the host site's CSS cannot break it.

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

## Run with Docker
```bash
docker build -t devismtl .
docker run --rm -p 8080:8080 \
  -e DEVISMTL_SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')" \
  -v devismtl-data:/var/data -e DEVISMTL_DB=/var/data/devismtl.db \
  devismtl
```
The image runs as non-root UID 1001 and exposes a health check at `/api/public/health`. Add `--env-file .env` to pass the full configuration (Stripe/Twilio/Resend keys stay in your local `.env`, which is git-ignored — never commit real keys).

## Main Pages
| Route | Purpose |
| :--- | :--- |
| `/` | Bilingual landing page with live `widget.js` demo, ROI calculator, competitor matrix, annual/monthly toggle & FAQ |
| `/simulator` | Interactive SaaS sales simulator (Desktop/Tablet/Mobile preview, 422 QC FSA tester, live embed code generator) |
| `/checkout` | Self-serve CAD checkout (plans from `app/billing.py`, monthly/annual, optional setup add-on, promo codes, TPS/TVQ, Stripe) |
| `/admin` | 7-tab SaaS dashboard (demo mode only: seeded `admin@devismtl.ca` / `Montreal2026!` + 1-click demo login; outside demo mode no default admin exists unless `DEVISMTL_ADMIN_PASSWORD` is set) |
| `/demo-hosts` | CSS isolation lab simulating aggressive WordPress, Wix, Shopify & Bootstrap themes |
| `/q/<slug>` | Standalone shareable quote page |
| `/quote/<ref>?token=...` | Printable client PDF quote with RBQ license & GST/QST split |
| `/order/<num>?token=...` | Official invoice & license activation page |

## Architecture & Production Deployment

- **Zero external runtime dependencies**: Python 3.12 stdlib HTTP server + SQLite (WAL mode) + vanilla HTML/CSS/JS + Shadow DOM.
- **Security**: PBKDF2-HMAC-SHA256 password hashing, HMAC-SHA256 signed session tokens & webhook payloads, Stripe `Stripe-Signature` replay protection (`300s` window), per-IP rate limiting, XSS-safe escaping, parameterized SQL.
- **One-Click Cloud Deploy**: Includes [`Dockerfile`](../Dockerfile), [`render.yaml`](../render.yaml) (with persistent `/var/data` SQLite disk & `/api/public/health` check), and [`.env.example`](../.env.example).

> **Before public production**: Set `DEVISMTL_DEMO_MODE=false`, generate a strong `DEVISMTL_SECRET_KEY`, change `DEVISMTL_ADMIN_PASSWORD`, set `DEVISMTL_BASE_URL` to your HTTPS domain, and configure `STRIPE_SECRET_KEY` / `STRIPE_WEBHOOK_SECRET` + `RESEND_API_KEY` (or `SMTP_*`) + `TWILIO_*`.

## How It Works End-to-End
1. **Embed** — A business pastes one `<script src=".../widget.js" data-tenant="slug">` line (or iframe / `/q/<slug>` link / QR). `widget.js` renders the calculator inside a **Shadow DOM** so host-site CSS cannot break it.
2. **Configure** — The widget loads `GET /api/public/tenants/<slug>/config` (services, questions, add-ons, tiers, zones, branding, language).
3. **Price** — Each step calls `POST /api/public/tenants/<slug>/calculate`. `app/pricing.py` computes a min/max range from the service rate card, answers, add-ons and the Good/Better/Best tier; `app/montreal.py` + `app/quebec_fsas.py` map the postal code (first 3 chars, FSA) to a zone and travel surcharge; TPS 5% and TVQ 9.975% are computed server-side. The client never supplies prices.
4. **Capture** — `POST .../leads` stores the lead with Law 25 consent text, timestamp and an HMAC-anonymized IP, plus up to 3 photos (max 2 MiB each, validated server-side).
5. **Follow up** — On lead creation, `app/followups.py` renders merge-tag templates (`{{name}}` etc., delay in minutes, e.g. +5 min / +24 h / +72 h) into `followups` rows. A background `FollowUpWorker` thread delivers them via Resend/SMTP (email), Twilio (SMS) or an HMAC-signed webhook; without provider credentials messages go to an `outbox` provider (safe in dev).
6. **Stop conditions** — A pending customer follow-up is cancelled if the lead opted out (`/optout/<token>`, CASL one-click) or is `booked`/`lost`.
7. **Admin** — `/admin` (session-cookie auth) manages tenants, rate cards/presets, leads (status, notes, CSV export with formula-injection protection), follow-up templates, stats/funnel, and SaaS orders.
8. **Sell** — `/checkout` creates an `orders` row (plans, promo codes, TPS/TVQ) and optionally a Stripe session; `/api/public/stripe-webhook` confirms payment.

## Directory Layout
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
scripts/build_site_data.py  Pre-computes the website playground's quotes with the real engine
site/                  Static product website (GitHub Pages); site/data/ is generated
tests/                 unittest suites (pricing, security/follow-ups, API integration, audit regressions, site data/assets)
marketing/assets/      Logo, demo videos (MP4) + posters, UI previews
Dockerfile, render.yaml, .env.example
```

## Setup & Configuration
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

Deploy: [`Dockerfile`](../Dockerfile) or [`render.yaml`](../render.yaml) (persistent disk at `/var/data`, health check `/api/public/health`).

## API Routes
**Public** (CORS `*`, rate limited): `GET /api/public/health`, `/plans`, `/postal-directory`; `POST /postal-check`, `/checkout`, `/checkout/preview`, `/stripe-webhook` (signature-verified); `GET /tenants/<slug>/config`; `POST /tenants/<slug>/calculate`, `/postal-check`, `/events`, `/leads`; `GET /quotes/<ref>/photos/<file>?token=` ; `GET|POST /optout/<token>`.

**Auth**: `POST /api/auth/login` (stricter rate limit), `POST /api/auth/logout`, `GET /api/auth/me`.

**Admin** (session cookie required; state-changing calls also pass the Origin/Referer check): `/api/admin/tenants` (+ `/<slug>`, `/apply-preset`, `/zone-scope`, `/leads`, `/leads/<id>`, `/leads.csv`, `/stats`, `/followups`, `/followups/run`, `/followup-templates`), `/api/admin/presets`, `/api/admin/orders` (+ `/<id>`).

**Pages**: `/`, `/simulator`, `/checkout`, `/admin`, `/demo-hosts`, `/embed/<slug>`, `/q/<slug>`, `/quote/<ref>?token=`, `/order/<num>?token=`, `/optout/<token>`, `/widget.js`.

## Database Schema (SQLite, WAL, foreign keys ON)
- `users`, `sessions` (token, expiry; cascade on user delete)
- `tenants` (slug, bilingual names, branding, webhook URL/secret, `config_json`)
- `leads` (quote snapshot, cents-based min/max totals, consent text/timestamp/IP hash, `optout_token` UNIQUE, status)
- `followups` (step, audience, channel, status `pending→processing→sent|failed|cancelled`, `scheduled_for`)
- `widget_events` (funnel analytics), `orders` (plan, taxes, Stripe ids, license key, `access_token` UNIQUE)

Indexes: `leads(tenant_id, status)`, `leads(tenant_id, id DESC)`, `followups(status, scheduled_for)`, `followups(tenant_id, lead_id)`, `followups(lead_id, status)`, `widget_events(tenant_id, event_type)`, `orders(payment_status)`, `orders(tenant_id)`, `users(LOWER(email))`, `sessions(user_id)`, `sessions(expires_at)`. UNIQUE columns (`optout_token`, `access_token`) are implicitly indexed. All SQL is parameterized.

## Follow-Up Processing
`process_due_followups` selects due `pending` rows in bounded batches (default 50). Each row is claimed with `UPDATE ... SET status='processing' WHERE id=? AND status='pending'` and committed *before* sending; only the caller whose update changes a row proceeds, so concurrent workers or manual `/followups/run` calls cannot double-send. Results (`sent`/`failed` + error) are committed per row. Webhooks are signed with HMAC-SHA256, validated against SSRF rules, never follow redirects, and log only the destination host.

## Security Controls
- **Auth**: PBKDF2-HMAC-SHA256 (200k iterations, per-password salt), random session tokens, HttpOnly cookies, login rate limiting.
- **CSRF**: state-changing admin requests with an `Origin`/`Referer` must match the `Host` or inferred base URL, else 403.
- **Proxy trust**: `X-Forwarded-For`/`-Proto` honored only from `DEVISMTL_TRUSTED_PROXIES`; `Host` checked against a safe pattern and optional allowlist.
- **Headers**: `nosniff`, `Referrer-Policy: no-referrer`, `Permissions-Policy`, HSTS on HTTPS, `frame-ancestors` (denied for admin/auth, open only for embed routes), CORS limited to widget/public API.
- **Input/Output**: body size caps (1 MiB JSON, photos bounded), strict photo validation, HTML escaping, hex-color validation, CSV formula neutralization, SSRF-safe webhook URL validation.
- **Privacy**: Law 25 consent audit trail, HMAC-anonymized IPs, CASL one-click opt-out, 1-click delete.
- **Payments**: Stripe signature with 300 s replay window; prices computed server-side.
- **Accessibility**: modals use ARIA dialog roles, close on Escape, and show `:focus-visible` outlines.

## Running Tests
```bash
python3 -m unittest discover -s tests -v
python3 -m compileall app tests
```

All test suites live in [`tests/`](../tests/) (`test_montreal_pricing.py`, `test_security_followups.py`, `test_api_integration.py`, `test_audit_fixes.py`, `test_site_data.py`, `test_site_assets.py`).

## Screenshots

| Landing page | Live simulator |
| :---: | :---: |
| ![Landing page](../marketing/assets/preview-landing.png) | ![Simulator](../marketing/assets/preview-simulator.png) |
| **Self-serve checkout** | **Admin dashboard** |
| ![Checkout](../marketing/assets/preview-checkout.png) | ![Admin](../marketing/assets/preview-admin.png) |

Demo videos were recorded from the real running app (1920×1080, 30 fps, H.264 CRF 14). Full tour of the landing page, simulator and checkout: [demo-platform-tour.mp4](../marketing/assets/demo-platform-tour.mp4).

## Logo

The logo is [`marketing/assets/logo.png`](../marketing/assets/logo.png), shown at the top of the README. The app serves a copy from [`app/static/logo.png`](../app/static/logo.png) for the landing page, admin dashboard and quote/order pages. Other marketing creatives live in [`marketing/assets/`](../marketing/assets/).

## Product website

The French-first bilingual product website lives in [`site/`](../site/) and is published to <https://franco-rz.github.io/devis-mtl/> by [`.github/workflows/pages.yml`](../.github/workflows/pages.yml) on every push to `main` that touches `site/`, `app/`, `marketing/assets/` or the generator. It is plain HTML/CSS/JS with a strict Content-Security-Policy (no inline scripts, no third-party requests).

The "Try it" playground never computes prices in the browser. [`scripts/build_site_data.py`](../scripts/build_site_data.py) runs `app.pricing.calculate_quote` for every demo preset and service over a sample of options (select fields in full, number fields up to 5 values, no add-on or one add-on) and six sample postal codes, and writes `site/data/`. After changing the engine or presets, regenerate and commit:

```bash
python3 scripts/build_site_data.py          # rewrite site/data/
python3 scripts/build_site_data.py --check  # exit 1 if site/data/ is stale (the deploy runs this)
```

Set `LIVE_DEMO_URL` in [`site/js/config.js`](../site/js/config.js) to an `https://` address to show a "Live demo" button. The demo videos and their posters in `site/assets/` are symlinks into `marketing/assets/`; the Pages upload follows them, and the deploy fails if any is dangling.

## License

The source code is MIT-licensed (see [LICENSE](../LICENSE)), Copyright (c) 2026 Franco Reyes.

The commercial license keys that `billing.py` issues to customers are SaaS entitlement keys that unlock in-app features. They are not a source-code license and have nothing to do with the MIT license.
