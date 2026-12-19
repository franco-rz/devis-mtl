# DevisMTL — Technical Reference

This page is for developers and anyone deploying DevisMTL. For the plain-language overview, see the [main README](../README.md).

## Contents
- [Feature details](#feature-details)
- [Local run details](#local-run-details)
- [Embedding options](#embedding-options)
- [Run with Docker](#run-with-docker)
- [Main pages](#main-pages)
- [Architecture & production deployment](#architecture--production-deployment)
- [Production checklist (fail-closed startup)](#production-checklist-fail-closed-startup)
- [Public demo server ($0, Render free)](#public-demo-server-0-render-free)
- [$0 production: Oracle Cloud Always Free VM](#0-production-oracle-cloud-always-free-vm)
- [Backups (SQLite)](#backups-sqlite)
- [Reset an admin password](#reset-an-admin-password)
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
| `/admin` | 7-tab SaaS dashboard (demo mode only: seeded `admin@devismtl.ca` / `Montreal2026!` + 1-click demo login, read-only on a public demo; in production the admin comes from `DEVISMTL_ADMIN_EMAIL`/`DEVISMTL_ADMIN_PASSWORD`, which are required) |
| `/privacy`, `/confidentialite` | Privacy policy (Law 25), French first + English. **Template — have a lawyer review it and fill the bracketed placeholders before going live.** |
| `/terms`, `/conditions` | Terms of service, French first + English. **Template, same caveat.** |
| `/demo-hosts` | CSS isolation lab simulating aggressive WordPress, Wix, Shopify & Bootstrap themes |
| `/q/<slug>` | Standalone shareable quote page |
| `/quote/<ref>?token=...` | Printable client PDF quote with RBQ license & GST/QST split |
| `/order/<num>?token=...` | Official invoice & license activation page |

## Architecture & Production Deployment

- **Zero external runtime dependencies**: Python 3.12 stdlib HTTP server + SQLite (WAL mode) + vanilla HTML/CSS/JS + Shadow DOM.
- **Security**: PBKDF2-HMAC-SHA256 password hashing, HMAC-SHA256 signed session tokens & webhook payloads, Stripe `Stripe-Signature` replay protection (`300s` window), per-IP rate limiting, XSS-safe escaping, parameterized SQL.
- **One-Click Cloud Deploy**: Includes [`Dockerfile`](../Dockerfile), [`render.yaml`](../render.yaml) (with persistent `/var/data` SQLite disk & `/api/public/health` check), and [`.env.example`](../.env.example).

> **Before public production**: see the [production checklist](#production-checklist-fail-closed-startup). The server now refuses to start in production mode when anything on it is missing.

## Production checklist (fail-closed startup)

With `DEVISMTL_DEMO_MODE=false`, `python3 run.py` checks the configuration first and exits with code 2 and a list of every problem (nothing is served) unless all of these hold:

| Requirement | Why |
| :--- | :--- |
| `DEVISMTL_SECRET_KEY` set, ≥ 32 chars, not a placeholder from `.env.example` | Signs sessions/HMACs; a known key lets anyone forge them |
| `DEVISMTL_ADMIN_EMAIL` set; `DEVISMTL_ADMIN_PASSWORD` ≥ 12 chars, 3 of 4 character classes, not the demo password | Bootstrap admin is created from these on first start |
| No existing user still has the public demo password (`Montreal2026!`) | Catches a DB that started life in demo mode — fix with [`set-admin-password`](#reset-an-admin-password) |
| `DEVISMTL_BASE_URL` starts with `https://` | Quote, unsubscribe and payment links are built from it |
| `RESEND_API_KEY` or `SMTP_HOST`, plus `SMTP_FROM` | Otherwise quotes and follow-ups silently stay in the outbox |
| Twilio: all three `TWILIO_*` or none | Partial config fails at send time |
| `STRIPE_SECRET_KEY` ⇒ `STRIPE_WEBHOOK_SECRET`; no `sk_test_` key unless `DEVISMTL_ALLOW_STRIPE_TEST_KEYS=true` (staging) | Without the webhook secret paid orders are never marked paid |

In production mode the demo tenants, leads and orders are **not** seeded; only the admin account is created. In demo mode (the local default) a live Stripe key (`sk_live_`) is refused.

Example of the failure output:

```
[DevisMTL] Refusing to start: configuration is not safe.
  - DEVISMTL_SECRET_KEY is not set. Generate one with: python3 -c "import secrets; print(secrets.token_hex(32))"
  - DEVISMTL_ADMIN_EMAIL is not set.
  - DEVISMTL_ADMIN_PASSWORD is not set.
  ...
```

## Public demo server ($0, Render free)

`DEVISMTL_PUBLIC_DEMO=true` (requires `DEVISMTL_DEMO_MODE=true`) makes an instance safe to share with prospects:

- Demo data is wiped and re-seeded at every boot and every `DEVISMTL_DEMO_RESET_MINUTES` (default 60; `0` disables the timer). Uploaded photos are deleted too.
- The admin dashboard is **read-only**: anyone can sign in with the published demo credentials and look around, but every admin `POST/PUT/PATCH/DELETE` returns 403.
- No real email, SMS, webhook or payment is ever sent; everything goes to the outbox. Startup refuses to run if `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`, `RESEND_API_KEY`, `SMTP_HOST`, `TWILIO_ACCOUNT_SID` or `TWILIO_AUTH_TOKEN` is set.
- Because the admin password is public, anyone can read the leads other visitors submit. The widget shows a notice asking visitors not to enter real contact details.
- The public checkout still works in "instant activation" mode so visitors can try it; created tenants vanish at the next reset.

**Render free plan:** [`render-demo.yaml`](../render-demo.yaml) is a Blueprint for this (plan `free`, no disk — SQLite lives in the container and is lost on restart, which is fine because the demo resets anyway). Free services sleep after ~15 minutes without traffic and take ~30–60 s to wake on the next visit. To use it, create a new Blueprint in Render and point its *Blueprint file path* at `render-demo.yaml` (or create a Web Service by hand from the repo with *Instance type: Free*, runtime Docker, and the same env vars). After the first deploy set `DEVISMTL_BASE_URL` to the service URL (e.g. `https://devismtl-demo.onrender.com`). Keep [`render.yaml`](../render.yaml) (paid `starter` + persistent disk) for real customers.

Manual reset: `python3 -m app.manage reset-demo` (refuses unless both demo flags are on).

## $0 production: Oracle Cloud Always Free VM

If you don't want to pay for Render's disk yet, one Always Free VM is enough for the first customers. Steps (no code changes needed):

1. Create an **Always Free** VM (Ampere A1 Arm or the AMD micro shape; Ubuntu). Open ports 80 and 443 in the VCN security list **and** in the VM firewall (`iptables`/`ufw`). Note that Oracle can reclaim Always Free instances that stay almost idle for 7 days; a real production workload normally avoids that, but keep backups off the box.
2. Install Docker, then build and run with a named volume for the database:
   ```bash
   git clone https://github.com/franco-rz/devis-mtl.git && cd devis-mtl
   docker build -t devismtl .
   docker network create web
   docker volume create devismtl-data
   docker run -d --name devismtl --restart unless-stopped --network web \
     -v devismtl-data:/var/data -e DEVISMTL_DB=/var/data/devismtl.db \
     --env-file /etc/devismtl.env devismtl
   ```
   `/etc/devismtl.env` (mode `600`, owned by root) holds the production variables from the [checklist](#production-checklist-fail-closed-startup), with `DEVISMTL_DEMO_MODE=false` and `DEVISMTL_TRUSTED_PROXIES=172.16.0.0/12` (the Docker network the proxy comes from). Do not publish port 8080 on the host.
3. Put HTTPS in front with Caddy (automatic Let's Encrypt certificates); a free DuckDNS subdomain works if you have no domain yet:
   ```bash
   docker run -d --name caddy --restart unless-stopped --network web -p 80:80 -p 443:443 \
     -v caddy-data:/data caddy:2 caddy reverse-proxy --from app.example.ca --to devismtl:8080
   ```
4. Back up nightly and copy off the VM (Oracle Object Storage has an Always Free tier, or any `rclone` remote):
   ```cron
   15 3 * * * docker exec devismtl python3 -m app.manage backup --dest /var/data/backups --keep 14
   45 3 * * * docker cp devismtl:/var/data/backups /srv/devismtl-backups && rclone sync /srv/devismtl-backups remote:devismtl-backups
   ```
5. Update: `git pull && docker build -t devismtl . && docker rm -f devismtl` and re-run step 2's `docker run` (the volume keeps the data).

## Backups (SQLite)

`python3 -m app.manage backup [--db PATH] [--dest DIR] [--keep 14]` uses SQLite's online backup API, so it is safe while the app is running (WAL contents included). It runs `PRAGMA integrity_check` on the copy, writes `devismtl-YYYYMMDDTHHMMSSZ.db` with mode `600` (default `DIR` = `<db dir>/backups`) and keeps the newest `--keep` files.

- **Render (starter + disk):** open the service *Shell* and run `python3 -m app.manage backup`. Backups on the same disk protect against bad migrations or mistakes, not against losing the disk. Render also snapshots persistent disks automatically (check retention in the dashboard). For off-site copies, download a backup periodically (`render ssh` / `scp`, or a small job that uploads it to object storage).
- **Docker / VM:** see the cron lines in the Oracle section.
- **Restore:** stop the app, copy the backup over `DEVISMTL_DB` (delete any `-wal`/`-shm` files next to it), start the app.

## Reset an admin password

```bash
python3 -m app.manage set-admin-password admin@example.ca   # prompts; or pipe the password on stdin
```

It enforces the same strength rules as startup, creates the user if missing, and signs out that user's existing sessions. Changing `DEVISMTL_ADMIN_PASSWORD` later does **not** change an existing account; use this command instead.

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
  manage.py            Operator CLI: SQLite backup, admin password reset, public-demo reset
  security.py          PBKDF2, tokens, rate limiter, HMAC, SSRF-safe URL validation, CSV/HTML sanitizing
  static/              HTML/CSS/JS UI (landing, admin, checkout, simulator, widget.js, embed, order, quote-pdf, optout, logo.png)
scripts/build_site_data.py  Pre-computes the website playground's quotes with the real engine
site/                  Static product website (GitHub Pages); site/data/ is generated
tests/                 unittest suites (pricing, security/follow-ups, API integration, audit regressions, site data/assets)
marketing/assets/      Logo, demo videos (MP4) + posters, UI previews
Dockerfile, render.yaml (production), render-demo.yaml (free public demo), .env.example
```

## Setup & Configuration
Requires Python 3.12+ (stdlib only). `cp .env.example .env`, edit, then `python3 run.py [--host H] [--port P] [--db PATH] [--no-worker]`. Variables (environment overrides `.env`):

| Variable | Purpose | Default |
| :--- | :--- | :--- |
| `DEVISMTL_HOST` / `DEVISMTL_PORT` | Bind address | `127.0.0.1` / `8080` |
| `DEVISMTL_DB` | SQLite path | `data/devismtl.db` |
| `DEVISMTL_BASE_URL` | Public HTTPS URL for links; when set, header-derived URLs are ignored | inferred from `Host` |
| `DEVISMTL_SECRET_KEY` | Signing/HMAC secret; if unset a random key is generated and stored with `0600` permissions next to the DB | generated |
| `DEVISMTL_DEMO_MODE` | Demo login/seed shortcuts (**set `false` in production**; production then [fails closed](#production-checklist-fail-closed-startup)) | `true` |
| `DEVISMTL_PUBLIC_DEMO` | Shared demo server: read-only admin, periodic reset, no real sends/payments | `false` |
| `DEVISMTL_DEMO_RESET_MINUTES` | Public demo reset interval (`0` = only at boot) | `60` |
| `DEVISMTL_ADMIN_EMAIL` / `DEVISMTL_ADMIN_PASSWORD` | Bootstrap admin, created on first start; required and strength-checked in production | empty |
| `DEVISMTL_ALLOW_STRIPE_TEST_KEYS` | Allow `sk_test_` keys with demo mode off (staging only) | `false` |
| `DEVISMTL_TRUSTED_PROXIES` | Comma list of IPs/CIDRs allowed to set `X-Forwarded-For`/`-Proto` | `127.0.0.1,::1` |
| `DEVISMTL_ALLOWED_HOSTS` | Allowlist of acceptable `Host` values | empty |
| `SMTP_HOST/PORT/USER/PASS/FROM`, `RESEND_API_KEY` | Email delivery | empty (outbox) |
| `TWILIO_ACCOUNT_SID/AUTH_TOKEN/FROM` | SMS delivery | empty (outbox) |
| `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`, `STRIPE_PUBLIC_KEY` | Payments | empty (instant/demo checkout) |

Deploy: [`Dockerfile`](../Dockerfile), [`render.yaml`](../render.yaml) (production: persistent disk at `/var/data`, health check `/api/public/health`) or [`render-demo.yaml`](../render-demo.yaml) (public demo on the free plan).

## API Routes
**Public** (CORS `*`, rate limited): `GET /api/public/health`, `/plans`, `/postal-directory`; `POST /postal-check`, `/checkout`, `/checkout/preview`, `/stripe-webhook` (signature-verified); `GET /tenants/<slug>/config`; `POST /tenants/<slug>/calculate`, `/postal-check`, `/events`, `/leads`; `GET /quotes/<ref>/photos/<file>?token=` ; `GET|POST /optout/<token>`.

**Auth**: `POST /api/auth/login` (stricter rate limit), `POST /api/auth/logout`, `GET /api/auth/me`.

**Admin** (session cookie required; state-changing calls also pass the Origin/Referer check): `/api/admin/tenants` (+ `/<slug>`, `/apply-preset`, `/zone-scope`, `/leads`, `/leads/<id>`, `/leads.csv`, `/stats`, `/followups`, `/followups/run`, `/followup-templates`), `/api/admin/presets`, `/api/admin/orders` (+ `/<id>`).

**Pages**: `/`, `/privacy`, `/terms`, `/simulator`, `/checkout`, `/admin`, `/demo-hosts`, `/embed/<slug>`, `/q/<slug>`, `/quote/<ref>?token=`, `/order/<num>?token=`, `/optout/<token>`, `/widget.js`.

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
- **Headers**: `nosniff`, `Referrer-Policy: no-referrer`, `Permissions-Policy`, HSTS on HTTPS, a same-origin `Content-Security-Policy` on HTML pages (`'unsafe-inline'` scripts/styles still allowed until inline code is moved out), `Cross-Origin-Opener-Policy: same-origin` except embeds, `Cache-Control: no-store` on admin/auth/quote/order/opt-out/lead responses, `frame-ancestors` (denied for admin/auth, open only for embed routes), CORS limited to widget/public API.
- **Abuse limits**: every public `POST` is capped per IP (120/min); leads 25 per 10 min per IP and 5 per day per email or phone per tenant; checkout 10 per 10 min per IP; login 10 per 5 min. SMS go only to valid North American numbers (normalized to `+1…`, blocking international SMS pumping) and at most 50 customer SMS per tenant per 24 h. Limits are in memory (they reset on restart, single instance only).
- **Email transport**: SMTP on 587/25 requires STARTTLS (no plaintext fallback); port 465 uses implicit TLS. Both verify the server certificate and hostname. Send failures log only the exception type, not addresses.
- **Unsubscribe**: every customer email and SMS carries the lead's opt-out link; if a tenant's custom template leaves out `{{optout_url}}`, a localized unsubscribe line is appended.
- **Input/Output**: body size caps (1 MiB JSON, photos bounded), strict photo validation, HTML escaping, hex-color validation, CSV formula neutralization, SSRF-safe webhook URL validation.
- **Privacy**: Law 25 consent audit trail, HMAC-anonymized IPs, CASL one-click opt-out, 1-click delete.
- **Payments**: Stripe signature with 300 s replay window; prices computed server-side.
- **Accessibility**: modals use ARIA dialog roles, close on Escape, and show `:focus-visible` outlines.

## Running Tests
```bash
python3 -m unittest discover -s tests -v
python3 -m compileall app tests
```

All test suites live in [`tests/`](../tests/) (`test_montreal_pricing.py`, `test_security_followups.py`, `test_api_integration.py`, `test_audit_fixes.py`, `test_launch_readiness.py`, `test_site_data.py`, `test_site_assets.py`).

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
