# DevisMTL compliance review (December 2026)

> **Legal research, not legal advice; for review by a Quebec lawyer (membre du Barreau du Québec).**
> Reviewed: `origin/main` at 73b1f15. The `franco-rz/stage1-launch-readiness` branch had no pushed commits when this review was written (its `/privacy` and `/terms` pages are still in progress), so those pages are **pending** and were not reviewed. The texts in this folder are meant to feed them.

## Sources

| Short name | Official source |
| --- | --- |
| Law 25 / Private Sector Act (P-39.1) | https://www.legisquebec.gouv.qc.ca/fr/document/lc/P-39.1 |
| Incident Regulation (P-39.1, r. 3.1) | https://www.legisquebec.gouv.qc.ca/fr/document/rc/P-39.1,%20r.%203.1 |
| CAI privacy-policy guide | https://www.cai.gouv.qc.ca/uploads/pdfs/CAI_GU_POL_Confidentialite.pdf |
| CAI (guides, PIA, incident form) | https://www.cai.gouv.qc.ca |
| CASL (S.C. 2010, c. 23) | https://laws-lois.justice.gc.ca/eng/acts/E-1.6/ |
| CRTC Regulations (SOR/2012-36) | https://laws-lois.justice.gc.ca/eng/regulations/SOR-2012-36/ |
| GIC Regulations (SOR/2013-221) | https://laws-lois.justice.gc.ca/eng/regulations/SOR-2013-221/ |
| CRTC CASL FAQ / Policy 2012-548 | https://crtc.gc.ca/eng/com500/faq500.htm · https://crtc.gc.ca/eng/archive/2012/2012-548.htm |
| Charter of the French language (C-11) | https://www.legisquebec.gouv.qc.ca/fr/document/lc/C-11 |
| Language of commerce Regulation (C-11, r. 9) | https://www.legisquebec.gouv.qc.ca/fr/document/rc/C-11,%20r.%209 |
| OQLF | https://www.oqlf.gouv.qc.ca |
| Consumer Protection Act (P-40.1) | https://www.legisquebec.gouv.qc.ca/fr/document/lc/P-40.1 |
| Civil Code of Québec | https://www.legisquebec.gouv.qc.ca/fr/document/lc/CCQ-1991 |
| PIPEDA (S.C. 2000, c. 5) | https://laws-lois.justice.gc.ca/eng/acts/P-8.6/ |
| Quebec exemption order (SOR/2003-374) | https://laws-lois.justice.gc.ca/eng/regulations/SOR-2003-374/ |
| Breach Regulations (SOR/2018-64) | https://laws-lois.justice.gc.ca/eng/regulations/SOR-2018-64/ |
| OPC cross-border processing guidelines | https://www.priv.gc.ca/en/privacy-topics/airports-and-borders/gl_dab_090127/ |
| Competition Act (R.S.C. 1985, c. C-34) | https://laws-lois.justice.gc.ca/eng/acts/C-34/ |
| Legal Publicity of Enterprises Act (P-44.1) | https://www.legisquebec.gouv.qc.ca/fr/document/lc/P-44.1 |

## What the code does today (facts)

- **Collected** (`app/db.py`, `leads`): name, email, phone, postal code, borough, answers, add-ons, quote, notes, up to 3 photos (2 MB each, on disk under `uploads/<tenant>/`), consent flag, consent text, timestamp, truncated HMAC of the IP, opt-out token and status. `followups` stores the full rendered message bodies. `widget_events` stores a session ID and the page URL. `orders` stores contractor billing data, Stripe IDs and a "license key".
- **Consent:** one checkbox, **unticked by default** (good), required to submit (`server.py` returns 400 without it). Before this PR the widget did **not send** the text shown, so the server stored a generic fallback string as "proof".
- **Follow-ups:** an immediate email, a 24 h email, a 72 h email, an optional SMS, and an alert to the owner. Templates include the contractor's name, phone and an unsubscribe link; **no mailing address**. The sender address defaults to `DevisMTL <onboarding@resend.dev>`.
- **Opt-out:** the GET `/optout/<token>` link opts out immediately and cancels pending customer messages (meets CASL s. 11's 10-business-day limit). The same token also unlocks the quote page and photos.
- **Deletion:** an admin can delete a lead, which also deletes its photos. **There is no automatic retention or purge.**
- **Logging:** HTTP access logs are disabled; error logs avoid PII. Render's platform logs are outside the app.
- **Hosting:** Render, region `ohio` (USA); SQLite on a 1 GB disk. Resend, Twilio and Stripe are US-based processors.
- **Cookies:** one admin session cookie. No analytics or advertising cookies or trackers were found.
- **Checkout:** Stripe Checkout in `mode=payment`, which is a **one-time charge, not a subscription**. GST/QST lines are added. The page promises "Garantie 30 jours · Annulable en tout temps" with no terms behind it, and claims "Loi 96 & Loi 25". There is no checkbox to accept terms.
- **Marketing claims:** "Conforme Loi 25", "Law 25 compliant" (widget, landing), "Document généré conformément… Loi 25 et LCAP" (quote PDF).

## Findings

Risk level = likelihood × impact for a solo launch. H = fix before the first paying contractor.

### 1. Law 25 (Private Sector Act, P-39.1)

| # | Topic | Requirement | Status | Fix in this PR / next step | Risk |
| --- | --- | --- | --- | --- | --- |
| 1.1 | Privacy officer | Art. 3.1: the person with the highest authority is responsible by default; their title and contact details must be published on the website. | Missing | Named in `politique-confidentialite.md` §2 and the governance policy. Publish on `/confidentialite`. | H |
| 1.2 | Governance policy | Art. 3.2: adopt policies (roles, retention/destruction, complaints) and publish detailed information in clear, simple terms. | Missing | `politique-gouvernance.md` | H |
| 1.3 | Privacy notice and policy | Art. 8 (purposes, means, rights, possible communication outside Quebec, name of the third party collecting on someone's behalf); art. 8.2 (publish a privacy policy). The CAI guide sets out the structure. | Missing; the widget gave no notice | `politique-confidentialite.md`; new consent wording | H |
| 1.4 | Consent | Art. 14: consent must be manifest, free, enlightened, specific, requested for each purpose in clear terms. Art. 9: a business cannot refuse service because someone declines to give information that is not necessary. | Partial: unticked box (good), but bundled with optional reminders and the wording was vague | Wording improved; splitting necessary vs optional is recommended (`consentement-widget.md` §3) | M |
| 1.5 | Transfer outside Quebec | Art. 17: before communicating or entrusting PI outside Quebec, do a PIA (sensitivity, purpose, protections, legal regime there) and have a written agreement. | No PIA done. Hosting, email and SMS are all in the US. | Each contractor (the responsible business) must do a PIA; DevisMTL must provide a PIA summary (DPA §5). **DevisMTL must also do its own PIA for contractor data.** | H |
| 1.6 | Service-provider contract | Art. 18.3: a business may give PI to a mandataire without consent only under a written contract with protective measures, use only for the mandate, no retention after it ends, notice of breaches, and inspection rights. | No contract | `entente-mandataire.md` (Schedule A to the terms) | H |
| 1.7 | Incidents | Arts. 3.5–3.8 and Regulation P-39.1, r. 3.1: assess the risk of serious injury, notify the CAI and the people concerned, keep a register of **all** incidents (5 years). Penalties: art. 90.1 ff (administrative, up to $10M or 2% of turnover) and art. 91 (penal, up to $25M or 4%). | Missing | `registre-incidents.md` + `.csv`; procedure in the governance policy §4 | M |
| 1.8 | Retention and destruction | Art. 23: destroy or anonymize once the purposes are achieved. | **No automatic purge**; `followups` keeps full message bodies forever | Schedule proposed in policy §7. **Code needed** (purge job) before the policy can promise it. | M |
| 1.9 | Profiling, location, cookies | Art. 8.1 (identification, location or profiling technology must be disclosed and off by default); art. 9.1 (highest privacy settings by default). | Not triggered: only a necessary session cookie and anonymous widget events | Disclosed in the policy §3.3. No cookie banner needed today; revisit if analytics are added. | L |
| 1.10 | Rights requests | Arts. 27 (access, portability), 28 (rectification), 28.1 (de-indexation), 32 (30-day reply). | No process | Governance policy §5 | M |
| 1.11 | Over-broad claims | "Conforme Loi 25" in the widget, landing page and PDF | Unverifiable compliance claim | Removed from the widget strip. **Landing, checkout and PDF still contain such claims** (Competition Act s. 74.01; CPA s. 219). | M |
| 1.12 | Bearer link | The opt-out token also grants access to the quote and photos | A forwarded email exposes photos | Security note: separate the tokens later (art. 10, security measures) | L |

### 2. CASL (Canada's Anti-Spam Legislation)

| # | Topic | Requirement | Status | Fix | Risk |
| --- | --- | --- | --- | --- | --- |
| 2.1 | Is consent needed? | s. 6(6)(a): a message that **only** gives a quote or estimate the person asked for is exempt from consent, but **not** from the form and unsubscribe rules. The 24 h and 72 h reminders ("availability is filling up, book now") encourage a purchase, so they are commercial electronic messages. Implied consent arises from an inquiry made in the past 6 months (s. 10(9)(a), 10(10)(d)). Express consent requires a statement of purposes and who is asking (s. 10(1); SOR/2012-36 s. 4). | The unticked checkbox gives express consent | Wording now names the contractor and DevisMTL. Keep reminders within 6 months anyway. | L |
| 2.2 | Identification | s. 6(2)(a)–(b) + SOR/2012-36 s. 2: name of the sender **and of the person on whose behalf** the message is sent, a **mailing address**, and a phone number, email or web address. | **No mailing address** in any template; DevisMTL is not identified | Footer in `consentement-widget.md` §4. **Code needed:** an address field on the tenant. | **H** |
| 2.3 | Who is the "sender"? | The contractor is the person on whose behalf the message is sent. DevisMTL writes the default templates and runs the scheduling. CRTC Policy 2012-548 says intermediaries with no role in content or in choosing recipients need not be identified; DevisMTL arguably does have a role in content. | Unclear | Identify both (safest); lawyer question | M |
| 2.4 | Unsubscribe | s. 6(2)(c), s. 11: a free, easy mechanism that works for at least 60 days and takes effect within 10 business days. | Met (one-click, immediate) | Keep it. Make sure the SMS also honours STOP/ARRET (Twilio). | L |
| 2.5 | SMS | SOR/2012-36 s. 3: if the identification does not fit, it can be put behind a link that is readily accessible at no cost. | "Stop: link" only | The opt-out page must show the identification (`consentement-widget.md` §5) | M |
| 2.6 | Proof | The sender must prove consent (s. 13). Penalties up to $10M per violation (s. 20). | **The stored consent text was not what the person saw** | **Fixed in this PR**: the widget sends the exact text; the server stores it (capped at 2000 chars); regression tests added. | H → fixed |

### 3. Charter of the French language / Bill 96

| # | Requirement | Status | Fix | Risk |
| --- | --- | --- | --- | --- |
| 3.1 | Art. 55: the French version of a contract of adhesion and related documents must be given **before** the parties can choose to be bound by another language (in force since 1 June 2023). Language of commerce Regulation, s. 27.3 deals with contracts concluded by technological means. | No terms exist yet. Checkout defaults to French (good). | `conditions-service.md` is French first with a language clause. The checkout should show the French terms with a French acceptance checkbox. | H |
| 3.2 | Art. 52: catalogues, brochures and similar commercial publications, which the OQLF applies to websites, must be in French; other languages no more prominent. | The site and widget are French by default with an EN toggle | OK. Keep French first on `/confidentialite` and `/conditions`. | L |
| 3.3 | Art. 57: invoices, receipts and order forms in French. | Invoice page is bilingual (FR default) | OK; confirm the Stripe receipt language is set to French | L |

### 4. Consumer Protection Act (P-40.1)

| # | Point | Analysis | Risk |
| --- | --- | --- | --- |
| 4.1 | Contractor subscriptions | s. 1(e): a "consumer" is a natural person, **except a merchant who obtains goods or services for the purposes of their business**. Contractors subscribe for their business, so the CPA should not apply. A sole-proprietor contractor is still a merchant. Add a business-use declaration (done in terms §1). | L |
| 4.2 | Homeowner quote display: taxes | s. 224(c) and its second paragraph: the advertised price must include everything the consumer must pay **except GST and QST**. The widget shows before tax, GST, QST and total; good. Any add-on fees (travel, surcharges) must be inside the range. | L |
| 4.3 | Binding or estimate? | ss. 41–42: statements in advertising and by representatives bind the merchant. s. 219: no false or misleading representation. s. 228: no failure to mention an important fact. The CPA's detailed written-estimate rules (e.g. ss. 168 ff.) cover specific repairs, not these trades in general. The widget and PDF call it an estimate ("le tarif final peut être confirmé après inspection"), but the 72 h email says "est toujours valide", which implies a firm offer. | Reword (`consentement-widget.md` §4). Contractor carries the CPA duty; the terms §5.1 assign it. | M |
| 4.4 | Distance contracts | ss. 54.1 ff. apply if a contract is **concluded** online. The widget only produces an estimate; booking happens on the contractor's own link. Keep it that way, or the contractor must meet the s. 54.4 disclosures. | L |

### 5. PIPEDA

PIPEDA applies to the commercial collection, use and disclosure of PI when it crosses provincial or national borders (s. 4), while the Quebec Act governs within Quebec (SOR/2003-374 exemption). Sending Quebec homeowners' data to US servers is an international flow. The OPC treats a transfer for processing as a **use**, not a disclosure, and requires comparable protection by contract plus openness (Principle 4.1.3; OPC 2009 cross-border guidelines). It also requires breach reports to the OPC for a "real risk of significant harm" (s. 10.1) and a breach record kept for 24 months (SOR/2018-64, s. 6). The 5-year Quebec register covers this. **Risk: L–M**; the same fixes as Law 25 cover it, and the privacy policy discloses US processing.

### 6. Civil Code: contract of adhesion, abusive clauses, liability

- Art. 1379: the terms are a contract of adhesion. Art. 1435: an **external clause** (terms reached by a link) is null in an adhesion contract unless it was **expressly brought to the adhering party's attention** at formation. So checkout needs a checkbox: "J'ai lu et j'accepte les Conditions et l'Entente de mandataire". Art. 1436: illegible or incomprehensible clauses are null if they harm the adhering party. Art. 1437: abusive clauses are null or reducible.
- Art. 1474: liability **cannot** be excluded or limited for material injury caused by intentional or gross fault, nor for bodily or moral injury. The draft cap (12 months of fees) carves these out.
- US-style "AS IS" warranty disclaimers fit poorly: SaaS is a **contract for services** (arts. 2098, 2100: prudence and diligence). The draft uses an "obligation of means" instead.
- Arts. 2125 and 2129: the client may unilaterally resiliate a service contract and pays only for services rendered. "Non-refundable annual" clauses are therefore risky. The draft cancels at the end of the period; the lawyer should confirm whether a pro-rata refund is owed for the annual plan.
- **Risk: M** until terms with an acceptance checkbox exist.

### 7. Payment and subscription

| # | Finding | Risk |
| --- | --- | --- |
| 7.1 | Stripe is in `mode=payment` (one-time), yet the product is sold as "monthly". **Nothing renews**, and the terms must match reality. Either switch to Stripe Billing subscriptions with renewal disclosures and reminder emails, or present it as a prepaid period (terms §4 Option A/B). Card-network rules, which Stripe enforces, require clear disclosure of recurring charges. | M |
| 7.2 | "Garantie 30 jours · Annulable en tout temps" has no written conditions. A guarantee that is not honoured as advertised is misleading (Competition Act s. 74.01(1)(a); CPA s. 219 if a consumer were involved). Terms §4 defines it. | M |
| 7.3 | **GST/QST are charged at checkout.** Only a registrant may collect GST/HST and QST. A small supplier (≤ $30,000 of taxable sales over four consecutive quarters) need not register but then must **not** charge tax. If Franco is not yet registered, remove the tax lines or register voluntarily first; registered numbers must appear on invoices. Sources: CRA https://www.canada.ca/en/revenue-agency/services/tax/businesses/topics/gst-hst-businesses/gst-hst-registration.html and Revenu Québec https://www.revenuquebec.ca/en/businesses/consumption-taxes/gsthst-and-qst/. Confirm with an accountant. | **H** |
| 7.4 | Using a business name ("DevisMTL") other than one's own legal name requires registration with the Registraire des entreprises under the Legal Publicity of Enterprises Act (P-44.1; exact article not verified here, to confirm) before operating under it. The NEQ is pending. | H (admin) |
| 7.5 | Annual −20% and promo codes are fine if the terms say whether promos recur at renewal. | L |

### 8. MIT license vs commercial SaaS terms

There is no legal conflict. The MIT license grants rights over the **source code**, while the SaaS terms govern access to the **hosted service** and the data. Three points to handle:

1. The checkout and orders call the access token a "licence commerciale" or "clé de licence", which suggests a proprietary licence. The terms (§7) say plainly that it is only an access key.
2. Anyone may lawfully copy the code and run a competing service. That is a business choice, not a legal defect. The name "DevisMTL" is not licensed under MIT; consider a trademark search.
3. The MIT notice must stay in copies of the code. Check that bundled data (e.g. `quebec_fsas.py`) is free to redistribute.

**Risk: L.**

## Remaining code work (not in this PR, to keep it text-only)

1. Add a `business_address` field to tenants and the CASL footer to every template (2.2).
2. Split the necessary notice from the optional reminders checkbox (1.4).
3. Add a retention purge job (1.8) **before** publishing the retention schedule.
4. Add a terms-acceptance checkbox at checkout and store the version and timestamp (6, 3.1).
5. Either switch Stripe to subscriptions or relabel as prepaid periods (7.1); remove the tax lines until GST/QST registration (7.3).
6. Remove the remaining "Conforme Loi 25 / LCAP" claims from the landing page, checkout and quote PDF (1.11).
7. Use separate tokens for opt-out and for quote/photo access (1.12).
