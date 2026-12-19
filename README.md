<div align="center">
  <img src="marketing/assets/logo.png" alt="DevisMTL Logo" width="110" />
  <h1>DevisMTL</h1>
  <p>
    <strong>Instant quotes for Quebec service businesses.</strong><br/>
    <em>Des devis instantanés pour les entrepreneurs du Québec.</em>
  </p>
</div>

---

**DevisMTL helps Montreal and Quebec contractors (cleaners, movers, landscapers, snow removal and more) show customers a real price right on their own website.** A homeowner gets an instant quote with taxes in under a minute, and the contractor gets the lead plus automatic follow-ups.

Most local businesses still use a "Contact us" form and answer a day or two later. By then, the customer has often hired someone else. DevisMTL gives them their answer straight away.

## How it works

[![Watch the customer quote flow](marketing/assets/demo-widget-flow.jpg)](marketing/assets/demo-widget-flow.mp4)

*Click the picture to watch a homeowner get a quote (MP4 video).*

1. **The homeowner opens the quote button** on the contractor's website. It works in French and English.
2. **They pick a service**, like a deep clean or a small move, and answer a few quick questions about the job. They can add photos if they want.
3. **They enter their postal code.** DevisMTL knows the Montreal-area neighbourhoods and Quebec regions and adjusts the price for travel.
4. **They see an instant quote** (devis) with GST and QST already worked out, often with Good / Better / Best options to choose from.
5. **The contractor gets the lead** in their dashboard, with all the job details and a printable quote.
6. **Follow-ups go out automatically** by email or text message. They stop as soon as the customer books or asks not to be contacted.

[![Watch the contractor dashboard](marketing/assets/demo-admin-crm.jpg)](marketing/assets/demo-admin-crm.mp4)

*The contractor's side: leads, follow-ups and results in one dashboard (MP4 video).*

## What you get

- **A quote calculator on your website** that matches your look and works on phones.
- **Prices you control**: your services, your rates, your extras.
- **Quebec taxes done for you**: GST and QST shown clearly on every quote.
- **Travel pricing by postal code** across Montreal, Laval, the North and South Shores, Quebec City and more.
- **French first, English in one click.**
- **Customer photos and a printable quote** with your RBQ licence number.
- **Automatic follow-ups** by email and text, so no lead is forgotten.
- **A simple dashboard** to see your leads, update their status and export them to a spreadsheet.
- **A link and QR code** to put on your truck, door hangers or invoices.
- **Privacy built in**: customers give clear consent and can unsubscribe in one click, in line with Quebec's privacy and anti-spam rules.

Plans are listed on the app's pricing page (`/checkout`).

## Add it to your website

Paste one line into your site (WordPress, Wix, Squarespace, Shopify or plain HTML):

```html
<script src="https://your-domain.ca/widget.js" data-tenant="your-business" async></script>
```

A quote button appears on your pages. Other ways to embed it (inside a page section, an iframe or a direct link) are described in the [technical guide](docs/TECHNICAL.md#embedding-options).

## See more

| Home page | Contractor dashboard |
| :---: | :---: |
| ![Home page](marketing/assets/preview-landing.png) | ![Contractor dashboard](marketing/assets/preview-admin.png) |

There's also a [full tour video](marketing/assets/demo-platform-tour.mp4) of the home page and the live demo.

## Try it locally

You only need Python 3.12 or newer. There's nothing else to install.

```bash
python3 run.py
```

Then open **http://127.0.0.1:8080** in your browser.

It starts in **demo mode** with a few sample Montreal businesses. Emails, texts and payments are simulated, so you don't need any accounts or keys.

<details>
<summary>Prefer Docker? (optional)</summary>

```bash
docker build -t devismtl .
docker run --rm -p 8080:8080 \
  -e DEVISMTL_SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')" \
  devismtl
```

For saved data and production settings, see the [technical guide](docs/TECHNICAL.md#run-with-docker).
</details>

## For developers

Setup, configuration, deployment, the API, the database and security details are in **[docs/TECHNICAL.md](docs/TECHNICAL.md)**.

## Privacy and legal documents

Draft privacy policy, contractor terms, service-provider agreement and other compliance templates (French first) are in **[docs/legal/](docs/legal/README.md)**. They are drafts awaiting review by a Quebec lawyer, not legal advice.

## License

DevisMTL is open source under the [MIT License](LICENSE).
