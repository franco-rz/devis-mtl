(() => {
  'use strict';

  const CURRENT_SCRIPT = document.currentScript || null;
  const DEFAULT_PRIMARY = '#0f766e';
  const DEFAULT_ACCENT = '#14b8a6';

  const I18N = {
    fr: {
      steps: ['Service', 'Détails', 'Secteur', 'Coordonnées'],
      loadingConfig: 'Chargement du calculateur...',
      loadErrorTitle: 'Impossible de charger le calculateur',
      loadErrorBody: 'Veuillez réessayer dans un instant.',
      retry: 'Réessayer',
      defaultLauncher: 'Soumission gratuite',
      defaultHeadline: 'Estimation instantanée en ligne',
      estimateLabel: 'Estimation',
      beforeTax: 'avant taxes',
      withTax: 'taxes incl. (TTC)',
      taxToggleShow: '+ TPS/TVQ',
      taxToggleHide: 'Avant taxes',
      launcherTeaser: '45 sec · Prix instantané',
      privacyNote: '🔒 Confidentiel · Sans engagement · Conforme Loi 25',
      calculating: 'Calcul...',
      lockedEstimate: 'Soumission détaillée à l’étape 4',
      step1Title: 'Quel service recherchez-vous ?',
      step1Subtitle: 'Sélectionnez une catégorie pour personnaliser votre estimation.',
      fromPrice: 'À partir de',
      step2Title: 'Précisez votre besoin',
      step2Subtitle: 'Ajustez les options pour affiner le tarif estimé.',
      addonsTitle: 'Options complémentaires',
      noFieldsHint: 'Ce service ne requiert aucun détail supplémentaire.',
      step3Title: 'Code postal & échéancier',
      step3Subtitle: 'Vérifiez la couverture (Montréal, Laval, Rive-Sud, Rive-Nord & Québec) et votre disponibilité.',
      postalLabel: 'Code postal (Québec)',
      postalPlaceholder: 'H2Y 1C6 · H7V 2B4 · J4W 1A1 · G1R 4P5',
      postalChecking: 'Vérification du secteur...',
      postalInvalid: 'Veuillez entrer un code postal canadien valide (ex. H2Y 1C6).',
      postalServiced: 'Zone desservie',
      postalUnserviced: 'Hors zone standard — nous confirmerons la disponibilité',
      postalSurcharge: 'Frais de déplacement',
      timeframeLabel: 'Échéancier souhaité',
      timeframes: {
        urgent: { label: 'Urgent (24–48 h)', desc: 'Intervention prioritaire' },
        this_week: { label: 'Cette semaine', desc: 'Sous quelques jours' },
        this_month: { label: 'Ce mois-ci', desc: 'Planification flexible' },
        flexible: { label: 'Flexible', desc: 'Selon vos disponibilités' }
      },
      step4Title: 'Recevez votre soumission',
      step4Subtitle: 'Entrez vos coordonnées pour débloquer votre estimation complète.',
      nameLabel: 'Nom complet',
      namePlaceholder: 'Marie-Claude Tremblay',
      emailLabel: 'Courriel',
      emailPlaceholder: 'marie@exemple.ca',
      phoneLabel: 'Téléphone',
      phonePlaceholder: '(514) 555-0199',
      notesLabel: 'Notes ou précisions (optionnel)',
      notesPlaceholder: 'Code d’accès, étage, stationnement, préférences...',
      defaultConsent: 'J’accepte de recevoir ma soumission et des suivis connexes conformément à la Loi 25 et à la LCAP. Désabonnement possible en tout temps.',
      consentRequired: 'Veuillez accepter le consentement Loi 25 / LCAP pour continuer.',
      privacyLink: 'Politique de confidentialité',
      termsLink: 'Conditions',
      publicDemoNotice: 'Démo publique : n’entrez pas vos vraies coordonnées. Les demandes sont visibles par tous les visiteurs et effacées chaque heure.',
      nameRequired: 'Veuillez indiquer votre nom complet.',
      emailInvalid: 'Veuillez entrer une adresse courriel valide.',
      phoneRequired: 'Veuillez entrer un numéro de téléphone valide.',
      serviceRequired: 'Veuillez sélectionner un service.',
      postalRequired: 'Veuillez entrer un code postal valide (ex. H2Y 1C6).',
      back: 'Retour',
      next: 'Continuer',
      submit: 'Obtenir ma soumission',
      submitting: 'Envoi en cours...',
      submitError: 'Une erreur est survenue lors de l’envoi. Veuillez vérifier vos informations.',
      confirmedTitle: 'Soumission confirmée !',
      confirmedSubtitle: 'Votre demande a bien été enregistrée.',
      referenceLabel: 'Référence',
      subtotalLabel: 'Sous-total estimé (avant taxes)',
      tpsLabel: 'TPS (5 %)',
      tvqLabel: 'TVQ (9,975 %)',
      totalTtcLabel: 'Total estimé (TTC)',
      taxExemptNote: 'Taxes non applicables',
      emailSentPrefix: 'Un courriel de confirmation a été envoyé à',
      callNow: 'Appeler',
      bookNow: 'Réserver maintenant',
      newQuote: 'Nouvelle soumission',
      closeModal: 'Fermer',
      lineItemsTitle: 'Détail de l’estimation',
      poweredBy: 'Propulsé par DevisMTL',
      insuredBadge: 'Assuré · Québec',
      tiersTitle: 'Choisissez votre forfait',
      tiersSubtitle: 'Comparez nos options pour ajuster votre soumission.',
      photosLabel: 'Photos du projet (optionnel, max 3)',
      photosDropHint: 'Glissez vos photos ici ou cliquez pour ajouter',
      photosSubHint: 'Caméra mobile ou galerie · Redimensionnement automatique',
      photosButton: 'Ajouter des photos',
      photosProcessing: 'Optimisation des photos...',
      photosCountConfirm: 'photo(s) jointe(s)',
      packageLabel: 'Forfait',
      viewPdfQuote: 'Voir / Télécharger la soumission PDF',
      removePhoto: 'Retirer la photo',
      tierNames: {
        essential: 'Essentiel',
        recommended: 'Recommandé',
        premium: 'Premium'
      }
    },
    en: {
      steps: ['Service', 'Details', 'Area', 'Contact'],
      loadingConfig: 'Loading quote calculator...',
      loadErrorTitle: 'Unable to load calculator',
      loadErrorBody: 'Please try again in a moment.',
      retry: 'Retry',
      defaultLauncher: 'Free Quote',
      defaultHeadline: 'Instant online estimate',
      estimateLabel: 'Estimate',
      beforeTax: 'before tax',
      withTax: 'incl. GST/QST',
      taxToggleShow: '+ GST/QST',
      taxToggleHide: 'Pre-tax',
      launcherTeaser: '45 sec · Instant quote',
      privacyNote: '🔒 Private · No obligation · Law 25 compliant',
      calculating: 'Calculating...',
      lockedEstimate: 'Full quote unlocked at step 4',
      step1Title: 'Which service are you looking for?',
      step1Subtitle: 'Choose a service to customize your instant estimate.',
      fromPrice: 'Starting at',
      step2Title: 'Customize your details',
      step2Subtitle: 'Adjust the options below to refine your estimated price.',
      addonsTitle: 'Optional add-ons',
      noFieldsHint: 'No additional configuration needed for this service.',
      step3Title: 'Postal code & timing',
      step3Subtitle: 'Check Quebec coverage (Montreal, Laval, South Shore, North Shore & province-wide) and timeframe.',
      postalLabel: 'Postal code (Quebec)',
      postalPlaceholder: 'H2Y 1C6 · H7V 2B4 · J4W 1A1 · G1R 4P5',
      postalChecking: 'Checking service area...',
      postalInvalid: 'Please enter a valid Canadian postal code (e.g. H2Y 1C6).',
      postalServiced: 'Serviced area',
      postalUnserviced: 'Outside standard area — we will confirm availability',
      postalSurcharge: 'Travel fee',
      timeframeLabel: 'Preferred timeframe',
      timeframes: {
        urgent: { label: 'Urgent (24–48h)', desc: 'Priority scheduling' },
        this_week: { label: 'This week', desc: 'Within a few days' },
        this_month: { label: 'This month', desc: 'Standard scheduling' },
        flexible: { label: 'Flexible', desc: 'Best availability' }
      },
      step4Title: 'Get your instant quote',
      step4Subtitle: 'Enter your contact details to view your complete breakdown.',
      nameLabel: 'Full name',
      namePlaceholder: 'Alex Tremblay',
      emailLabel: 'Email',
      emailPlaceholder: 'alex@example.ca',
      phoneLabel: 'Phone',
      phonePlaceholder: '(514) 555-0199',
      notesLabel: 'Notes or special requests (optional)',
      notesPlaceholder: 'Buzz code, floor, parking, preferences...',
      defaultConsent: 'I agree to receive my quote and related follow-ups in compliance with Law 25 and CASL. You can unsubscribe at any time.',
      consentRequired: 'Please accept the Law 25 / CASL consent checkbox to continue.',
      privacyLink: 'Privacy policy',
      termsLink: 'Terms',
      publicDemoNotice: 'Public demo: do not enter your real contact details. Requests are visible to every visitor and erased every hour.',
      nameRequired: 'Please enter your full name.',
      emailInvalid: 'Please enter a valid email address.',
      phoneRequired: 'Please enter a valid phone number.',
      serviceRequired: 'Please select a service.',
      postalRequired: 'Please enter a valid postal code (e.g. H2Y 1C6).',
      back: 'Back',
      next: 'Continue',
      submit: 'Get my instant quote',
      submitting: 'Submitting...',
      submitError: 'Unable to submit your request. Please check your details and try again.',
      confirmedTitle: 'Quote confirmed!',
      confirmedSubtitle: 'Your request has been received.',
      referenceLabel: 'Reference',
      subtotalLabel: 'Estimated subtotal (before tax)',
      tpsLabel: 'GST / TPS (5%)',
      tvqLabel: 'QST / TVQ (9.975%)',
      totalTtcLabel: 'Estimated total (incl. taxes)',
      taxExemptNote: 'Taxes not applicable',
      emailSentPrefix: 'A confirmation email has been sent to',
      callNow: 'Call',
      bookNow: 'Book now',
      newQuote: 'Start new quote',
      closeModal: 'Close',
      lineItemsTitle: 'Estimate breakdown',
      poweredBy: 'Powered by DevisMTL',
      insuredBadge: 'Insured · Quebec',
      tiersTitle: 'Choose your package',
      tiersSubtitle: 'Compare service levels and live pricing.',
      photosLabel: 'Project photos (optional, max 3)',
      photosDropHint: 'Drag photos here or click to upload',
      photosSubHint: 'Mobile camera or gallery · Auto-resized',
      photosButton: 'Add photos',
      photosProcessing: 'Optimizing photos...',
      photosCountConfirm: 'photo(s) attached',
      packageLabel: 'Package',
      viewPdfQuote: 'View / Print PDF Quote',
      removePhoto: 'Remove photo',
      tierNames: {
        essential: 'Essential',
        recommended: 'Recommended',
        premium: 'Premium'
      }
    }
  };

  function cssEscape(str) {
    if (typeof CSS !== 'undefined' && typeof CSS.escape === 'function') {
      return CSS.escape(String(str));
    }
    return String(str).replace(/[^a-zA-Z0-9_-]/g, '\\$&');
  }

  function escapeHtml(value) {
    if (value === null || value === undefined) return '';
    return String(value)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function sanitizeColor(color, fallback) {
    if (typeof color !== 'string') return fallback;
    const trimmed = color.trim();
    if (/^#[0-9a-fA-F]{3,8}$/.test(trimmed)) return trimmed;
    if (/^rgba?\(\s*\d+\s*,\s*\d+\s*,\s*\d+(?:\s*,\s*[\d.]+)?\s*\)$/i.test(trimmed)) return trimmed;
    return fallback;
  }

  function sanitizeUrl(url) {
    if (typeof url !== 'string' || !url.trim()) return '';
    try {
      const parsed = new URL(url.trim(), window.location.origin);
      if (parsed.protocol === 'http:' || parsed.protocol === 'https:') {
        return parsed.href;
      }
    } catch (_err) {
      return '';
    }
    return '';
  }

  function sanitizeTel(phone) {
    if (typeof phone !== 'string') return '';
    const cleaned = phone.replace(/[^0-9+]/g, '');
    return cleaned.length >= 7 ? cleaned : '';
  }

  function parseHexRgb(hex) {
    if (typeof hex !== 'string') return null;
    const clean = hex.trim().replace('#', '');
    if (clean.length === 3) {
      return [
        parseInt(clean[0] + clean[0], 16),
        parseInt(clean[1] + clean[1], 16),
        parseInt(clean[2] + clean[2], 16)
      ];
    }
    if (clean.length >= 6) {
      const r = parseInt(clean.slice(0, 2), 16);
      const g = parseInt(clean.slice(2, 4), 16);
      const b = parseInt(clean.slice(4, 6), 16);
      if (!Number.isNaN(r) && !Number.isNaN(g) && !Number.isNaN(b)) return [r, g, b];
    }
    return null;
  }

  function getContrastText(hexColor) {
    const rgb = parseHexRgb(hexColor);
    if (!rgb) return '#ffffff';
    const [r, g, b] = rgb.map((v) => {
      const c = v / 255;
      return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
    });
    const luminance = 0.2126 * r + 0.7152 * g + 0.0722 * b;
    return luminance > 0.45 ? '#0f172a' : '#ffffff';
  }

  function rgbaFromHex(hexColor, alpha, fallback) {
    const rgb = parseHexRgb(hexColor);
    if (!rgb) return fallback;
    return `rgba(${rgb[0]}, ${rgb[1]}, ${rgb[2]}, ${alpha})`;
  }

  function getLuminousHex(primaryHex, accentHex) {
    const candidates = [accentHex, primaryHex];
    for (const hex of candidates) {
      const rgb = parseHexRgb(hex);
      if (!rgb) continue;
      const lum = (0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]) / 255;
      if (lum >= 0.35) return hex;
    }
    const baseRgb = parseHexRgb(primaryHex) || [20, 184, 166];
    const mixed = baseRgb.map((c) => Math.round(c + (255 - c) * 0.48));
    return `rgb(${mixed[0]}, ${mixed[1]}, ${mixed[2]})`;
  }

  function getRadiusTokens(radiusName) {
    if (radiusName === 'sharp') {
      return { base: '4px', card: '4px', md: '4px', sm: '4px' };
    }
    if (radiusName === 'soft') {
      return { base: '20px', card: '20px', md: '14px', sm: '10px' };
    }
    return { base: '12px', card: '16px', md: '10px', sm: '8px' };
  }

  function generateSessionId() {
    if (typeof crypto !== 'undefined' && typeof crypto.randomUUID === 'function') {
      return crypto.randomUUID();
    }
    return `dmtl_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 10)}`;
  }

  function resolveSourceChannel(mode, explicitChannel) {
    if (explicitChannel) return String(explicitChannel);
    const pathname = (window.location && window.location.pathname) || '';
    if (/^\/q\//i.test(pathname)) return 'direct_link';
    if (/^\/embed\//i.test(pathname)) return 'iframe';
    try {
      if (window.self !== window.top) return 'iframe';
    } catch (_err) {
      return 'iframe';
    }
    return mode === 'floating' ? 'floating' : 'inline';
  }

  function formatMoney(cents, lang) {
    const amount = (Number(cents) || 0) / 100;
    const hasDecimals = Math.abs(Math.round(Number(cents) || 0) % 100) !== 0;
    if (lang === 'fr') {
      const formatted = amount.toLocaleString('fr-CA', {
        minimumFractionDigits: hasDecimals ? 2 : 0,
        maximumFractionDigits: hasDecimals ? 2 : 0
      });
      return `${formatted} $`;
    }
    const formatted = amount.toLocaleString('en-CA', {
      minimumFractionDigits: hasDecimals ? 2 : 0,
      maximumFractionDigits: hasDecimals ? 2 : 0
    });
    return `$${formatted}`;
  }

  function formatRange(minCents, maxCents, lang) {
    const min = Number(minCents) || 0;
    const max = Number(maxCents) || min;
    if (min === max) return formatMoney(min, lang);
    return `${formatMoney(min, lang)} – ${formatMoney(max, lang)}`;
  }

  function formatPostalInput(raw) {
    const clean = String(raw || '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 6);
    if (clean.length > 3) {
      return `${clean.slice(0, 3)} ${clean.slice(3)}`;
    }
    return clean;
  }

  function isCanadianPostalSyntax(formatted) {
    return /^[ABCEGHJ-NPRSTVXY]\d[ABCEGHJ-NPRSTV-Z]\s?\d[ABCEGHJ-NPRSTV-Z]\d$/i.test(String(formatted || '').trim());
  }

  function formatQuebecPhone(raw) {
    const digits = String(raw || '').replace(/\D/g, '');
    const normalized = digits.length === 11 && digits.startsWith('1') ? digits.slice(1) : digits;
    if (normalized.length === 0) return '';
    if (normalized.length <= 3) return `(${normalized}`;
    if (normalized.length <= 6) return `(${normalized.slice(0, 3)}) ${normalized.slice(3)}`;
    return `(${normalized.slice(0, 3)}) ${normalized.slice(3, 6)}-${normalized.slice(6, 10)}`;
  }

  function resolveApiBase(targetEl, scriptEl, explicitBase) {
    const raw =
      explicitBase ||
      (targetEl && targetEl.getAttribute && targetEl.getAttribute('data-api-base')) ||
      (scriptEl && scriptEl.getAttribute && scriptEl.getAttribute('data-api-base')) ||
      '';
    if (raw) {
      return raw.replace(/\/+$/, '');
    }
    if (scriptEl && scriptEl.src) {
      try {
        return new URL(scriptEl.src, window.location.href).origin.replace(/\/+$/, '');
      } catch (_err) {
        // fallback below
      }
    }
    return window.location.origin.replace(/\/+$/, '');
  }

  function mergeConfig(base, override) {
    if (!override || typeof override !== 'object') return base;
    if (!base || typeof base !== 'object') return override;
    return {
      ...base,
      ...override,
      branding: {
        ...(base.branding || {}),
        ...(override.branding || {})
      },
      tax: {
        ...(base.tax || {}),
        ...(override.tax || {})
      },
      consent: {
        ...(base.consent || {}),
        ...(override.consent || {})
      },
      zones: Array.isArray(override.zones) ? override.zones : base.zones,
      services: Array.isArray(override.services) ? override.services : base.services,
      tiers: Array.isArray(override.tiers) ? override.tiers : base.tiers
    };
  }

  function getShadowStyles() {
    return `
:host {
  all: initial;
  display: block;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
  color: #0f172a;
  line-height: 1.5;
  box-sizing: border-box;
  font-size: 15px;
  text-align: left;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}
*, *::before, *::after {
  box-sizing: border-box;
}
button, input, select, textarea {
  font-family: inherit;
  font-size: inherit;
  line-height: inherit;
  color: inherit;
}
.dmtl-root {
  all: initial;
  display: block;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
  font-size: 15px;
  font-weight: 400;
  font-style: normal;
  line-height: 1.5;
  letter-spacing: normal;
  word-spacing: normal;
  text-transform: none;
  text-align: left;
  direction: ltr;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  --dmtl-primary: #0f766e;
  --dmtl-accent: #14b8a6;
  --dmtl-primary-ink: #0f766e;
  --dmtl-primary-text: #ffffff;
  --dmtl-primary-soft: rgba(15, 118, 110, 0.10);
  --dmtl-primary-border: rgba(15, 118, 110, 0.28);
  --dmtl-radius: 12px;
  --dmtl-radius-card: 16px;
  --dmtl-radius-md: 10px;
  --dmtl-radius-sm: 8px;
  --dmtl-surface: #ffffff;
  --dmtl-surface-elevated: #ffffff;
  --dmtl-surface-muted: #f8fafc;
  --dmtl-surface-subtle: #f1f5f9;
  --dmtl-surface-hover: #fafcfb;
  --dmtl-header-bg: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
  --dmtl-border: #e2e8f0;
  --dmtl-border-strong: #cbd5e1;
  --dmtl-toggle-bg: #e2e8f0;
  --dmtl-toggle-active: #ffffff;
  --dmtl-text: #0f172a;
  --dmtl-text-muted: #475569;
  --dmtl-text-subtle: #64748b;
  --dmtl-danger: #dc2626;
  --dmtl-danger-soft: #fef2f2;
  --dmtl-danger-border: #fecaca;
  --dmtl-danger-text: #991b1b;
  --dmtl-success: #059669;
  --dmtl-success-soft: #ecfdf5;
  --dmtl-success-border: #a7f3d0;
  --dmtl-success-text: #065f46;
  --dmtl-warn: #d97706;
  --dmtl-warn-soft: #fffbeb;
  --dmtl-warn-border: #fde68a;
  --dmtl-warn-text: #92400e;
  --dmtl-shadow-card: 0 12px 32px -10px rgba(15, 23, 42, 0.12), 0 2px 6px -2px rgba(15, 23, 42, 0.05);
  --dmtl-backdrop-bg: rgba(15, 23, 42, 0.56);
  color: var(--dmtl-text);
}
.dmtl-root.is-dark {
  --dmtl-surface: #0f172a;
  --dmtl-surface-elevated: #1e293b;
  --dmtl-surface-muted: #1e293b;
  --dmtl-surface-subtle: #1e293b;
  --dmtl-surface-hover: #263449;
  --dmtl-header-bg: linear-gradient(180deg, #0f172a 0%, #162033 100%);
  --dmtl-border: #334155;
  --dmtl-border-strong: #475569;
  --dmtl-toggle-bg: #1e293b;
  --dmtl-toggle-active: #334155;
  --dmtl-text: #f8fafc;
  --dmtl-text-muted: #cbd5e1;
  --dmtl-text-subtle: #94a3b8;
  --dmtl-danger: #f87171;
  --dmtl-danger-soft: rgba(220, 38, 38, 0.16);
  --dmtl-danger-border: rgba(248, 113, 113, 0.36);
  --dmtl-danger-text: #fecaca;
  --dmtl-success: #34d399;
  --dmtl-success-soft: rgba(5, 150, 105, 0.16);
  --dmtl-success-border: rgba(52, 211, 153, 0.36);
  --dmtl-success-text: #a7f3d0;
  --dmtl-warn: #fbbf24;
  --dmtl-warn-soft: rgba(217, 119, 6, 0.16);
  --dmtl-warn-border: rgba(251, 191, 36, 0.36);
  --dmtl-warn-text: #fde68a;
  --dmtl-shadow-card: 0 18px 40px -10px rgba(2, 6, 23, 0.65), 0 0 0 1px rgba(148, 163, 184, 0.08);
  --dmtl-backdrop-bg: rgba(2, 6, 23, 0.72);
  color: var(--dmtl-text);
}

/* Floating Launcher */
.dmtl-launcher {
  position: fixed;
  bottom: 20px;
  right: 20px;
  z-index: 2147483000;
  display: inline-flex;
  align-items: center;
  gap: 10px;
  padding: 12px 20px;
  border: 0;
  border-radius: 999px;
  background: var(--dmtl-primary);
  color: var(--dmtl-primary-text);
  font-weight: 600;
  font-size: 14px;
  letter-spacing: -0.01em;
  cursor: pointer;
  box-shadow: 0 12px 28px -6px rgba(15, 23, 42, 0.28), 0 0 0 1px rgba(255,255,255,0.16) inset;
  transition: transform 0.18s ease, box-shadow 0.18s ease, filter 0.18s ease;
}
.dmtl-launcher.is-left {
  right: auto;
  left: 20px;
}
.dmtl-launcher:hover {
  transform: translateY(-2px);
  box-shadow: 0 16px 34px -6px rgba(15, 23, 42, 0.34);
  filter: brightness(1.05);
}
.dmtl-launcher:focus-visible {
  outline: 3px solid var(--dmtl-accent);
  outline-offset: 3px;
}
.dmtl-launcher-badge {
  width: 24px;
  height: 24px;
  border-radius: 999px;
  background: rgba(255,255,255,0.2);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.dmtl-launcher-pulse {
  width: 8px;
  height: 8px;
  border-radius: 999px;
  background: #34d399;
  box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.7);
  animation: dmtl-pulse 2s infinite;
  flex-shrink: 0;
}
.dmtl-launcher-sub {
  font-size: 11px;
  font-weight: 500;
  opacity: 0.88;
  border-left: 1px solid rgba(255,255,255,0.28);
  padding-left: 8px;
}
@media (max-width: 520px) {
  .dmtl-launcher-sub { display: none; }
  .dmtl-backdrop { padding: 0; align-items: flex-end; }
  .dmtl-modal-shell { max-width: 100%; max-height: 92vh; }
  .dmtl-modal-shell .dmtl-card { max-height: 92vh; border-bottom-left-radius: 0; border-bottom-right-radius: 0; }
}

/* Modal Backdrop & Shell */
.dmtl-backdrop {
  position: fixed;
  inset: 0;
  z-index: 2147483001;
  background: var(--dmtl-backdrop-bg);
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 16px;
  animation: dmtl-fade-in 0.18s ease-out;
}
.dmtl-modal-shell {
  width: 100%;
  max-width: 560px;
  max-height: calc(100vh - 32px);
  display: flex;
  flex-direction: column;
  animation: dmtl-slide-up 0.2s ease-out;
}
.dmtl-modal-shell .dmtl-card {
  max-height: calc(100vh - 32px);
  display: flex;
  flex-direction: column;
}
.dmtl-modal-shell .dmtl-body {
  overflow-y: auto;
  overscroll-behavior: contain;
}

/* Card */
.dmtl-card {
  width: 100%;
  background: var(--dmtl-surface);
  border: 1px solid var(--dmtl-border);
  border-radius: var(--dmtl-radius-card);
  box-shadow: var(--dmtl-shadow-card);
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

/* Header */
.dmtl-header {
  padding: 18px 20px 14px;
  border-bottom: 1px solid var(--dmtl-border);
  background: var(--dmtl-header-bg);
  position: relative;
}
.dmtl-header::before {
  content: "";
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(90deg, var(--dmtl-primary), var(--dmtl-accent));
}
.dmtl-header-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}
.dmtl-brand {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
}
.dmtl-logo {
  width: 40px;
  height: 40px;
  border-radius: var(--dmtl-radius-md);
  background: var(--dmtl-primary);
  color: var(--dmtl-primary-text);
  font-weight: 700;
  font-size: 14px;
  letter-spacing: 0.02em;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  box-shadow: 0 2px 6px rgba(15, 23, 42, 0.12);
}
.dmtl-brand-text {
  min-width: 0;
}
.dmtl-business-name {
  margin: 0;
  font-size: 16px;
  font-weight: 700;
  color: var(--dmtl-text);
  line-height: 1.25;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.dmtl-headline {
  margin: 2px 0 0;
  font-size: 13px;
  color: var(--dmtl-text-muted);
  line-height: 1.35;
}
.dmtl-header-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}
.dmtl-lang-toggle {
  display: inline-flex;
  padding: 2px;
  border-radius: 999px;
  background: var(--dmtl-toggle-bg);
  border: 1px solid var(--dmtl-border-strong);
}
.dmtl-lang-btn {
  border: 0;
  background: transparent;
  color: var(--dmtl-text-muted);
  font-size: 11px;
  font-weight: 700;
  padding: 4px 9px;
  border-radius: 999px;
  cursor: pointer;
  transition: background 0.15s ease, color 0.15s ease;
}
.dmtl-lang-btn.is-active {
  background: var(--dmtl-toggle-active);
  color: var(--dmtl-text);
  box-shadow: 0 1px 2px rgba(15, 23, 42, 0.12);
}
.dmtl-close-btn {
  width: 30px;
  height: 30px;
  border-radius: 999px;
  border: 1px solid var(--dmtl-border);
  background: var(--dmtl-surface-elevated);
  color: var(--dmtl-text-muted);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: background 0.15s ease, color 0.15s ease;
}
.dmtl-close-btn:hover {
  background: var(--dmtl-surface-subtle);
  color: var(--dmtl-text);
}

/* Montreal Trust Strip */
.dmtl-trust-strip {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  margin-top: 10px;
}
.dmtl-trust-badge {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 11px;
  font-weight: 600;
  padding: 2.5px 9px;
  border-radius: 999px;
  background: var(--dmtl-surface-subtle);
  color: var(--dmtl-text-muted);
  border: 1px solid var(--dmtl-border);
  line-height: 1.35;
}

/* Progress & Estimate Bar */
.dmtl-progress-wrap {
  margin-top: 14px;
}
.dmtl-steps-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 6px;
  margin-bottom: 8px;
}
.dmtl-step-tab {
  border: 0;
  background: transparent;
  padding: 2px 0;
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 11.5px;
  font-weight: 600;
  color: var(--dmtl-text-subtle);
  cursor: default;
  text-align: left;
  min-width: 0;
}
.dmtl-step-tab.is-clickable {
  cursor: pointer;
}
.dmtl-step-tab.is-clickable:hover .dmtl-step-label {
  color: var(--dmtl-primary-ink);
}
.dmtl-step-tab.is-active {
  color: var(--dmtl-primary-ink);
}
.dmtl-step-tab.is-done {
  color: var(--dmtl-text);
}
.dmtl-step-num {
  width: 18px;
  height: 18px;
  border-radius: 999px;
  font-size: 10.5px;
  font-weight: 700;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  background: var(--dmtl-border);
  color: var(--dmtl-text-muted);
}
.dmtl-step-tab.is-active .dmtl-step-num {
  background: var(--dmtl-primary);
  color: var(--dmtl-primary-text);
}
.dmtl-step-tab.is-done .dmtl-step-num {
  background: var(--dmtl-primary-soft);
  color: var(--dmtl-primary-ink);
}
.dmtl-step-label {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.dmtl-progress-track {
  height: 4px;
  width: 100%;
  background: var(--dmtl-border);
  border-radius: 999px;
  overflow: hidden;
}
.dmtl-progress-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--dmtl-primary), var(--dmtl-accent));
  border-radius: 999px;
  transition: width 0.25s ease;
}

.dmtl-estimate-bar {
  margin-top: 12px;
  padding: 8px 12px;
  border-radius: var(--dmtl-radius-md);
  background: var(--dmtl-primary-soft);
  border: 1px solid var(--dmtl-primary-border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  font-size: 13px;
}
.dmtl-estimate-label {
  color: var(--dmtl-text-muted);
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 6px;
}
.dmtl-estimate-value {
  font-weight: 800;
  color: var(--dmtl-primary-ink);
  font-size: 15px;
  letter-spacing: -0.01em;
}
.dmtl-estimate-sub {
  font-weight: 500;
  font-size: 11.5px;
  color: var(--dmtl-text-subtle);
  margin-left: 4px;
}
.dmtl-tax-toggle-btn {
  border: 1px solid var(--dmtl-primary-border);
  background: var(--dmtl-surface);
  color: var(--dmtl-primary-ink);
  font-size: 10.5px;
  font-weight: 700;
  padding: 2px 7px;
  border-radius: 999px;
  cursor: pointer;
  margin-left: 6px;
  transition: background 0.15s ease, color 0.15s ease;
}
.dmtl-tax-toggle-btn:hover {
  background: var(--dmtl-primary);
  color: var(--dmtl-primary-text);
}
.dmtl-privacy-strip {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 11.5px;
  font-weight: 600;
  color: var(--dmtl-text-muted);
  background: var(--dmtl-surface-muted);
  border: 1px solid var(--dmtl-border);
  border-radius: var(--dmtl-radius-sm);
  padding: 7px 10px;
  margin-bottom: 12px;
}

/* Body */
.dmtl-body {
  padding: 20px;
}
.dmtl-step-title {
  margin: 0 0 4px;
  font-size: 17px;
  font-weight: 700;
  color: var(--dmtl-text);
  letter-spacing: -0.01em;
}
.dmtl-step-subtitle {
  margin: 0 0 16px;
  font-size: 13.5px;
  color: var(--dmtl-text-muted);
}

/* Service Cards (Step 1) */
.dmtl-services-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 10px;
}
.dmtl-service-card {
  width: 100%;
  text-align: left;
  border: 1.5px solid var(--dmtl-border);
  border-radius: var(--dmtl-radius);
  padding: 13px 14px;
  background: var(--dmtl-surface-elevated);
  cursor: pointer;
  display: flex;
  align-items: flex-start;
  gap: 12px;
  transition: border-color 0.16s ease, background 0.16s ease, transform 0.12s ease, box-shadow 0.16s ease;
}
.dmtl-service-card:hover {
  border-color: var(--dmtl-primary-border);
  background: var(--dmtl-surface-hover);
}
.dmtl-service-card.is-selected {
  border-color: var(--dmtl-primary);
  background: var(--dmtl-primary-soft);
  box-shadow: 0 0 0 1px var(--dmtl-primary) inset;
}
.dmtl-service-icon {
  width: 40px;
  height: 40px;
  border-radius: var(--dmtl-radius-md);
  background: var(--dmtl-surface-subtle);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  flex-shrink: 0;
}
.dmtl-service-card.is-selected .dmtl-service-icon {
  background: var(--dmtl-surface);
}
.dmtl-service-info {
  flex: 1;
  min-width: 0;
}
.dmtl-service-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}
.dmtl-service-name {
  font-weight: 700;
  font-size: 14.5px;
  color: var(--dmtl-text);
}
.dmtl-service-price {
  font-size: 12px;
  font-weight: 700;
  color: var(--dmtl-primary-ink);
  background: var(--dmtl-surface);
  border: 1px solid var(--dmtl-primary-border);
  padding: 2px 8px;
  border-radius: 999px;
  white-space: nowrap;
}
.dmtl-service-desc {
  margin: 4px 0 0;
  font-size: 12.5px;
  color: var(--dmtl-text-muted);
  line-height: 1.4;
}

/* Form Fields (Step 2, 3, 4) */
.dmtl-field-group {
  margin-bottom: 16px;
}
.dmtl-field-group:last-child {
  margin-bottom: 0;
}
.dmtl-label-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 7px;
}
.dmtl-label {
  display: block;
  font-size: 13.5px;
  font-weight: 600;
  color: var(--dmtl-text);
}
.dmtl-unit-pill {
  font-size: 12px;
  font-weight: 700;
  color: var(--dmtl-primary-ink);
  background: var(--dmtl-primary-soft);
  padding: 2px 9px;
  border-radius: 999px;
}

/* Select Pills */
.dmtl-options-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 8px;
}
.dmtl-option-pill {
  border: 1.5px solid var(--dmtl-border);
  background: var(--dmtl-surface-elevated);
  color: var(--dmtl-text);
  border-radius: var(--dmtl-radius-md);
  padding: 9px 11px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  text-align: center;
  transition: all 0.15s ease;
}
.dmtl-option-pill:hover {
  border-color: var(--dmtl-primary-border);
}
.dmtl-option-pill.is-selected {
  border-color: var(--dmtl-primary);
  background: var(--dmtl-primary);
  color: var(--dmtl-primary-text);
}

/* Number Stepper + Range */
.dmtl-number-box {
  border: 1px solid var(--dmtl-border);
  border-radius: var(--dmtl-radius);
  padding: 12px;
  background: var(--dmtl-surface-muted);
}
.dmtl-stepper-row {
  display: flex;
  align-items: center;
  gap: 10px;
}
.dmtl-step-btn {
  width: 34px;
  height: 34px;
  border-radius: var(--dmtl-radius-sm);
  border: 1px solid var(--dmtl-border-strong);
  background: var(--dmtl-surface);
  color: var(--dmtl-text);
  font-weight: 700;
  font-size: 17px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  flex-shrink: 0;
  transition: background 0.14s ease, border-color 0.14s ease;
}
.dmtl-step-btn:hover:not(:disabled) {
  border-color: var(--dmtl-primary);
  color: var(--dmtl-primary-ink);
}
.dmtl-step-btn:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}
.dmtl-range {
  flex: 1;
  accent-color: var(--dmtl-primary);
  cursor: pointer;
  height: 6px;
}
.dmtl-num-val {
  min-width: 48px;
  text-align: center;
  font-weight: 700;
  font-size: 15px;
  color: var(--dmtl-text);
}
.dmtl-range-limits {
  display: flex;
  justify-content: space-between;
  font-size: 11px;
  color: var(--dmtl-text-subtle);
  margin-top: 6px;
}

/* Addon Checkbox Cards */
.dmtl-addons-list {
  display: grid;
  grid-template-columns: 1fr;
  gap: 8px;
}
.dmtl-addon-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  border: 1.5px solid var(--dmtl-border);
  border-radius: var(--dmtl-radius-md);
  padding: 10px 12px;
  background: var(--dmtl-surface-elevated);
  cursor: pointer;
  transition: border-color 0.15s ease, background 0.15s ease;
}
.dmtl-addon-card:hover {
  border-color: var(--dmtl-primary-border);
}
.dmtl-addon-card.is-selected {
  border-color: var(--dmtl-primary);
  background: var(--dmtl-primary-soft);
}
.dmtl-addon-left {
  display: flex;
  align-items: center;
  gap: 10px;
}
.dmtl-checkbox-visual {
  width: 18px;
  height: 18px;
  border-radius: 5px;
  border: 1.5px solid var(--dmtl-border-strong);
  background: var(--dmtl-surface);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: all 0.14s ease;
}
.dmtl-addon-card.is-selected .dmtl-checkbox-visual {
  background: var(--dmtl-primary);
  border-color: var(--dmtl-primary);
  color: var(--dmtl-primary-text);
}
.dmtl-addon-label {
  font-size: 13.5px;
  font-weight: 600;
  color: var(--dmtl-text);
}
.dmtl-addon-price {
  font-size: 12.5px;
  font-weight: 700;
  color: var(--dmtl-primary-ink);
  white-space: nowrap;
}

/* Package Tier Selector (Step 2) */
.dmtl-tiers-section {
  margin-top: 18px;
  padding-top: 16px;
  border-top: 1px solid var(--dmtl-border);
}
.dmtl-tiers-sub {
  margin: -2px 0 10px;
  font-size: 12.5px;
  color: var(--dmtl-text-muted);
}
.dmtl-tiers-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
}
@media (max-width: 500px) {
  .dmtl-tiers-grid {
    grid-template-columns: 1fr;
  }
}
.dmtl-tier-card {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  text-align: left;
  border: 1.5px solid var(--dmtl-border);
  border-radius: var(--dmtl-radius);
  padding: 12px 11px;
  background: var(--dmtl-surface-elevated);
  cursor: pointer;
  transition: border-color 0.16s ease, background 0.16s ease, box-shadow 0.16s ease, transform 0.12s ease;
  min-width: 0;
}
.dmtl-tier-card:hover {
  border-color: var(--dmtl-primary-border);
  background: var(--dmtl-surface-hover);
}
.dmtl-tier-card.is-selected {
  border-color: var(--dmtl-primary);
  background: var(--dmtl-primary-soft);
  box-shadow: 0 0 0 1px var(--dmtl-primary) inset;
}
.dmtl-tier-badge {
  display: inline-block;
  font-size: 10px;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  padding: 2px 7px;
  border-radius: 999px;
  background: var(--dmtl-primary);
  color: var(--dmtl-primary-text);
  margin-bottom: 6px;
}
.dmtl-tier-name {
  font-size: 13.5px;
  font-weight: 700;
  color: var(--dmtl-text);
  line-height: 1.25;
}
.dmtl-tier-price {
  margin-top: 4px;
  font-size: 13px;
  font-weight: 800;
  color: var(--dmtl-primary-ink);
  line-height: 1.25;
}
.dmtl-tier-perks {
  list-style: none;
  margin: 8px 0 0;
  padding: 8px 0 0;
  border-top: 1px solid var(--dmtl-border);
  width: 100%;
  display: grid;
  gap: 4px;
}
.dmtl-tier-perks li {
  font-size: 11.5px;
  color: var(--dmtl-text-muted);
  line-height: 1.35;
  display: flex;
  align-items: flex-start;
  gap: 5px;
}
.dmtl-tier-perk-check {
  color: var(--dmtl-primary-ink);
  font-weight: 700;
  flex-shrink: 0;
}

/* Text / Postal Inputs */
.dmtl-input, .dmtl-textarea {
  width: 100%;
  border: 1.5px solid var(--dmtl-border-strong);
  border-radius: var(--dmtl-radius-md);
  padding: 10px 12px;
  font-size: 16px;
  color: var(--dmtl-text);
  background: var(--dmtl-surface-elevated);
  transition: border-color 0.15s ease, box-shadow 0.15s ease;
}
.dmtl-input:focus, .dmtl-textarea:focus {
  outline: none;
  border-color: var(--dmtl-primary);
  box-shadow: 0 0 0 3px var(--dmtl-primary-soft);
}
.dmtl-input-postal {
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  font-size: 16px;
}
.dmtl-textarea {
  min-height: 74px;
  resize: vertical;
}
.dmtl-form-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}
@media (max-width: 520px) {
  .dmtl-form-grid {
    grid-template-columns: 1fr;
  }
}

/* Status Badges */
.dmtl-status-card {
  margin-top: 8px;
  padding: 10px 12px;
  border-radius: var(--dmtl-radius-md);
  font-size: 13px;
  display: flex;
  align-items: flex-start;
  gap: 8px;
  line-height: 1.4;
}
.dmtl-status-card.is-success {
  background: var(--dmtl-success-soft);
  color: var(--dmtl-success-text);
  border: 1px solid var(--dmtl-success-border);
}
.dmtl-status-card.is-warn {
  background: var(--dmtl-warn-soft);
  color: var(--dmtl-warn-text);
  border: 1px solid var(--dmtl-warn-border);
}
.dmtl-status-card.is-error {
  background: var(--dmtl-danger-soft);
  color: var(--dmtl-danger-text);
  border: 1px solid var(--dmtl-danger-border);
}
.dmtl-status-card.is-muted {
  background: var(--dmtl-surface-muted);
  color: var(--dmtl-text-muted);
  border: 1px solid var(--dmtl-border);
}

/* Timeframe Grid */
.dmtl-timeframe-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
}
@media (max-width: 460px) {
  .dmtl-timeframe-grid {
    grid-template-columns: 1fr;
  }
}
.dmtl-timeframe-btn {
  border: 1.5px solid var(--dmtl-border);
  border-radius: var(--dmtl-radius-md);
  padding: 10px 12px;
  background: var(--dmtl-surface-elevated);
  text-align: left;
  cursor: pointer;
  transition: all 0.15s ease;
}
.dmtl-timeframe-btn:hover {
  border-color: var(--dmtl-primary-border);
}
.dmtl-timeframe-btn.is-selected {
  border-color: var(--dmtl-primary);
  background: var(--dmtl-primary-soft);
}
.dmtl-tf-title {
  display: block;
  font-weight: 700;
  font-size: 13.5px;
  color: var(--dmtl-text);
}
.dmtl-tf-desc {
  display: block;
  font-size: 11.5px;
  color: var(--dmtl-text-subtle);
  margin-top: 2px;
}

/* Job Photo Dropzone (Step 3) */
.dmtl-dropzone {
  border: 1.5px dashed var(--dmtl-border-strong);
  border-radius: var(--dmtl-radius);
  background: var(--dmtl-surface-muted);
  padding: 14px 12px;
  text-align: center;
  cursor: pointer;
  transition: border-color 0.15s ease, background 0.15s ease;
}
.dmtl-dropzone:hover, .dmtl-dropzone.is-dragover {
  border-color: var(--dmtl-primary);
  background: var(--dmtl-primary-soft);
}
.dmtl-dropzone-title {
  font-size: 13px;
  font-weight: 600;
  color: var(--dmtl-text);
}
.dmtl-dropzone-sub {
  font-size: 11.5px;
  color: var(--dmtl-text-subtle);
  margin-top: 2px;
}
.dmtl-dropzone-btn {
  margin-top: 8px;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: var(--dmtl-radius-sm);
  border: 1px solid var(--dmtl-primary-border);
  background: var(--dmtl-surface);
  color: var(--dmtl-primary-ink);
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
}
.dmtl-photos-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
  margin-top: 10px;
}
.dmtl-photo-thumb {
  position: relative;
  border-radius: var(--dmtl-radius-sm);
  border: 1px solid var(--dmtl-border);
  overflow: hidden;
  background: var(--dmtl-surface-subtle);
  aspect-ratio: 4 / 3;
}
.dmtl-photo-thumb img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}
.dmtl-photo-remove {
  position: absolute;
  top: 4px;
  right: 4px;
  width: 22px;
  height: 22px;
  border-radius: 999px;
  border: 0;
  background: rgba(15, 23, 42, 0.78);
  color: #ffffff;
  font-size: 14px;
  font-weight: 700;
  line-height: 1;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
}
.dmtl-photo-remove:hover {
  background: var(--dmtl-danger);
}

/* Consent */
.dmtl-consent-box {
  margin-top: 14px;
  padding: 12px;
  border-radius: var(--dmtl-radius-md);
  background: var(--dmtl-surface-muted);
  border: 1px solid var(--dmtl-border);
  display: flex;
  align-items: flex-start;
  gap: 10px;
  cursor: pointer;
}
.dmtl-consent-box input[type="checkbox"] {
  margin-top: 3px;
  width: 17px;
  height: 17px;
  accent-color: var(--dmtl-primary);
  flex-shrink: 0;
  cursor: pointer;
}
.dmtl-consent-text {
  font-size: 12px;
  color: var(--dmtl-text-muted);
  line-height: 1.45;
}

.dmtl-demo-notice {
  margin: 0 0 12px;
  padding: 8px 10px;
  border: 1px solid #f59e0b;
  border-radius: 8px;
  background: #fffbeb;
  color: #78350f;
  font-size: 12px;
  line-height: 1.4;
}

.dmtl-legal-links {
  margin-top: 6px;
  font-size: 11px;
  color: var(--dmtl-text-muted);
}
.dmtl-legal-links a {
  color: var(--dmtl-text-muted);
  text-decoration: underline;
}

/* Honeypot offscreen */
.dmtl-hp {
  position: absolute;
  left: -9999px;
  width: 1px;
  height: 1px;
  opacity: 0;
  pointer-events: none;
}

/* Error Banner */
.dmtl-error-msg {
  margin-top: 12px;
  padding: 10px 12px;
  border-radius: var(--dmtl-radius-md);
  background: var(--dmtl-danger-soft);
  border: 1px solid var(--dmtl-danger-border);
  color: var(--dmtl-danger-text);
  font-size: 13px;
  font-weight: 500;
}

/* Footer Nav */
.dmtl-footer {
  padding: 14px 20px;
  border-top: 1px solid var(--dmtl-border);
  background: var(--dmtl-surface-muted);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}
.dmtl-btn {
  border-radius: var(--dmtl-radius-md);
  padding: 10px 16px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 7px;
  text-decoration: none;
  transition: all 0.15s ease;
}
.dmtl-btn-secondary {
  border: 1px solid var(--dmtl-border-strong);
  background: var(--dmtl-surface-elevated);
  color: var(--dmtl-text);
}
.dmtl-btn-secondary:hover:not(:disabled) {
  background: var(--dmtl-surface-subtle);
}
.dmtl-btn-primary {
  border: 1px solid transparent;
  background: var(--dmtl-primary);
  color: var(--dmtl-primary-text);
  margin-left: auto;
}
.dmtl-btn-primary:hover:not(:disabled) {
  filter: brightness(1.06);
}
.dmtl-btn:disabled {
  opacity: 0.55;
  cursor: not-allowed;
}
.dmtl-btn:focus-visible {
  outline: 2px solid var(--dmtl-accent);
  outline-offset: 2px;
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}

/* Confirmation Screen */
.dmtl-confirm-hero {
  text-align: center;
  margin-bottom: 18px;
}
.dmtl-confirm-icon {
  width: 52px;
  height: 52px;
  margin: 0 auto 10px;
  border-radius: 999px;
  background: var(--dmtl-success-soft);
  color: var(--dmtl-success);
  display: inline-flex;
  align-items: center;
  justify-content: center;
}
.dmtl-ref-pill {
  display: inline-block;
  margin-top: 8px;
  padding: 4px 12px;
  border-radius: 999px;
  background: var(--dmtl-primary-soft);
  color: var(--dmtl-primary-ink);
  font-weight: 700;
  font-size: 13px;
  letter-spacing: 0.03em;
}
.dmtl-confirm-meta {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 6px;
  margin-top: 8px;
}
.dmtl-meta-chip {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 3px 10px;
  border-radius: 999px;
  font-size: 11.5px;
  font-weight: 600;
  background: var(--dmtl-surface-subtle);
  color: var(--dmtl-text-muted);
  border: 1px solid var(--dmtl-border);
}
.dmtl-quote-summary {
  border: 1px solid var(--dmtl-border);
  border-radius: var(--dmtl-radius);
  background: var(--dmtl-surface-muted);
  padding: 14px 16px;
  margin-bottom: 14px;
}
.dmtl-summary-row {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 12px;
  padding: 5px 0;
  font-size: 13.5px;
  color: var(--dmtl-text-muted);
}
.dmtl-summary-row strong {
  color: var(--dmtl-text);
}
.dmtl-summary-divider {
  height: 1px;
  background: var(--dmtl-border);
  margin: 8px 0;
}
.dmtl-summary-total {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 12px;
  padding-top: 4px;
  font-size: 16px;
  font-weight: 800;
  color: var(--dmtl-primary-ink);
}
.dmtl-tax-numbers {
  margin-top: 6px;
  font-size: 11px;
  color: var(--dmtl-text-subtle);
}
.dmtl-cta-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 14px;
}
.dmtl-cta-row .dmtl-btn {
  flex: 1 1 140px;
  margin-left: 0;
}
.dmtl-cta-row .dmtl-btn-pdf {
  flex: 1 1 100%;
}
.dmtl-powered {
  text-align: center;
  padding: 8px 12px 10px;
  font-size: 11px;
  color: var(--dmtl-text-subtle);
  background: var(--dmtl-surface-muted);
  border-top: 1px solid var(--dmtl-border);
}

/* Loading & States */
.dmtl-center-box {
  padding: 36px 20px;
  text-align: center;
  color: var(--dmtl-text-muted);
}
.dmtl-spinner {
  width: 28px;
  height: 28px;
  border: 3px solid var(--dmtl-border);
  border-top-color: var(--dmtl-primary);
  border-radius: 999px;
  margin: 0 auto 12px;
  animation: dmtl-spin 0.7s linear infinite;
}

@keyframes dmtl-spin {
  to { transform: rotate(360deg); }
}
@keyframes dmtl-fade-in {
  from { opacity: 0; }
  to { opacity: 1; }
}
@keyframes dmtl-slide-up {
  from { opacity: 0; transform: translateY(10px) scale(0.98); }
  to { opacity: 1; transform: translateY(0) scale(1); }
}
@keyframes dmtl-pulse {
  0% { box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.7); }
  70% { box-shadow: 0 0 0 7px rgba(52, 211, 153, 0); }
  100% { box-shadow: 0 0 0 0 rgba(52, 211, 153, 0); }
}
`;
  }

  const ICONS = {
    sparkles: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l1.9 5.8L20 10.7l-5.8 1.9L12 19l-1.9-6.4L4 10.7l6.1-1.9L12 3z"/></svg>',
    close: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M18 6L6 18M6 6l12 12"/></svg>',
    check: '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>',
    checkBig: '<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>',
    phone: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>',
    calendar: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>'
  };

  class DevisMTLInstance {
    constructor(opts) {
      this.tenant = opts.tenant;
      this.mode = opts.mode === 'floating' ? 'floating' : 'inline';
      this.apiBase = opts.apiBase;
      this.targetEl = opts.targetEl || null;
      this.configOverride = opts.configOverride || null;
      this.onTelemetry = typeof opts.onTelemetry === 'function' ? opts.onTelemetry : null;
      this.explicitLang = opts.lang === 'fr' || opts.lang === 'en' ? opts.lang : null;

      this.sessionId = generateSessionId();
      this.sourceChannel = resolveSourceChannel(this.mode, opts.sourceChannel);
      this._trackedEvents = new Set();

      this.host = document.createElement('div');
      this.host.setAttribute('data-devis-mtl-host', 'true');
      this.host.setAttribute('data-tenant', this.tenant || '');
      this.host.setAttribute('data-mode', this.mode);
      this.shadow = this.host.attachShadow({ mode: 'open' });

      this.state = {
        loading: true,
        loadError: null,
        config: null,
        lang: this.explicitLang || 'fr',
        isOpen: false,
        step: 1, // 1..4, 5 = confirmation
        serviceId: null,
        packageTier: 'recommended',
        answers: {},
        addons: [],
        postalCode: '',
        postalInfo: null,
        postalChecking: false,
        postalError: null,
        timeframe: 'this_week',
        photos: [],
        photosProcessing: false,
        customerName: '',
        customerEmail: '',
        customerPhone: '',
        notes: '',
        consentGranted: false,
        honeypot: '',
        quote: null,
        showTaxesInBar: false,
        calculating: false,
        submitting: false,
        validationError: null,
        leadResult: null
      };

      this._calcTimer = null;
      this._postalTimer = null;
      this._calcSeq = 0;
      this._postalSeq = 0;
      this._destroyed = false;

      this._onKeyDown = (e) => {
        if (e.key === 'Escape' && this.mode === 'floating' && this.state.isOpen) {
          e.preventDefault();
          this.close();
        }
      };
      document.addEventListener('keydown', this._onKeyDown);

      this.attachHost();
      this.render();
      this.loadConfig();
    }

    attachHost() {
      if (this.mode === 'inline' && this.targetEl) {
        this.targetEl.innerHTML = '';
        this.targetEl.appendChild(this.host);
      } else {
        const parent = document.body || document.documentElement;
        parent.appendChild(this.host);
      }
    }

    destroy() {
      this._destroyed = true;
      clearTimeout(this._calcTimer);
      clearTimeout(this._postalTimer);
      document.removeEventListener('keydown', this._onKeyDown);
      if (this.host && this.host.parentNode) {
        this.host.parentNode.removeChild(this.host);
      }
    }

    async fetchJson(path, options) {
      const url = `${this.apiBase}${path}`;
      const res = await fetch(url, {
        headers: { 'Content-Type': 'application/json', ...(options && options.headers) },
        ...options
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        const err = new Error(data.detail || data.error || `HTTP ${res.status}`);
        err.status = res.status;
        err.data = data;
        throw err;
      }
      return data;
    }

    trackEvent(eventType, opts = {}) {
      const once = opts.once !== false;
      if (this._destroyed || !this.tenant) return;
      const allowed = ['widget_loaded', 'widget_opened', 'step_2', 'step_3', 'step_4', 'lead_submitted'];
      if (!allowed.includes(eventType)) return;
      if (once && this._trackedEvents.has(eventType)) return;
      if (once) this._trackedEvents.add(eventType);
      this.emitTelemetry('funnel', { event_type: eventType, channel: this.sourceChannel });
      try {
        fetch(`${this.apiBase}/api/public/tenants/${encodeURIComponent(this.tenant)}/events`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            event_type: eventType,
            channel: this.sourceChannel,
            session_id: this.sessionId,
            source_url: window.location.href
          }),
          keepalive: true
        }).catch(() => {});
      } catch (_err) {
        // fire-and-forget: ignore network errors cleanly
      }
    }

    emitTelemetry(kind, detail) {
      if (this.onTelemetry) {
        try {
          this.onTelemetry({ kind, tenant: this.tenant, detail, timestamp: new Date().toISOString() });
        } catch (_e) { /* ignore listener errors */ }
      }
    }

    async loadConfig() {
      if (this._destroyed) return;
      this.state.loading = true;
      this.state.loadError = null;
      this.render();

      try {
        let cfg = null;
        if (this.configOverride && Array.isArray(this.configOverride.services)) {
          cfg = mergeConfig({}, this.configOverride);
        } else if (this.tenant) {
          const remote = await this.fetchJson(`/api/public/tenants/${encodeURIComponent(this.tenant)}/config`);
          cfg = this.configOverride ? mergeConfig(remote, this.configOverride) : remote;
        } else if (this.configOverride) {
          cfg = mergeConfig({}, this.configOverride);
        } else {
          throw new Error('Missing tenant slug');
        }

        if (this._destroyed) return;
        const pathname = (window.location && window.location.pathname) || '';
        if (/^\/(?:embed|q)\//i.test(pathname) && !(this.configOverride && this.configOverride.branding && this.configOverride.branding.theme)) {
          try {
            const urlTheme = new URLSearchParams(window.location.search).get('theme');
            if (urlTheme === 'dark' || urlTheme === 'light') {
              cfg = mergeConfig(cfg, { branding: { theme: urlTheme } });
            }
          } catch (_e) {
            // ignore
          }
        }
        this.state.config = cfg;
        if (!this.explicitLang) {
          this.state.lang = cfg.default_lang === 'en' ? 'en' : 'fr';
        }
        const tiers = Array.isArray(cfg.tiers) ? cfg.tiers : [];
        if (tiers.length > 0) {
          const hasRecommended = tiers.some((tr) => tr.id === 'recommended');
          this.state.packageTier = hasRecommended ? 'recommended' : tiers[0].id;
        } else {
          this.state.packageTier = 'recommended';
        }
        const services = Array.isArray(cfg.services) ? cfg.services : [];
        if (services.length > 0 && !this.state.serviceId) {
          this.selectService(services[0].id, { skipRender: true });
        }
        this.state.loading = false;
        this.render();
        this.trackEvent('widget_loaded');
      } catch (err) {
        if (this._destroyed) return;
        this.state.loading = false;
        this.state.loadError = err.message || 'Error';
        this.render();
      }
    }

    getSelectedService() {
      const services = (this.state.config && this.state.config.services) || [];
      return services.find((s) => s.id === this.state.serviceId) || null;
    }

    selectService(serviceId, opts = {}) {
      const services = (this.state.config && this.state.config.services) || [];
      const svc = services.find((s) => s.id === serviceId);
      if (!svc) return;

      const changed = this.state.serviceId !== serviceId;
      this.state.serviceId = serviceId;
      if (changed) {
        const answers = {};
        const fields = Array.isArray(svc.fields) ? svc.fields : [];
        for (const f of fields) {
          if (f.default !== undefined && f.default !== null) {
            answers[f.id] = f.default;
          } else if (f.type === 'number') {
            answers[f.id] = f.min !== undefined ? Number(f.min) : 1;
          } else if (f.type === 'select' && Array.isArray(f.options) && f.options.length > 0) {
            answers[f.id] = this.getOptionValue(f.options[0], 0);
          }
        }
        this.state.answers = answers;
        this.state.addons = [];
        this.state.quote = null;
      }

      if (!opts.skipRender) {
        this.render();
      }
      this.scheduleCalculate(60);
    }

    getOptionValue(opt, idx) {
      if (opt && typeof opt === 'object') {
        return opt.value !== undefined ? opt.value : (opt.id !== undefined ? opt.id : String(idx));
      }
      return String(opt);
    }

    getOptionLabel(opt, lang) {
      if (opt && typeof opt === 'object') {
        return lang === 'fr'
          ? (opt.label_fr || opt.name_fr || opt.label || opt.value || '')
          : (opt.label_en || opt.name_en || opt.label || opt.value || '');
      }
      return String(opt);
    }

    setLang(lang) {
      const next = lang === 'en' ? 'en' : 'fr';
      if (this.state.lang === next) return;
      this.state.lang = next;
      this.explicitLang = next;
      this.state.validationError = null;
      this.render();
      if (this.state.serviceId) {
        this.scheduleCalculate(50);
      }
    }

    open() {
      if (this.mode !== 'floating') return;
      const wasOpen = this.state.isOpen;
      this.state.isOpen = true;
      this.render();
      if (!wasOpen) {
        this.trackEvent('widget_opened');
      }
      const closeBtn = this.shadow.querySelector('.dmtl-close-btn');
      if (closeBtn) closeBtn.focus();
    }

    close() {
      if (this.mode !== 'floating') return;
      this.state.isOpen = false;
      this.render();
      const launcher = this.shadow.querySelector('.dmtl-launcher');
      if (launcher) launcher.focus();
    }

    scheduleCalculate(delayMs = 200) {
      clearTimeout(this._calcTimer);
      if (!this.state.serviceId || !this.tenant) return;
      this._calcTimer = setTimeout(() => this.runCalculate(), delayMs);
    }

    async runCalculate() {
      if (this._destroyed || !this.state.serviceId || !this.tenant) return;
      const seq = ++this._calcSeq;
      this.state.calculating = true;
      this.updateEstimatePill();

      try {
        const body = {
          service_id: this.state.serviceId,
          answers: this.state.answers,
          addons: this.state.addons,
          postal_code: this.state.postalCode || '',
          package_tier: this.state.packageTier || 'recommended',
          lang: this.state.lang
        };
        const quote = await this.fetchJson(`/api/public/tenants/${encodeURIComponent(this.tenant)}/calculate`, {
          method: 'POST',
          body: JSON.stringify(body)
        });
        if (this._destroyed || seq !== this._calcSeq) return;
        this.state.quote = quote;
        this.state.calculating = false;
        this.updateEstimatePill();
        this.updateTierPrices();
        this.emitTelemetry('calculate', { request: body, response: quote });
      } catch (_err) {
        if (this._destroyed || seq !== this._calcSeq) return;
        this.state.calculating = false;
        this.updateEstimatePill();
        this.updateTierPrices();
      }
    }

    schedulePostalCheck(delayMs = 250) {
      clearTimeout(this._postalTimer);
      const formatted = formatPostalInput(this.state.postalCode);
      if (formatted.replace(/\s/g, '').length < 6) {
        this.state.postalInfo = null;
        this.state.postalError = null;
        this.state.postalChecking = false;
        this.updatePostalStatus();
        return;
      }
      if (!isCanadianPostalSyntax(formatted)) {
        this.state.postalInfo = null;
        this.state.postalError = I18N[this.state.lang].postalInvalid;
        this.state.postalChecking = false;
        this.updatePostalStatus();
        return;
      }
      this._postalTimer = setTimeout(() => this.runPostalCheck(), delayMs);
    }

    async runPostalCheck() {
      if (this._destroyed || !this.tenant) return null;
      const formatted = formatPostalInput(this.state.postalCode);
      if (!isCanadianPostalSyntax(formatted)) {
        this.state.postalInfo = null;
        this.state.postalError = I18N[this.state.lang].postalInvalid;
        this.state.postalChecking = false;
        this.updatePostalStatus();
        return null;
      }
      const seq = ++this._postalSeq;
      this.state.postalChecking = true;
      this.state.postalError = null;
      this.updatePostalStatus();

      try {
        const res = await this.fetchJson(`/api/public/tenants/${encodeURIComponent(this.tenant)}/postal-check`, {
          method: 'POST',
          body: JSON.stringify({ postal_code: formatted })
        });
        if (this._destroyed || seq !== this._postalSeq) return res;
        this.state.postalChecking = false;
        this.state.postalInfo = res;
        if (!res.valid) {
          this.state.postalError = I18N[this.state.lang].postalInvalid;
        } else {
          this.state.postalError = null;
          this.scheduleCalculate(30);
        }
        this.updatePostalStatus();
        this.emitTelemetry('postal_check', { postal_code: formatted, response: res });
        return res;
      } catch (_err) {
        if (this._destroyed || seq !== this._postalSeq) return null;
        this.state.postalChecking = false;
        this.state.postalError = I18N[this.state.lang].postalInvalid;
        this.updatePostalStatus();
        return null;
      }
    }

    goToStep(targetStep) {
      const t = I18N[this.state.lang];
      this.state.validationError = null;

      if (targetStep > this.state.step) {
        if (this.state.step === 1 && !this.state.serviceId) {
          this.state.validationError = t.serviceRequired;
          this.render();
          return;
        }
        if (this.state.step === 3) {
          const formatted = formatPostalInput(this.state.postalCode);
          if (!isCanadianPostalSyntax(formatted)) {
            this.state.validationError = t.postalRequired;
            this.render();
            return;
          }
          if (!this.state.postalInfo || this.state.postalInfo.normalized !== formatted) {
            this.runPostalCheck();
          }
        }
      }

      const nextStep = Math.max(1, Math.min(4, targetStep));
      this.state.step = nextStep;
      this.render();
      if (nextStep === 2 || nextStep === 3 || nextStep === 4) {
        this.trackEvent(`step_${nextStep}`);
      }
    }

    async submitLead() {
      const t = I18N[this.state.lang];
      const name = this.state.customerName.trim();
      const email = this.state.customerEmail.trim();
      const phone = this.state.customerPhone.trim();

      if (!name) {
        this.state.validationError = t.nameRequired;
        this.renderErrorBanner();
        return;
      }
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
        this.state.validationError = t.emailInvalid;
        this.renderErrorBanner();
        return;
      }
      if (phone.replace(/\D/g, '').length < 7) {
        this.state.validationError = t.phoneRequired;
        this.renderErrorBanner();
        return;
      }
      if (!this.state.consentGranted) {
        this.state.validationError = t.consentRequired;
        this.renderErrorBanner();
        return;
      }

      this.state.validationError = null;
      this.state.submitting = true;
      this.render();

      try {
        const payload = {
          service_id: this.state.serviceId,
          package_tier: this.state.packageTier || 'recommended',
          answers: this.state.answers,
          addons: this.state.addons,
          postal_code: formatPostalInput(this.state.postalCode),
          timeframe: this.state.timeframe,
          photos: this.state.photos.map((p) => ({
            filename: p.filename,
            data_url: p.data_url
          })),
          lang: this.state.lang,
          customer_name: name,
          customer_email: email,
          customer_phone: phone,
          notes: this.state.notes.trim(),
          consent_granted: true,
          source_channel: this.sourceChannel,
          source_url: window.location.href,
          honeypot: this.state.honeypot
        };
        const result = await this.fetchJson(`/api/public/tenants/${encodeURIComponent(this.tenant)}/leads`, {
          method: 'POST',
          body: JSON.stringify(payload)
        });
        if (this._destroyed) return;
        this.state.submitting = false;
        this.state.leadResult = result;
        if (result && result.quote) {
          this.state.quote = result.quote;
        }
        this.state.step = 5;
        this.render();
        this.trackEvent('lead_submitted');
      } catch (err) {
        if (this._destroyed) return;
        this.state.submitting = false;
        this.state.validationError = (err && err.message && !err.message.startsWith('HTTP '))
          ? err.message
          : t.submitError;
        this.render();
      }
    }

    resetWizard() {
      const cfg = this.state.config || {};
      const services = cfg.services || [];
      const tiers = Array.isArray(cfg.tiers) ? cfg.tiers : [];
      this.sessionId = generateSessionId();
      this._trackedEvents = new Set(['widget_loaded']);
      this.state.step = 1;
      this.state.leadResult = null;
      this.state.quote = null;
      this.state.validationError = null;
      this.state.notes = '';
      this.state.consentGranted = false;
      this.state.addons = [];
      this.state.photos = [];
      this.state.photosProcessing = false;
      if (tiers.length > 0) {
        this.state.packageTier = tiers.some((tr) => tr.id === 'recommended') ? 'recommended' : tiers[0].id;
      } else {
        this.state.packageTier = 'recommended';
      }
      if (services.length > 0) {
        this.selectService(services[0].id, { skipRender: true });
      } else {
        this.state.serviceId = null;
        this.state.answers = {};
      }
      this.render();
    }

    renderErrorBanner() {
      const slot = this.shadow.querySelector('[data-role="error-slot"]');
      if (!slot) {
        this.render();
        return;
      }
      if (this.state.validationError) {
        slot.innerHTML = `<div class="dmtl-error-msg" role="alert">${escapeHtml(this.state.validationError)}</div>`;
      } else {
        slot.innerHTML = '';
      }
    }

    getTierDisplayPrice(tier) {
      const lang = this.state.lang;
      const q = this.state.quote;
      if (q && q.tier_quotes && tier && q.tier_quotes[tier.id]) {
        const tq = q.tier_quotes[tier.id];
        const range = lang === 'fr' ? tq.range_before_tax_fr : tq.range_before_tax_en;
        if (range) return range;
        if (tq.subtotal_min_cents !== undefined) {
          return formatRange(tq.subtotal_min_cents, tq.subtotal_max_cents, lang);
        }
      }
      const targetMult = Number(tier && tier.multiplier) || 1;
      if (q && q.subtotal_min_cents !== undefined) {
        const curMult = Number(q.tier_multiplier) || 1;
        const ratio = curMult > 0 ? (targetMult / curMult) : targetMult;
        const min = Math.round((Number(q.subtotal_min_cents) || 0) * ratio);
        const max = Math.round((Number(q.subtotal_max_cents) || min) * ratio);
        return formatRange(min, max, lang);
      }
      const svc = this.getSelectedService();
      if (svc) {
        const base = Math.round((Number(svc.base_cents) || 0) * targetMult);
        const spread = Number(svc.spread_pct) || 0;
        const factor = spread > 1 ? spread / 100 : spread;
        const max = Math.round(base * (1 + factor));
        return formatRange(base, max, lang);
      }
      return '';
    }

    updateTierPrices() {
      const cfg = this.state.config || {};
      const tiers = Array.isArray(cfg.tiers) ? cfg.tiers : [];
      for (const tier of tiers) {
        const el = this.shadow.querySelector(`[data-role="tier-price-${cssEscape(tier.id)}"]`);
        if (el) {
          el.textContent = this.getTierDisplayPrice(tier) || '—';
        }
      }
    }

    selectPackageTier(tierId) {
      if (!tierId) return;
      this.state.packageTier = tierId;
      const cards = this.shadow.querySelectorAll('[data-action="select-tier"]');
      cards.forEach((btn) => {
        const match = btn.getAttribute('data-tier-id') === tierId;
        btn.classList.toggle('is-selected', match);
        btn.setAttribute('aria-checked', match ? 'true' : 'false');
      });
      this.updateEstimatePill();
      this.scheduleCalculate(30);
    }

    resizeImageToDataUrl(file) {
      return new Promise((resolve) => {
        if (!file || (file.type && !file.type.startsWith('image/'))) {
          resolve(null);
          return;
        }
        const objectUrl = typeof URL !== 'undefined' && typeof URL.createObjectURL === 'function'
          ? URL.createObjectURL(file)
          : null;
        const img = new Image();
        const cleanup = () => {
          if (objectUrl && typeof URL.revokeObjectURL === 'function') {
            URL.revokeObjectURL(objectUrl);
          }
        };
        img.onload = () => {
          try {
            const maxDim = 1200;
            let w = img.naturalWidth || img.width || 0;
            let h = img.naturalHeight || img.height || 0;
            if (!w || !h) {
              cleanup();
              resolve(null);
              return;
            }
            if (w > maxDim || h > maxDim) {
              const scale = maxDim / Math.max(w, h);
              w = Math.max(1, Math.round(w * scale));
              h = Math.max(1, Math.round(h * scale));
            }
            const canvas = document.createElement('canvas');
            canvas.width = w;
            canvas.height = h;
            const ctx = canvas.getContext('2d');
            if (!ctx) {
              cleanup();
              resolve(null);
              return;
            }
            ctx.drawImage(img, 0, 0, w, h);
            const dataUrl = canvas.toDataURL('image/jpeg', 0.82);
            const rawName = (file.name || 'photo.jpg').replace(/[^a-zA-Z0-9._-]/g, '_');
            const safeName = /\.(jpe?g|png|webp)$/i.test(rawName)
              ? rawName.replace(/\.(png|webp)$/i, '.jpg')
              : `${rawName}.jpg`;
            cleanup();
            resolve({ filename: safeName, data_url: dataUrl });
          } catch (_err) {
            cleanup();
            resolve(null);
          }
        };
        img.onerror = () => {
          cleanup();
          resolve(null);
        };
        if (objectUrl) {
          img.src = objectUrl;
        } else {
          const reader = new FileReader();
          reader.onload = () => { img.src = String(reader.result || ''); };
          reader.onerror = () => resolve(null);
          reader.readAsDataURL(file);
        }
      });
    }

    async handlePhotoFiles(fileList) {
      if (!fileList || fileList.length === 0) return;
      const remaining = Math.max(0, 3 - this.state.photos.length);
      if (remaining <= 0) return;
      const picked = Array.from(fileList).slice(0, remaining);
      this.state.photosProcessing = true;
      this.updatePhotoZone();

      const results = await Promise.all(picked.map((f) => this.resizeImageToDataUrl(f)));
      if (this._destroyed) return;
      for (const item of results) {
        if (item && item.data_url && this.state.photos.length < 3) {
          this.state.photos.push(item);
        }
      }
      this.state.photosProcessing = false;
      this.updatePhotoZone();
    }

    renderPhotoZoneHtml() {
      const lang = this.state.lang;
      const t = I18N[lang];
      const photos = this.state.photos || [];
      const isFull = photos.length >= 3;

      return `
        <div class="dmtl-label-row">
          <span class="dmtl-label">${escapeHtml(t.photosLabel)}</span>
          <span class="dmtl-unit-pill">${photos.length}/3</span>
        </div>
        ${!isFull ? `
          <div class="dmtl-dropzone" data-role="photo-dropzone" data-action="trigger-photo-upload" role="button" tabindex="0" aria-label="${escapeHtml(t.photosButton)}">
            <div class="dmtl-dropzone-title">${escapeHtml(this.state.photosProcessing ? t.photosProcessing : t.photosDropHint)}</div>
            <div class="dmtl-dropzone-sub">${escapeHtml(t.photosSubHint)}</div>
            <span class="dmtl-dropzone-btn">📷 ${escapeHtml(t.photosButton)}</span>
            <input type="file" accept="image/*" multiple data-input="photo-file" style="display:none">
          </div>
        ` : ''}
        ${photos.length > 0 ? `
          <div class="dmtl-photos-grid">
            ${photos.map((photo, idx) => `
              <div class="dmtl-photo-thumb">
                <img src="${escapeHtml(photo.data_url)}" alt="${escapeHtml(photo.filename)}">
                <button type="button"
                  class="dmtl-photo-remove"
                  data-action="remove-photo"
                  data-photo-idx="${idx}"
                  aria-label="${escapeHtml(t.removePhoto)}">×</button>
              </div>
            `).join('')}
          </div>
        ` : ''}
      `;
    }

    updatePhotoZone() {
      const slot = this.shadow.querySelector('[data-role="photo-zone"]');
      if (slot) {
        slot.innerHTML = this.renderPhotoZoneHtml();
      }
    }

    getEstimateDisplayText() {
      const lang = this.state.lang;
      const q = this.state.quote;
      const withTax = Boolean(this.state.showTaxesInBar);
      if (q && q.tier_quotes && this.state.packageTier && q.tier_quotes[this.state.packageTier]) {
        const tq = q.tier_quotes[this.state.packageTier];
        if (withTax) {
          const totalTier = lang === 'fr' ? tq.range_total_fr : tq.range_total_en;
          if (totalTier) return totalTier;
          if (tq.subtotal_min_cents !== undefined && tq.tax_min && tq.tax_max) {
            return formatRange(
              (Number(tq.subtotal_min_cents) || 0) + (Number(tq.tax_min.total_cents) || 0),
              (Number(tq.subtotal_max_cents) || 0) + (Number(tq.tax_max.total_cents) || 0),
              lang
            );
          }
        }
        const tierRange = lang === 'fr' ? tq.range_before_tax_fr : tq.range_before_tax_en;
        if (tierRange) return tierRange;
        if (tq.subtotal_min_cents !== undefined) {
          return formatRange(tq.subtotal_min_cents, tq.subtotal_max_cents, lang);
        }
      }
      if (q && q.formatted) {
        const range = withTax
          ? (lang === 'fr' ? q.formatted.range_total_fr : q.formatted.range_total_en)
          : (lang === 'fr' ? q.formatted.range_before_tax_fr : q.formatted.range_before_tax_en);
        if (range) return range;
      }
      if (q && q.subtotal_min_cents !== undefined) {
        if (withTax && q.tax_min && q.tax_max) {
          return formatRange(
            (Number(q.subtotal_min_cents) || 0) + (Number(q.tax_min.total_cents) || 0),
            (Number(q.subtotal_max_cents) || 0) + (Number(q.tax_max.total_cents) || 0),
            lang
          );
        }
        return formatRange(q.subtotal_min_cents, q.subtotal_max_cents, lang);
      }
      const svc = this.getSelectedService();
      if (svc) {
        const base = Number(svc.base_cents) || 0;
        const spread = Number(svc.spread_pct) || 0;
        const factor = spread > 1 ? spread / 100 : spread;
        const max = Math.round(base * (1 + factor));
        if (withTax) {
          return formatRange(Math.round(base * 1.14975), Math.round(max * 1.14975), lang);
        }
        return formatRange(base, max, lang);
      }
      return '';
    }

    updateEstimatePill() {
      const pill = this.shadow.querySelector('[data-role="estimate-pill"]');
      if (!pill) return;
      const cfg = this.state.config || {};
      const revealMode = (cfg.branding && cfg.branding.reveal_mode) || 'instant';
      const lang = this.state.lang;
      const t = I18N[lang];

      if (revealMode !== 'instant') {
        pill.innerHTML = `
          <span class="dmtl-estimate-label">${ICONS.sparkles} ${escapeHtml(t.lockedEstimate)}</span>
        `;
        return;
      }

      const chargeTaxes = !(cfg.tax && cfg.tax.charge_taxes === false);
      const val = this.state.calculating ? t.calculating : this.getEstimateDisplayText();
      const taxSubLabel = this.state.showTaxesInBar && chargeTaxes ? t.withTax : t.beforeTax;
      const toggleBtnHtml = (!this.state.calculating && val && chargeTaxes)
        ? `<button type="button" class="dmtl-tax-toggle-btn" data-action="toggle-estimate-tax">${escapeHtml(this.state.showTaxesInBar ? t.taxToggleHide : t.taxToggleShow)}</button>`
        : '';
      pill.innerHTML = `
        <span class="dmtl-estimate-label">${ICONS.sparkles} ${escapeHtml(t.estimateLabel)}</span>
        <span style="display:inline-flex;align-items:center;flex-wrap:wrap;justify-content:flex-end;gap:2px;">
          <span class="dmtl-estimate-value">${escapeHtml(val || '—')}</span>
          ${!this.state.calculating && val ? `<span class="dmtl-estimate-sub">${escapeHtml(taxSubLabel)}</span>` : ''}
          ${toggleBtnHtml}
        </span>
      `;
    }

    updatePostalStatus() {
      const slot = this.shadow.querySelector('[data-role="postal-status"]');
      if (!slot) return;
      const lang = this.state.lang;
      const t = I18N[lang];

      if (this.state.postalChecking) {
        slot.innerHTML = `<div class="dmtl-status-card is-muted"><span>⏳</span><span>${escapeHtml(t.postalChecking)}</span></div>`;
        return;
      }
      if (this.state.postalError) {
        slot.innerHTML = `<div class="dmtl-status-card is-error"><span>⚠</span><span>${escapeHtml(this.state.postalError)}</span></div>`;
        return;
      }
      const info = this.state.postalInfo;
      if (!info) {
        slot.innerHTML = '';
        return;
      }
      if (!info.valid) {
        slot.innerHTML = `<div class="dmtl-status-card is-error"><span>⚠</span><span>${escapeHtml(t.postalInvalid)}</span></div>`;
        return;
      }
      const borough = lang === 'fr' ? (info.borough_fr || info.borough_en || '') : (info.borough_en || info.borough_fr || '');
      const region = lang === 'fr' ? (info.region_fr || info.region_en || '') : (info.region_en || info.region_fr || '');
      const zone = lang === 'fr' ? (info.zone_name_fr || info.zone_name_en || '') : (info.zone_name_en || info.zone_name_fr || '');
      const areaLabel = region && region !== borough ? region : zone;
      const place = [borough, areaLabel !== borough ? areaLabel : ''].filter(Boolean).join(' · ');

      if (info.serviced) {
        const surcharge = Number(info.surcharge_cents) > 0
          ? ` (+${formatMoney(info.surcharge_cents, lang)} ${t.postalSurcharge.toLowerCase()})`
          : '';
        slot.innerHTML = `
          <div class="dmtl-status-card is-success">
            <span>✓</span>
            <span><strong>${escapeHtml(place || info.normalized)}</strong> — ${escapeHtml(t.postalServiced)}${escapeHtml(surcharge)}</span>
          </div>
        `;
      } else {
        slot.innerHTML = `
          <div class="dmtl-status-card is-warn">
            <span>⚠</span>
            <span>${place ? `<strong>${escapeHtml(place)}</strong> — ` : ''}${escapeHtml(t.postalUnserviced)}</span>
          </div>
        `;
      }
    }

    renderStepBody() {
      const lang = this.state.lang;
      const t = I18N[lang];
      const cfg = this.state.config || {};
      const step = this.state.step;

      if (step === 1) {
        const services = Array.isArray(cfg.services) ? cfg.services : [];
        return `
          <h3 class="dmtl-step-title">${escapeHtml(t.step1Title)}</h3>
          <p class="dmtl-step-subtitle">${escapeHtml(t.step1Subtitle)}</p>
          <div class="dmtl-services-grid" role="radiogroup" aria-label="${escapeHtml(t.step1Title)}">
            ${services.map((svc) => {
              const selected = svc.id === this.state.serviceId;
              const name = lang === 'fr' ? (svc.name_fr || svc.name_en) : (svc.name_en || svc.name_fr);
              const desc = lang === 'fr' ? (svc.description_fr || svc.description_en || '') : (svc.description_en || svc.description_fr || '');
              return `
                <button type="button"
                  class="dmtl-service-card ${selected ? 'is-selected' : ''}"
                  data-action="select-service"
                  data-service-id="${escapeHtml(svc.id)}"
                  role="radio"
                  aria-checked="${selected ? 'true' : 'false'}">
                  <span class="dmtl-service-icon" aria-hidden="true">${escapeHtml(svc.icon || '✨')}</span>
                  <span class="dmtl-service-info">
                    <span class="dmtl-service-head">
                      <span class="dmtl-service-name">${escapeHtml(name)}</span>
                      <span class="dmtl-service-price">${escapeHtml(t.fromPrice)} ${escapeHtml(formatMoney(svc.base_cents, lang))}</span>
                    </span>
                    ${desc ? `<p class="dmtl-service-desc">${escapeHtml(desc)}</p>` : ''}
                  </span>
                </button>
              `;
            }).join('')}
          </div>
          <div data-role="error-slot">${this.state.validationError ? `<div class="dmtl-error-msg" role="alert">${escapeHtml(this.state.validationError)}</div>` : ''}</div>
        `;
      }

      if (step === 2) {
        const svc = this.getSelectedService();
        const fields = (svc && Array.isArray(svc.fields)) ? svc.fields : [];
        const addons = (svc && Array.isArray(svc.addons)) ? svc.addons : [];

        return `
          <h3 class="dmtl-step-title">${escapeHtml(t.step2Title)}</h3>
          <p class="dmtl-step-subtitle">${escapeHtml(t.step2Subtitle)}</p>

          ${fields.length === 0 && addons.length === 0 ? `<p class="dmtl-step-subtitle">${escapeHtml(t.noFieldsHint)}</p>` : ''}

          ${fields.map((f) => {
            const label = lang === 'fr' ? (f.label_fr || f.label_en || f.id) : (f.label_en || f.label_fr || f.id);
            const curVal = this.state.answers[f.id];

            if (f.type === 'select') {
              const opts = Array.isArray(f.options) ? f.options : [];
              return `
                <div class="dmtl-field-group">
                  <div class="dmtl-label-row">
                    <label class="dmtl-label">${escapeHtml(label)}</label>
                  </div>
                  <div class="dmtl-options-grid">
                    ${opts.map((opt, idx) => {
                      const val = this.getOptionValue(opt, idx);
                      const optLabel = this.getOptionLabel(opt, lang);
                      const isSel = String(curVal) === String(val);
                      return `
                        <button type="button"
                          class="dmtl-option-pill ${isSel ? 'is-selected' : ''}"
                          data-action="select-option"
                          data-field-id="${escapeHtml(f.id)}"
                          data-value="${escapeHtml(val)}"
                          aria-pressed="${isSel ? 'true' : 'false'}">
                          ${escapeHtml(optLabel)}
                        </button>
                      `;
                    }).join('')}
                  </div>
                </div>
              `;
            }

            if (f.type === 'number') {
              const min = f.min !== undefined ? Number(f.min) : 0;
              const max = f.max !== undefined ? Number(f.max) : 100;
              const stepVal = f.step !== undefined ? Number(f.step) : 1;
              const numVal = curVal !== undefined ? Number(curVal) : min;
              const unitLabel = lang === 'fr' ? (f.unit_label_fr || f.unit_label_en || '') : (f.unit_label_en || f.unit_label_fr || '');
              return `
                <div class="dmtl-field-group">
                  <div class="dmtl-label-row">
                    <label class="dmtl-label">${escapeHtml(label)}</label>
                    <span class="dmtl-unit-pill" data-role="num-pill-${escapeHtml(f.id)}">${escapeHtml(numVal)}${unitLabel ? ` ${escapeHtml(unitLabel)}` : ''}</span>
                  </div>
                  <div class="dmtl-number-box">
                    <div class="dmtl-stepper-row">
                      <button type="button" class="dmtl-step-btn" data-action="step-num" data-dir="-1" data-field-id="${escapeHtml(f.id)}" ${numVal <= min ? 'disabled' : ''} aria-label="Decrease">−</button>
                      <input type="range"
                        class="dmtl-range"
                        min="${escapeHtml(min)}"
                        max="${escapeHtml(max)}"
                        step="${escapeHtml(stepVal)}"
                        value="${escapeHtml(numVal)}"
                        data-action="range-num"
                        data-field-id="${escapeHtml(f.id)}"
                        aria-label="${escapeHtml(label)}">
                      <button type="button" class="dmtl-step-btn" data-action="step-num" data-dir="1" data-field-id="${escapeHtml(f.id)}" ${numVal >= max ? 'disabled' : ''} aria-label="Increase">+</button>
                    </div>
                    <div class="dmtl-range-limits">
                      <span>${escapeHtml(min)}${unitLabel ? ` ${escapeHtml(unitLabel)}` : ''}</span>
                      <span>${escapeHtml(max)}${unitLabel ? ` ${escapeHtml(unitLabel)}` : ''}</span>
                    </div>
                  </div>
                </div>
              `;
            }

            return `
              <div class="dmtl-field-group">
                <div class="dmtl-label-row">
                  <label class="dmtl-label">${escapeHtml(label)}</label>
                </div>
                <input type="text" class="dmtl-input" value="${escapeHtml(curVal || '')}" data-action="text-field" data-field-id="${escapeHtml(f.id)}">
              </div>
            `;
          }).join('')}

          ${addons.length > 0 ? `
            <div class="dmtl-field-group">
              <div class="dmtl-label-row">
                <span class="dmtl-label">${escapeHtml(t.addonsTitle)}</span>
              </div>
              <div class="dmtl-addons-list">
                ${addons.map((addon) => {
                  const isChecked = this.state.addons.includes(addon.id);
                  const aLabel = lang === 'fr' ? (addon.label_fr || addon.label_en) : (addon.label_en || addon.label_fr);
                  return `
                    <button type="button"
                      class="dmtl-addon-card ${isChecked ? 'is-selected' : ''}"
                      data-action="toggle-addon"
                      data-addon-id="${escapeHtml(addon.id)}"
                      role="checkbox"
                      aria-checked="${isChecked ? 'true' : 'false'}">
                      <span class="dmtl-addon-left">
                        <span class="dmtl-checkbox-visual">${isChecked ? ICONS.check : ''}</span>
                        <span class="dmtl-addon-label">${escapeHtml(aLabel)}</span>
                      </span>
                      <span class="dmtl-addon-price">+ ${escapeHtml(formatMoney(addon.price_cents, lang))}</span>
                    </button>
                  `;
                }).join('')}
              </div>
            </div>
          ` : ''}

          ${Array.isArray(cfg.tiers) && cfg.tiers.length > 0 ? `
            <div class="dmtl-tiers-section">
              <div class="dmtl-label-row">
                <span class="dmtl-label">${escapeHtml(t.tiersTitle)}</span>
              </div>
              <p class="dmtl-tiers-sub">${escapeHtml(t.tiersSubtitle)}</p>
              <div class="dmtl-tiers-grid" role="radiogroup" aria-label="${escapeHtml(t.tiersTitle)}">
                ${cfg.tiers.map((tier) => {
                  const isTierSel = this.state.packageTier === tier.id;
                  const badge = lang === 'fr' ? (tier.badge_fr || tier.badge_en || '') : (tier.badge_en || tier.badge_fr || '');
                  const tName = lang === 'fr' ? (tier.name_fr || tier.name_en || tier.id) : (tier.name_en || tier.name_fr || tier.id);
                  const rawPerks = lang === 'fr' ? (tier.perks_fr || tier.perks_en) : (tier.perks_en || tier.perks_fr);
                  const perks = Array.isArray(rawPerks)
                    ? rawPerks
                    : (typeof rawPerks === 'string' && rawPerks.trim() ? rawPerks.split('\n').map((s) => s.trim()).filter(Boolean) : []);
                  const tierPrice = this.getTierDisplayPrice(tier);
                  return `
                    <button type="button"
                      class="dmtl-tier-card ${isTierSel ? 'is-selected' : ''}"
                      data-action="select-tier"
                      data-tier-id="${escapeHtml(tier.id)}"
                      role="radio"
                      aria-checked="${isTierSel ? 'true' : 'false'}">
                      ${badge ? `<span class="dmtl-tier-badge">${escapeHtml(badge)}</span>` : ''}
                      <span class="dmtl-tier-name">${escapeHtml(tName)}</span>
                      <span class="dmtl-tier-price" data-role="tier-price-${escapeHtml(tier.id)}">${escapeHtml(tierPrice || '—')}</span>
                      ${perks.length > 0 ? `
                        <ul class="dmtl-tier-perks">
                          ${perks.map((perk) => `<li><span class="dmtl-tier-perk-check">✓</span><span>${escapeHtml(perk)}</span></li>`).join('')}
                        </ul>
                      ` : ''}
                    </button>
                  `;
                }).join('')}
              </div>
            </div>
          ` : ''}
        `;
      }

      if (step === 3) {
        const tfKeys = ['urgent', 'this_week', 'this_month', 'flexible'];
        return `
          <h3 class="dmtl-step-title">${escapeHtml(t.step3Title)}</h3>
          <p class="dmtl-step-subtitle">${escapeHtml(t.step3Subtitle)}</p>

          <div class="dmtl-field-group">
            <div class="dmtl-label-row">
              <label class="dmtl-label" data-for="postal">${escapeHtml(t.postalLabel)}</label>
            </div>
            <input type="text"
              class="dmtl-input dmtl-input-postal"
              data-input="postal"
              maxlength="7"
              autocomplete="postal-code"
              placeholder="${escapeHtml(t.postalPlaceholder)}"
              value="${escapeHtml(this.state.postalCode)}">
            <div data-role="postal-status"></div>
          </div>

          <div class="dmtl-field-group">
            <div class="dmtl-label-row">
              <span class="dmtl-label">${escapeHtml(t.timeframeLabel)}</span>
            </div>
            <div class="dmtl-timeframe-grid">
              ${tfKeys.map((key) => {
                const item = t.timeframes[key];
                const isSel = this.state.timeframe === key;
                return `
                  <button type="button"
                    class="dmtl-timeframe-btn ${isSel ? 'is-selected' : ''}"
                    data-action="select-timeframe"
                    data-timeframe="${escapeHtml(key)}"
                    aria-pressed="${isSel ? 'true' : 'false'}">
                    <span class="dmtl-tf-title">${escapeHtml(item.label)}</span>
                    <span class="dmtl-tf-desc">${escapeHtml(item.desc)}</span>
                  </button>
                `;
              }).join('')}
            </div>
          </div>

          <div class="dmtl-field-group" data-role="photo-zone">
            ${this.renderPhotoZoneHtml()}
          </div>

          <div data-role="error-slot">${this.state.validationError ? `<div class="dmtl-error-msg" role="alert">${escapeHtml(this.state.validationError)}</div>` : ''}</div>
        `;
      }

      if (step === 4) {
        const consentText = (cfg.consent && (lang === 'fr' ? (cfg.consent.fr || cfg.consent.en) : (cfg.consent.en || cfg.consent.fr))) || t.defaultConsent;
        return `
          <h3 class="dmtl-step-title">${escapeHtml(t.step4Title)}</h3>
          <p class="dmtl-step-subtitle">${escapeHtml(t.step4Subtitle)}</p>
          <div class="dmtl-privacy-strip">${escapeHtml(t.privacyNote)}</div>
          ${cfg.public_demo ? `<div class="dmtl-demo-notice" role="note">${escapeHtml(t.publicDemoNotice)}</div>` : ''}

          <div class="dmtl-field-group">
            <label class="dmtl-label" style="margin-bottom:6px">${escapeHtml(t.nameLabel)} *</label>
            <input type="text" class="dmtl-input" data-input="name" autocomplete="name" placeholder="${escapeHtml(t.namePlaceholder)}" value="${escapeHtml(this.state.customerName)}">
          </div>

          <div class="dmtl-form-grid dmtl-field-group">
            <div>
              <label class="dmtl-label" style="margin-bottom:6px">${escapeHtml(t.emailLabel)} *</label>
              <input type="email" class="dmtl-input" data-input="email" autocomplete="email" placeholder="${escapeHtml(t.emailPlaceholder)}" value="${escapeHtml(this.state.customerEmail)}">
            </div>
            <div>
              <label class="dmtl-label" style="margin-bottom:6px">${escapeHtml(t.phoneLabel)} *</label>
              <input type="tel" class="dmtl-input" data-input="phone" autocomplete="tel" placeholder="${escapeHtml(t.phonePlaceholder)}" value="${escapeHtml(this.state.customerPhone)}">
            </div>
          </div>

          <div class="dmtl-field-group">
            <label class="dmtl-label" style="margin-bottom:6px">${escapeHtml(t.notesLabel)}</label>
            <textarea class="dmtl-textarea" data-input="notes" placeholder="${escapeHtml(t.notesPlaceholder)}">${escapeHtml(this.state.notes)}</textarea>
          </div>

          <input type="text" class="dmtl-hp" data-input="honeypot" tabindex="-1" autocomplete="off" aria-hidden="true" value="${escapeHtml(this.state.honeypot)}">

          <label class="dmtl-consent-box">
            <input type="checkbox" data-input="consent" ${this.state.consentGranted ? 'checked' : ''}>
            <span class="dmtl-consent-text">${escapeHtml(consentText)}</span>
          </label>
          <div class="dmtl-legal-links">
            <a href="${escapeHtml(this.apiBase)}/privacy${lang === 'en' ? '#en' : ''}" target="_blank" rel="noopener">${escapeHtml(t.privacyLink)}</a>
            · <a href="${escapeHtml(this.apiBase)}/terms${lang === 'en' ? '#en' : ''}" target="_blank" rel="noopener">${escapeHtml(t.termsLink)}</a>
          </div>

          <div data-role="error-slot">${this.state.validationError ? `<div class="dmtl-error-msg" role="alert">${escapeHtml(this.state.validationError)}</div>` : ''}</div>
        `;
      }

      // Step 5: Confirmation
      const res = this.state.leadResult || {};
      const quote = res.quote || this.state.quote || {};
      const fmt = quote.formatted || {};
      const chargeTaxes = quote.charge_taxes !== undefined ? Boolean(quote.charge_taxes) : Boolean(cfg.tax && cfg.tax.charge_taxes);
      const subtotalStr = (lang === 'fr' ? fmt.range_before_tax_fr : fmt.range_before_tax_en)
        || formatRange(quote.subtotal_min_cents, quote.subtotal_max_cents, lang);
      const tpsStr = (lang === 'fr' ? fmt.tps_range_fr : fmt.tps_range_en)
        || (quote.tax_min && quote.tax_max ? formatRange(quote.tax_min.tps_cents, quote.tax_max.tps_cents, lang) : '');
      const tvqStr = (lang === 'fr' ? fmt.tvq_range_fr : fmt.tvq_range_en)
        || (quote.tax_min && quote.tax_max ? formatRange(quote.tax_min.tvq_cents, quote.tax_max.tvq_cents, lang) : '');
      const totalStr = (lang === 'fr' ? fmt.range_total_fr : fmt.range_total_en)
        || (quote.tax_min && quote.tax_max
          ? formatRange((quote.subtotal_min_cents || 0) + (quote.tax_min.total_cents || 0), (quote.subtotal_max_cents || 0) + (quote.tax_max.total_cents || 0), lang)
          : subtotalStr);

      const lineItems = Array.isArray(quote.line_items) ? quote.line_items : [];
      const telCleaned = sanitizeTel(cfg.phone);
      const bookingUrl = sanitizeUrl(cfg.booking_url);
      const quotePdfUrl = sanitizeUrl(res.quote_pdf_url);
      const tpsNum = cfg.tax && cfg.tax.tps_number;
      const tvqNum = cfg.tax && cfg.tax.tvq_number;
      const tierId = res.package_tier || quote.package_tier || this.state.packageTier;
      const tiersList = Array.isArray(cfg.tiers) ? cfg.tiers : [];
      const matchedTier = tiersList.find((tr) => tr.id === tierId);
      const tierDisplayName = matchedTier
        ? (lang === 'fr' ? (matchedTier.name_fr || matchedTier.name_en) : (matchedTier.name_en || matchedTier.name_fr))
        : (t.tierNames[tierId] || tierId);
      const photoCount = Array.isArray(res.photos) ? res.photos.length : (this.state.photos ? this.state.photos.length : 0);

      return `
        <div class="dmtl-confirm-hero">
          <div class="dmtl-confirm-icon">${ICONS.checkBig}</div>
          <h3 class="dmtl-step-title">${escapeHtml(t.confirmedTitle)}</h3>
          <p class="dmtl-step-subtitle" style="margin-bottom:0">${escapeHtml(t.confirmedSubtitle)}</p>
          ${res.reference ? `<div class="dmtl-ref-pill">${escapeHtml(t.referenceLabel)} : ${escapeHtml(res.reference)}</div>` : ''}
          ${(tierDisplayName || photoCount > 0) ? `
            <div class="dmtl-confirm-meta">
              ${tierDisplayName ? `<span class="dmtl-meta-chip">★ ${escapeHtml(t.packageLabel)} : ${escapeHtml(tierDisplayName)}</span>` : ''}
              ${photoCount > 0 ? `<span class="dmtl-meta-chip">📷 ${escapeHtml(photoCount)} ${escapeHtml(t.photosCountConfirm)}</span>` : ''}
            </div>
          ` : ''}
        </div>

        <div class="dmtl-quote-summary">
          ${lineItems.length > 0 ? `
            <div style="font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:0.04em;color:var(--dmtl-text-subtle);margin-bottom:6px">${escapeHtml(t.lineItemsTitle)}</div>
            ${lineItems.map((item) => {
              const iLabel = lang === 'fr' ? (item.label_fr || item.label_en) : (item.label_en || item.label_fr);
              return `<div class="dmtl-summary-row"><span>${escapeHtml(iLabel)}</span><strong>${escapeHtml(formatMoney(item.amount_cents, lang))}</strong></div>`;
            }).join('')}
            <div class="dmtl-summary-divider"></div>
          ` : ''}

          <div class="dmtl-summary-row">
            <span>${escapeHtml(t.subtotalLabel)}</span>
            <strong>${escapeHtml(subtotalStr)}</strong>
          </div>

          ${chargeTaxes ? `
            <div class="dmtl-summary-row">
              <span>${escapeHtml(t.tpsLabel)}</span>
              <span>${escapeHtml(tpsStr)}</span>
            </div>
            <div class="dmtl-summary-row">
              <span>${escapeHtml(t.tvqLabel)}</span>
              <span>${escapeHtml(tvqStr)}</span>
            </div>
            <div class="dmtl-summary-divider"></div>
            <div class="dmtl-summary-total">
              <span>${escapeHtml(t.totalTtcLabel)}</span>
              <span>${escapeHtml(totalStr)}</span>
            </div>
            ${(tpsNum || tvqNum) ? `
              <div class="dmtl-tax-numbers">
                ${tpsNum ? `TPS: ${escapeHtml(tpsNum)}` : ''}${tpsNum && tvqNum ? ' · ' : ''}${tvqNum ? `TVQ: ${escapeHtml(tvqNum)}` : ''}
              </div>
            ` : ''}
          ` : `
            <div class="dmtl-summary-divider"></div>
            <div class="dmtl-summary-total">
              <span>${escapeHtml(t.subtotalLabel)}</span>
              <span>${escapeHtml(subtotalStr)}</span>
            </div>
            <div class="dmtl-tax-numbers">${escapeHtml(t.taxExemptNote)}</div>
          `}
        </div>

        <div class="dmtl-status-card is-success">
          <span>✓</span>
          <span>${escapeHtml(t.emailSentPrefix)} <strong>${escapeHtml(this.state.customerEmail)}</strong>.</span>
        </div>

        <div class="dmtl-cta-row">
          ${quotePdfUrl ? `<a class="dmtl-btn dmtl-btn-primary dmtl-btn-pdf" href="${escapeHtml(quotePdfUrl)}" target="_blank" rel="noopener noreferrer">📄 ${escapeHtml(t.viewPdfQuote)}</a>` : ''}
          ${telCleaned ? `<a class="dmtl-btn dmtl-btn-secondary" href="tel:${escapeHtml(telCleaned)}">${ICONS.phone} ${escapeHtml(t.callNow)} ${escapeHtml(cfg.phone)}</a>` : ''}
          ${bookingUrl ? `<a class="dmtl-btn dmtl-btn-primary" href="${escapeHtml(bookingUrl)}" target="_blank" rel="noopener noreferrer">${ICONS.calendar} ${escapeHtml(t.bookNow)}</a>` : ''}
          <button type="button" class="dmtl-btn dmtl-btn-secondary" data-action="reset-wizard">${escapeHtml(t.newQuote)}</button>
        </div>
      `;
    }

    renderCardHtml() {
      const lang = this.state.lang;
      const t = I18N[lang];
      const cfg = this.state.config;

      if (this.state.loading) {
        return `
          <div class="dmtl-card">
            <div class="dmtl-center-box">
              <div class="dmtl-spinner"></div>
              <div>${escapeHtml(t.loadingConfig)}</div>
            </div>
          </div>
        `;
      }

      if (this.state.loadError || !cfg) {
        return `
          <div class="dmtl-card">
            <div class="dmtl-center-box">
              <div style="font-weight:700;color:var(--dmtl-text);margin-bottom:4px">${escapeHtml(t.loadErrorTitle)}</div>
              <div style="font-size:13px;margin-bottom:14px">${escapeHtml(t.loadErrorBody)}</div>
              <button type="button" class="dmtl-btn dmtl-btn-primary" style="margin-left:0" data-action="retry-load">${escapeHtml(t.retry)}</button>
            </div>
          </div>
        `;
      }

      const branding = cfg.branding || {};
      const bizName = lang === 'en'
        ? (cfg.name_en || cfg.business_name || cfg.name_fr || this.tenant)
        : (cfg.name_fr || cfg.business_name || cfg.name_en || this.tenant);
      const logoText = branding.logo_text || (bizName || 'DM').slice(0, 2).toUpperCase();
      const headline = lang === 'fr'
        ? (branding.headline_fr || branding.headline_en || t.defaultHeadline)
        : (branding.headline_en || branding.headline_fr || t.defaultHeadline);
      const step = this.state.step;
      const progressPct = step >= 5 ? 100 : Math.round((step / 4) * 100);

      const trustBadges = [];
      if (branding.insured_badge !== false) {
        trustBadges.push(`✓ ${escapeHtml(t.insuredBadge)}`);
      }
      if (branding.rbq_number && String(branding.rbq_number).trim()) {
        trustBadges.push(`RBQ ${escapeHtml(String(branding.rbq_number).trim())}`);
      }
      const slaText = lang === 'fr'
        ? (branding.response_sla_fr || branding.response_sla_en || '')
        : (branding.response_sla_en || branding.response_sla_fr || '');
      if (slaText && String(slaText).trim()) {
        trustBadges.push(`⚡ ${escapeHtml(String(slaText).trim())}`);
      }

      return `
        <div class="dmtl-card">
          <div class="dmtl-header">
            <div class="dmtl-header-top">
              <div class="dmtl-brand">
                <div class="dmtl-logo">${escapeHtml(logoText)}</div>
                <div class="dmtl-brand-text">
                  <h2 class="dmtl-business-name">${escapeHtml(bizName || this.tenant)}</h2>
                  <p class="dmtl-headline">${escapeHtml(headline)}</p>
                </div>
              </div>
              <div class="dmtl-header-actions">
                <div class="dmtl-lang-toggle" role="group" aria-label="Language">
                  <button type="button" class="dmtl-lang-btn ${lang === 'fr' ? 'is-active' : ''}" data-action="set-lang" data-lang="fr" aria-pressed="${lang === 'fr'}">FR</button>
                  <button type="button" class="dmtl-lang-btn ${lang === 'en' ? 'is-active' : ''}" data-action="set-lang" data-lang="en" aria-pressed="${lang === 'en'}">EN</button>
                </div>
                ${this.mode === 'floating' ? `
                  <button type="button" class="dmtl-close-btn" data-action="close-modal" aria-label="${escapeHtml(t.closeModal)}">${ICONS.close}</button>
                ` : ''}
              </div>
            </div>

            ${trustBadges.length > 0 ? `
              <div class="dmtl-trust-strip">
                ${trustBadges.map((badge) => `<span class="dmtl-trust-badge">${badge}</span>`).join('')}
              </div>
            ` : ''}

            ${step <= 4 ? `
              <div class="dmtl-progress-wrap">
                <div class="dmtl-steps-row">
                  ${t.steps.map((label, idx) => {
                    const num = idx + 1;
                    const isActive = step === num;
                    const isDone = step > num;
                    const clickable = num < step;
                    return `
                      <button type="button"
                        class="dmtl-step-tab ${isActive ? 'is-active' : ''} ${isDone ? 'is-done' : ''} ${clickable ? 'is-clickable' : ''}"
                        ${clickable ? `data-action="goto-step" data-step="${num}"` : 'disabled'}>
                        <span class="dmtl-step-num">${isDone ? '✓' : num}</span>
                        <span class="dmtl-step-label">${escapeHtml(label)}</span>
                      </button>
                    `;
                  }).join('')}
                </div>
                <div class="dmtl-progress-track">
                  <div class="dmtl-progress-fill" style="width:${progressPct}%"></div>
                </div>
              </div>

              ${this.state.serviceId ? `<div class="dmtl-estimate-bar" data-role="estimate-pill"></div>` : ''}
            ` : ''}
          </div>

          <div class="dmtl-body">
            ${this.renderStepBody()}
          </div>

          ${step <= 4 ? `
            <div class="dmtl-footer">
              ${step > 1 ? `<button type="button" class="dmtl-btn dmtl-btn-secondary" data-action="prev-step">← ${escapeHtml(t.back)}</button>` : '<span></span>'}
              ${step < 4
                ? `<button type="button" class="dmtl-btn dmtl-btn-primary" data-action="next-step">${escapeHtml(t.next)} →</button>`
                : `<button type="button" class="dmtl-btn dmtl-btn-primary" data-action="submit-lead" ${this.state.submitting ? 'disabled' : ''}>${escapeHtml(this.state.submitting ? t.submitting : t.submit)}</button>`
              }
            </div>
          ` : ''}

          ${branding.hide_branding !== true ? `<div class="dmtl-powered">${escapeHtml(t.poweredBy)}</div>` : ''}
        </div>
      `;
    }

    render() {
      if (this._destroyed) return;
      const cfg = this.state.config || {};
      const branding = cfg.branding || {};
      const isDark = branding.theme === 'dark';
      const primary = sanitizeColor(branding.primary_color, DEFAULT_PRIMARY);
      const accent = sanitizeColor(branding.accent_color, DEFAULT_ACCENT);
      const primaryText = getContrastText(primary);
      const primaryInk = isDark ? getLuminousHex(primary, accent) : primary;
      const primarySoft = rgbaFromHex(primary, isDark ? 0.18 : 0.10, isDark ? 'rgba(20, 184, 166, 0.18)' : 'rgba(15, 118, 110, 0.10)');
      const primaryBorder = rgbaFromHex(primary, isDark ? 0.45 : 0.30, isDark ? 'rgba(20, 184, 166, 0.45)' : 'rgba(15, 118, 110, 0.30)');
      const radii = getRadiusTokens(branding.radius);
      const lang = this.state.lang;
      const t = I18N[lang];
      const positionLeft = branding.position === 'bottom-left';
      const launcherLabel = lang === 'fr'
        ? (branding.launcher_label_fr || branding.launcher_label_en || t.defaultLauncher)
        : (branding.launcher_label_en || branding.launcher_label_fr || t.defaultLauncher);

      let contentHtml = '';
      if (this.mode === 'floating') {
        contentHtml = `
          <button type="button"
            class="dmtl-launcher ${positionLeft ? 'is-left' : ''}"
            data-action="open-modal"
            aria-haspopup="dialog"
            aria-expanded="${this.state.isOpen ? 'true' : 'false'}">
            <span class="dmtl-launcher-pulse" aria-hidden="true"></span>
            <span class="dmtl-launcher-badge" aria-hidden="true">${ICONS.sparkles}</span>
            <span>${escapeHtml(launcherLabel)}</span>
            <span class="dmtl-launcher-sub">${escapeHtml(t.launcherTeaser)}</span>
          </button>
          ${this.state.isOpen ? `
            <div class="dmtl-backdrop" data-action="backdrop-close" role="presentation">
              <div class="dmtl-modal-shell" role="dialog" aria-modal="true" aria-label="${escapeHtml(cfg.business_name || 'DevisMTL')}">
                ${this.renderCardHtml()}
              </div>
            </div>
          ` : ''}
        `;
      } else {
        contentHtml = this.renderCardHtml();
      }

      const styleVars = `
        --dmtl-primary: ${primary};
        --dmtl-accent: ${accent};
        --dmtl-primary-ink: ${primaryInk};
        --dmtl-primary-text: ${primaryText};
        --dmtl-primary-soft: ${primarySoft};
        --dmtl-primary-border: ${primaryBorder};
        --dmtl-radius: ${radii.base};
        --dmtl-radius-card: ${radii.card};
        --dmtl-radius-md: ${radii.md};
        --dmtl-radius-sm: ${radii.sm};
      `;

      this.shadow.innerHTML = `
        <style>${getShadowStyles()}</style>
        <div class="dmtl-root ${isDark ? 'is-dark' : ''}" style="${styleVars}">
          ${contentHtml}
        </div>
      `;

      this.bindEvents();
      this.updateEstimatePill();
      if (this.state.step === 3) {
        this.updatePostalStatus();
      }
    }

    bindEvents() {
      const root = this.shadow.querySelector('.dmtl-root');
      if (!root) return;

      root.addEventListener('click', (e) => {
        const target = e.target.closest('[data-action]');
        if (!target) return;
        const action = target.getAttribute('data-action');

        if (action === 'backdrop-close' && e.target === target) {
          this.close();
          return;
        }
        if (action === 'open-modal') {
          this.open();
        } else if (action === 'close-modal') {
          this.close();
        } else if (action === 'retry-load') {
          this.loadConfig();
        } else if (action === 'set-lang') {
          this.setLang(target.getAttribute('data-lang'));
        } else if (action === 'toggle-estimate-tax') {
          this.state.showTaxesInBar = !this.state.showTaxesInBar;
          this.updateEstimatePill();
        } else if (action === 'goto-step') {
          this.goToStep(Number(target.getAttribute('data-step')));
        } else if (action === 'prev-step') {
          this.goToStep(this.state.step - 1);
        } else if (action === 'next-step') {
          this.goToStep(this.state.step + 1);
        } else if (action === 'submit-lead') {
          this.submitLead();
        } else if (action === 'reset-wizard') {
          this.resetWizard();
        } else if (action === 'select-service') {
          this.state.validationError = null;
          this.selectService(target.getAttribute('data-service-id'));
        } else if (action === 'select-option') {
          const fieldId = target.getAttribute('data-field-id');
          const value = target.getAttribute('data-value');
          this.state.answers[fieldId] = value;
          const siblings = root.querySelectorAll(`[data-action="select-option"][data-field-id="${cssEscape(fieldId)}"]`);
          siblings.forEach((btn) => {
            const match = btn.getAttribute('data-value') === value;
            btn.classList.toggle('is-selected', match);
            btn.setAttribute('aria-pressed', match ? 'true' : 'false');
          });
          this.scheduleCalculate(120);
        } else if (action === 'step-num') {
          const fieldId = target.getAttribute('data-field-id');
          const dir = Number(target.getAttribute('data-dir')) || 1;
          this.adjustNumberField(fieldId, dir);
        } else if (action === 'toggle-addon') {
          const addonId = target.getAttribute('data-addon-id');
          const idx = this.state.addons.indexOf(addonId);
          if (idx >= 0) {
            this.state.addons.splice(idx, 1);
          } else {
            this.state.addons.push(addonId);
          }
          const isSel = this.state.addons.includes(addonId);
          target.classList.toggle('is-selected', isSel);
          target.setAttribute('aria-checked', isSel ? 'true' : 'false');
          const box = target.querySelector('.dmtl-checkbox-visual');
          if (box) box.innerHTML = isSel ? ICONS.check : '';
          this.scheduleCalculate(120);
        } else if (action === 'select-timeframe') {
          const tf = target.getAttribute('data-timeframe');
          this.state.timeframe = tf;
          root.querySelectorAll('[data-action="select-timeframe"]').forEach((btn) => {
            const match = btn.getAttribute('data-timeframe') === tf;
            btn.classList.toggle('is-selected', match);
            btn.setAttribute('aria-pressed', match ? 'true' : 'false');
          });
        } else if (action === 'select-tier') {
          this.selectPackageTier(target.getAttribute('data-tier-id'));
        } else if (action === 'trigger-photo-upload') {
          if (e.target && e.target.tagName === 'INPUT') return;
          const fileInput = root.querySelector('[data-input="photo-file"]');
          if (fileInput) fileInput.click();
        } else if (action === 'remove-photo') {
          const idx = Number(target.getAttribute('data-photo-idx'));
          if (!Number.isNaN(idx) && idx >= 0 && idx < this.state.photos.length) {
            this.state.photos.splice(idx, 1);
            this.updatePhotoZone();
          }
        }
      });

      root.addEventListener('keydown', (e) => {
        if ((e.key === 'Enter' || e.key === ' ') && e.target && e.target.getAttribute('data-action') === 'trigger-photo-upload') {
          e.preventDefault();
          const fileInput = root.querySelector('[data-input="photo-file"]');
          if (fileInput) fileInput.click();
        }
      });

      root.addEventListener('dragover', (e) => {
        const dz = e.target && e.target.closest ? e.target.closest('[data-role="photo-dropzone"]') : null;
        if (dz) {
          e.preventDefault();
          dz.classList.add('is-dragover');
        }
      });

      root.addEventListener('dragleave', (e) => {
        const dz = e.target && e.target.closest ? e.target.closest('[data-role="photo-dropzone"]') : null;
        if (dz) {
          dz.classList.remove('is-dragover');
        }
      });

      root.addEventListener('drop', (e) => {
        const dz = e.target && e.target.closest ? e.target.closest('[data-role="photo-dropzone"]') : null;
        if (dz) {
          e.preventDefault();
          dz.classList.remove('is-dragover');
          const files = e.dataTransfer && e.dataTransfer.files;
          if (files && files.length > 0) {
            this.handlePhotoFiles(files);
          }
        }
      });

      root.addEventListener('input', (e) => {
        const el = e.target;
        const action = el.getAttribute('data-action');
        const inputKey = el.getAttribute('data-input');

        if (action === 'range-num') {
          const fieldId = el.getAttribute('data-field-id');
          this.setNumberField(fieldId, Number(el.value));
        } else if (action === 'text-field') {
          const fieldId = el.getAttribute('data-field-id');
          this.state.answers[fieldId] = el.value;
          this.scheduleCalculate(220);
        } else if (inputKey === 'postal') {
          const formatted = formatPostalInput(el.value);
          el.value = formatted;
          this.state.postalCode = formatted;
          this.state.validationError = null;
          this.renderErrorBanner();
          this.schedulePostalCheck(220);
        } else if (inputKey === 'name') {
          this.state.customerName = el.value;
        } else if (inputKey === 'email') {
          this.state.customerEmail = el.value;
        } else if (inputKey === 'phone') {
          this.state.customerPhone = el.value;
        } else if (inputKey === 'notes') {
          this.state.notes = el.value;
        } else if (inputKey === 'honeypot') {
          this.state.honeypot = el.value;
        }
      });

      root.addEventListener('change', (e) => {
        const el = e.target;
        const inputKey = el.getAttribute('data-input');
        if (inputKey === 'consent') {
          this.state.consentGranted = Boolean(el.checked);
          if (this.state.consentGranted && this.state.validationError) {
            this.state.validationError = null;
            this.renderErrorBanner();
          }
        } else if (inputKey === 'phone') {
          const formatted = formatQuebecPhone(el.value);
          if (formatted) {
            el.value = formatted;
            this.state.customerPhone = formatted;
          }
        } else if (inputKey === 'postal') {
          this.runPostalCheck();
        } else if (inputKey === 'photo-file') {
          const files = el.files;
          if (files && files.length > 0) {
            this.handlePhotoFiles(files);
          }
          el.value = '';
        }
      });
    }

    adjustNumberField(fieldId, dir) {
      const svc = this.getSelectedService();
      const field = svc && Array.isArray(svc.fields) ? svc.fields.find((f) => f.id === fieldId) : null;
      if (!field) return;
      const min = field.min !== undefined ? Number(field.min) : 0;
      const max = field.max !== undefined ? Number(field.max) : 100;
      const stepVal = field.step !== undefined ? Number(field.step) : 1;
      const current = this.state.answers[fieldId] !== undefined ? Number(this.state.answers[fieldId]) : min;
      const next = Math.max(min, Math.min(max, current + dir * stepVal));
      this.setNumberField(fieldId, next);
      const rangeEl = this.shadow.querySelector(`[data-action="range-num"][data-field-id="${cssEscape(fieldId)}"]`);
      if (rangeEl) rangeEl.value = String(next);
    }

    setNumberField(fieldId, val) {
      const svc = this.getSelectedService();
      const field = svc && Array.isArray(svc.fields) ? svc.fields.find((f) => f.id === fieldId) : null;
      if (!field) return;
      const min = field.min !== undefined ? Number(field.min) : 0;
      const max = field.max !== undefined ? Number(field.max) : 100;
      const clamped = Math.max(min, Math.min(max, val));
      this.state.answers[fieldId] = clamped;

      const unitLabel = this.state.lang === 'fr'
        ? (field.unit_label_fr || field.unit_label_en || '')
        : (field.unit_label_en || field.unit_label_fr || '');
      const pill = this.shadow.querySelector(`[data-role="num-pill-${cssEscape(fieldId)}"]`);
      if (pill) pill.textContent = `${clamped}${unitLabel ? ` ${unitLabel}` : ''}`;

      const decBtn = this.shadow.querySelector(`[data-action="step-num"][data-dir="-1"][data-field-id="${cssEscape(fieldId)}"]`);
      const incBtn = this.shadow.querySelector(`[data-action="step-num"][data-dir="1"][data-field-id="${cssEscape(fieldId)}"]`);
      if (decBtn) decBtn.disabled = clamped <= min;
      if (incBtn) incBtn.disabled = clamped >= max;

      this.scheduleCalculate(150);
    }
  }

  // Registry to prevent duplicate floating launchers or leaked mounts
  const inlineInstances = new WeakMap();
  const floatingInstances = new Map();
  const allInstances = new Set();

  function resolveTarget(targetEl) {
    if (!targetEl) return null;
    if (typeof targetEl === 'string') return document.querySelector(targetEl);
    return targetEl;
  }

  function mount(targetEl, options = {}) {
    const el = resolveTarget(targetEl);
    const mode = options.mode || (el ? 'inline' : 'floating');
    const tenant = options.tenant || (el && el.getAttribute && el.getAttribute('data-tenant')) || '';
    const lang = options.lang || (el && el.getAttribute && el.getAttribute('data-lang')) || null;
    const apiBase = resolveApiBase(el, CURRENT_SCRIPT, options.apiBase);

    if (mode === 'inline') {
      if (!el) return null;
      const prev = inlineInstances.get(el);
      if (prev) {
        prev.destroy();
        allInstances.delete(prev);
        inlineInstances.delete(el);
      }
      const inst = new DevisMTLInstance({
        tenant,
        mode: 'inline',
        targetEl: el,
        lang,
        apiBase,
        sourceChannel: options.sourceChannel || null,
        configOverride: options.configOverride || null,
        onTelemetry: options.onTelemetry || null
      });
      inlineInstances.set(el, inst);
      allInstances.add(inst);
      return inst;
    }

    // Floating mode: replace any prior floating launcher so duplicate floating buttons never leak
    for (const [prevKey, prevFloating] of floatingInstances.entries()) {
      prevFloating.destroy();
      allInstances.delete(prevFloating);
      floatingInstances.delete(prevKey);
    }
    const key = tenant || '__default__';
    const inst = new DevisMTLInstance({
      tenant,
      mode: 'floating',
      targetEl: null,
      lang,
      apiBase,
      sourceChannel: options.sourceChannel || null,
      configOverride: options.configOverride || null,
      onTelemetry: options.onTelemetry || null
    });
    floatingInstances.set(key, inst);
    allInstances.add(inst);
    return inst;
  }

  function open(tenant) {
    if (tenant && floatingInstances.has(tenant)) {
      floatingInstances.get(tenant).open();
      return;
    }
    for (const inst of floatingInstances.values()) {
      if (!tenant || inst.tenant === tenant) {
        inst.open();
        return;
      }
    }
  }

  function close(tenant) {
    for (const inst of floatingInstances.values()) {
      if (!tenant || inst.tenant === tenant) {
        inst.close();
      }
    }
  }

  function setLang(lang, tenant) {
    for (const inst of allInstances) {
      if (!tenant || inst.tenant === tenant) {
        inst.setLang(lang);
      }
    }
  }

  function init() {
    const inlineNodes = document.querySelectorAll('[data-devis-mtl-inline]');
    inlineNodes.forEach((node) => {
      if (!inlineInstances.has(node)) {
        const tenant = node.getAttribute('data-tenant');
        if (tenant) {
          mount(node, { tenant, mode: 'inline' });
        }
      }
    });

    if (CURRENT_SCRIPT) {
      const scriptTenant = CURRENT_SCRIPT.getAttribute('data-tenant');
      const scriptMode = CURRENT_SCRIPT.getAttribute('data-mode');
      const scriptLang = CURRENT_SCRIPT.getAttribute('data-lang');
      if (scriptTenant && !CURRENT_SCRIPT.__dmtlMounted) {
        CURRENT_SCRIPT.__dmtlMounted = true;
        if (scriptMode === 'inline') {
          const wrapper = document.createElement('div');
          wrapper.setAttribute('data-devis-mtl-inline', '');
          wrapper.setAttribute('data-tenant', scriptTenant);
          CURRENT_SCRIPT.parentNode.insertBefore(wrapper, CURRENT_SCRIPT.nextSibling);
          mount(wrapper, { tenant: scriptTenant, mode: 'inline', lang: scriptLang });
        } else {
          mount(null, { tenant: scriptTenant, mode: 'floating', lang: scriptLang });
        }
      }
    }
  }

  window.DevisMTL = {
    init,
    mount,
    open,
    close,
    setLang
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init, { once: true });
  } else {
    init();
  }
})();
