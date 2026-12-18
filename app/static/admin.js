(() => {
  'use strict';

  const DEMO_EMAIL = 'admin@devismtl.ca';
  const DEMO_PASS = 'Montreal2026!';
  const VALID_STATUSES = ['new', 'contacted', 'quoted', 'booked', 'lost'];

  const ZONE_LABELS = {
    montreal_island: { fr: 'Île de Montréal', en: 'Island of Montreal' },
    laval: { fr: 'Laval', en: 'Laval' },
    south_shore: { fr: 'Rive-Sud & Montérégie', en: 'South Shore & Montérégie' },
    north_shore: { fr: 'Rive-Nord & Couronne', en: 'North Shore & Outer Ring' },
    quebec_regions: { fr: 'Partout au Québec', en: 'All Quebec Regions' },
    outside_area: { fr: 'Hors Québec', en: 'Outside Quebec' }
  };

  const I18N = {
    fr: {
      login_title: 'Connexion à votre espace SaaS',
      login_sub: 'Gérez vos clients montréalais, soumissions, tarifs TPS/TVQ et suivis automatisés.',
      login_email_label: 'Courriel',
      login_pass_label: 'Mot de passe',
      login_btn: 'Se connecter',
      demo_signin: 'Connexion démo (1 clic)',
      prod_warning: 'Note de sécurité : ces identifiants servent uniquement à la démonstration. Modifiez le mot de passe et DEVISMTL_SECRET_KEY avant la mise en production.',
      new_tenant_btn: '+ Nouveau client',
      quick_quote: 'Page directe ↗',
      quick_sim: 'Simulateur ↗',
      quick_promo: 'Promo & Pubs ↗',
      quick_lab: 'Labo compatibilité ↗',
      logout_btn: 'Déconnexion',
      tab_overview: 'Tableau de bord',
      tab_leads: 'Leads & Pipeline',
      tab_pricing: 'Services & Tarifs',
      tab_followups: 'Suivis automatisés',
      tab_appearance: 'Apparence',
      tab_install: 'Installation',
      tab_orders: 'Ventes & Facturation',
      scope_mtl: 'Montréal seul.',
      scope_gmtl: 'Grand Montréal (MTL+Laval+Rives)',
      scope_qc: 'Tout le Québec (G, H, J)',
      orders_title: 'Ventes SaaS, Licences & Facturation CAD',
      orders_sub: 'Suivez vos revenus récurrents (MRR), encaissez vos clients et créez des liens de commande personnalisés.',
      open_checkout: 'Ouvrir tunnel de vente ↗',
      kpi_mrr: 'MRR Actif (CAD)',
      kpi_mrr_sub: 'Revenu mensuel récurrent',
      kpi_rev: 'Total encaissé TTC',
      kpi_rev_sub: 'TPS & TVQ incluses',
      kpi_paid_orders: 'Abonnements payés',
      kpi_pending_orders: 'Factures en attente',
      kpi_pending_sub: 'En attente de paiement',
      new_order_title: 'Créer un lien de facture / vente client (1 clic)',
      ao_submit: 'Générer facture & widget',
      orders_table_title: 'Historique des commandes & licences',
      refresh_btn: 'Actualiser',
      kpi_leads: 'Total Soumissions',
      kpi_pipeline: 'Pipeline (CAD)',
      kpi_conv: 'Taux de conversion',
      kpi_conv_sub: 'Soumissions réservées / total',
      kpi_followups: 'Suivis en attente',
      ov_zones_title: 'Répartition par secteur du Grand Montréal',
      ov_funnel_title: 'Entonnoir de conversion',
      funnel_loaded: 'Vues widget',
      funnel_opened: 'Ouvertures widget',
      funnel_step2: 'Étape Détails',
      funnel_step3: 'Étape Secteur',
      funnel_step4: 'Étape Coordonnées',
      funnel_submitted: 'Soumissions reçues',
      funnel_start_rate: 'Taux de démarrage',
      funnel_comp_rate: 'Taux de complétion',
      tier_essential: 'Essentiel',
      tier_recommended: 'Recommandé',
      tier_premium: 'Premium',
      quote_pdf_btn: '📄 Soumission PDF ↗',
      drawer_package_tier: 'Forfait choisi',
      drawer_photos_title: 'Photos chantier jointes',
      drawer_no_photos: 'Aucune photo jointe à cette soumission.',
      ov_status_title: 'État du pipeline',
      ov_recent_title: 'Soumissions récentes',
      col_client: 'Client',
      col_zone: 'Secteur',
      col_total: 'Total',
      col_status: 'Statut',
      col_date: 'Date',
      col_service_zone: 'Service & Secteur',
      col_actions: 'Actions',
      col_channel: 'Canal',
      col_recipient: 'Destinataire',
      col_subject: 'Sujet / Extrait',
      col_scheduled: 'Planifié / Envoyé',
      leads_title: 'Leads & Pipeline CRM',
      leads_sub: 'Filtrez, mettez à jour les statuts, vérifiez les journaux Loi 25 et exportez en CSV.',
      export_csv: 'Exporter CSV',
      filter_all_status: 'Tous les statuts',
      filter_all_zones: 'Tous les secteurs',
      filter_apply: 'Filtrer',
      pricing_title: 'Studio Services & Tarifs',
      pricing_sub: 'Chargez un modèle industriel québécois ou personnalisez chaque service, option et surcharge par zone.',
      save_changes: 'Enregistrer la configuration',
      preset_title: "Modèle d'industrie rapide (1 clic)",
      apply_preset: 'Appliquer ce modèle',
      biz_info_title: 'Profil entreprise & Taxes Québec',
      lbl_biz_name: "Nom de l'entreprise",
      lbl_phone: 'Téléphone',
      lbl_email: 'Courriel',
      lbl_website: 'Site web',
      lbl_booking: 'Lien de réservation (Calendly / Cal.com)',
      lbl_default_lang: 'Langue par défaut (Loi 96)',
      lbl_tps_num: 'Numéro TPS (5 %)',
      lbl_tvq_num: 'Numéro TVQ (9,975 %)',
      lbl_charge_taxes: 'Appliquer automatiquement la TPS (5 %) et la TVQ (9,975 %)',
      zones_title: 'Zones desservies & Frais de déplacement (CAD)',
      services_title: 'Catalogue de services & Options additionnelles',
      add_service: '+ Ajouter un service',
      fu_title: "Suivis automatisés & Boîte d'envoi (Outbox)",
      fu_sub: 'Personnalisez votre séquence FR/EN et exécutez les suivis planifiés en un clic.',
      run_due_btn: 'Exécuter les suivis dus',
      run_force_btn: 'Tout exécuter maintenant (Démo)',
      fu_templates_title: 'Séquence & Modèles de messages',
      save_templates: 'Enregistrer les modèles',
      merge_help: "Cliquez sur une variable pour l'insérer dans le champ sélectionné :",
      outbox_title: "Boîte d'envoi des suivis (Outbox)",
      integrations_title: "Webhooks HMAC & Paramètres d'envoi",
      save_integrations: 'Enregistrer les intégrations',
      lbl_webhook_url: 'URL Webhook (Zapier / Make / CRM)',
      lbl_webhook_secret: 'Secret de signature HMAC-SHA256',
      lbl_notify_email: 'Courriel de notification interne',
      smtp_env_note: "Les identifiants SMTP, Resend et Twilio sont lus depuis les variables d'environnement (.env). Sans fournisseur configuré, chaque envoi est journalisé en mode aperçu sécurisé dans l'Outbox ci-dessus.",
      app_title: 'Personnalisation & Aperçu en direct',
      app_sub: "Ajustez les couleurs, libellés et mode d'affichage avec prévisualisation réelle via widget.js.",
      save_appearance: "Enregistrer l'apparence",
      lbl_primary_color: 'Couleur principale',
      lbl_accent_color: "Couleur d'accent",
      lbl_initials: 'Initiales du logo',
      lbl_widget_lang: 'Langue par défaut',
      lbl_position: 'Position flottante',
      pos_br: 'Bas droite (bottom-right)',
      pos_bl: 'Bas gauche (bottom-left)',
      lbl_reveal: 'Révélation du prix',
      rev_gated: 'Après coordonnées (gated)',
      rev_instant: 'Immédiate (instant)',
      lbl_theme: 'Thème du widget',
      theme_light: 'Clair / Light',
      theme_dark: 'Sombre / Dark',
      lbl_radius: 'Coins (Radius)',
      rad_sharp: 'Net / Sharp',
      rad_rounded: 'Arrondi / Rounded',
      rad_soft: 'Doux / Soft',
      lbl_rbq: 'Numéro RBQ (Licence)',
      lbl_insured: 'Afficher le badge « Assuré · Grand Montréal »',
      lbl_hide_branding: 'Mode marque blanche (masquer « Propulsé par DevisMTL »)',
      lbl_sla_fr: 'Délai de réponse (FR)',
      lbl_sla_en: 'Response SLA (EN)',
      lbl_launcher_fr: 'Bouton flottant (FR)',
      lbl_launcher_en: 'Bouton flottant (EN)',
      lbl_headline_fr: 'Titre du widget (FR)',
      lbl_headline_en: 'Titre du widget (EN)',
      live_preview_title: 'Aperçu interactif en direct',
      inst_title: "Centre d'installation universelle",
      inst_sub: 'Copiez le code adapté à votre site ou téléchargez le code QR vectoriel pour vos camions et factures.',
      snip_1_title: '1. Script flottant universel (Recommandé)',
      snip_1_desc: 'Ajoute un bouton discret en bas de chaque page et ouvre le calculateur isolé en Shadow DOM.',
      snip_2_title: '2. Intégration en ligne (Section de page)',
      snip_2_desc: 'Affiche le formulaire directement dans votre page « Soumission gratuite ».',
      snip_3_title: '3. Iframe auto-dimensionné',
      snip_3_desc: 'Idéal pour les constructeurs qui limitent les scripts externes.',
      snip_4_title: '4. Lien direct & Code QR imprimable',
      qr_heading: 'Code QR vectoriel (SVG)',
      qr_desc: "Scannable à haute résolution pour lettrage de camion, cartes d'affaires et soumissions papier.",
      download_qr: 'Télécharger SVG',
      copy_btn: 'Copier',
      guides_title: 'Guides étape par étape par plateforme',
      nt_title: 'Créer un nouveau client (Tenant)',
      nt_name: "Nom de l'entreprise *",
      nt_slug: 'Identifiant URL (slug optionnel)',
      nt_industry: 'Industrie (modèle préchargé) *',
      nt_lang: 'Langue par défaut',
      cancel_btn: 'Annuler',
      create_btn: 'Créer le client',
      no_leads: 'Aucune soumission trouvée pour ces critères.',
      no_followups: 'Aucun suivi dans la boîte d’envoi.',
      copied: 'Copié dans le presse-papiers !',
      saved: 'Enregistré avec succès.',
      deleted: 'Soumission supprimée définitivement (Loi 25).',
      confirm_preset: 'Remplacer les services actuels par ce modèle industriel ?',
      confirm_delete_lead: 'Supprimer définitivement cette soumission et son historique (conformité Loi 25) ? Cette action est irréversible.',
      details: 'Détails',
      preview: 'Aperçu'
    },
    en: {
      login_title: 'Sign in to your SaaS Workspace',
      login_sub: 'Manage Greater Montreal tenants, quotes, GST/QST pricing, and automated follow-ups.',
      login_email_label: 'Email',
      login_pass_label: 'Password',
      login_btn: 'Sign In',
      demo_signin: 'Demo Sign-In (1-Click)',
      prod_warning: 'Security notice: these credentials are for demo evaluation only. Change the password and DEVISMTL_SECRET_KEY before production deployment.',
      new_tenant_btn: '+ New Tenant',
      quick_quote: 'Direct Page ↗',
      quick_sim: 'Simulator ↗',
      quick_promo: 'Promo & Ads ↗',
      quick_lab: 'Compatibility Lab ↗',
      logout_btn: 'Logout',
      tab_overview: 'Overview',
      tab_leads: 'Leads & Pipeline',
      tab_pricing: 'Services & Pricing',
      tab_followups: 'Follow-Ups',
      tab_appearance: 'Appearance',
      tab_install: 'Install Center',
      tab_orders: 'Sales & Billing',
      scope_mtl: 'Montreal only',
      scope_gmtl: 'Greater Montreal',
      scope_qc: 'All of Quebec (G, H, J)',
      orders_title: 'SaaS Sales, Licenses & CAD Billing',
      orders_sub: 'Track recurring MRR, manage client invoices, and create 1-click checkout links.',
      open_checkout: 'Open Checkout ↗',
      kpi_mrr: 'Active MRR (CAD)',
      kpi_mrr_sub: 'Monthly recurring revenue',
      kpi_rev: 'Total Collected (Incl. Tax)',
      kpi_rev_sub: 'GST & QST included',
      kpi_paid_orders: 'Paid Subscriptions',
      kpi_pending_orders: 'Pending Invoices',
      kpi_pending_sub: 'Awaiting payment',
      new_order_title: 'Create Client Invoice / Payment Link (1-Click)',
      ao_submit: 'Generate Invoice & Widget',
      orders_table_title: 'Orders & Commercial Licenses',
      ov_title: 'Overview & Performance',
      refresh_btn: 'Refresh',
      kpi_leads: 'Total Leads',
      kpi_pipeline: 'Pipeline (CAD)',
      kpi_conv: 'Conversion Rate',
      kpi_conv_sub: 'Booked leads / total',
      kpi_followups: 'Pending Follow-Ups',
      ov_zones_title: 'Leads by Greater Montreal Zone',
      ov_funnel_title: 'Conversion Funnel',
      funnel_loaded: 'Widget Views',
      funnel_opened: 'Widget Opens',
      funnel_step2: 'Details Step',
      funnel_step3: 'Zone Step',
      funnel_step4: 'Contact Step',
      funnel_submitted: 'Leads Submitted',
      funnel_start_rate: 'Start Rate',
      funnel_comp_rate: 'Completion Rate',
      tier_essential: 'Essential',
      tier_recommended: 'Recommended',
      tier_premium: 'Premium',
      quote_pdf_btn: '📄 Quote PDF ↗',
      drawer_package_tier: 'Selected Tier',
      drawer_photos_title: 'Attached Job Photos',
      drawer_no_photos: 'No photos attached to this quote.',
      ov_status_title: 'Pipeline Breakdown',
      ov_recent_title: 'Recent Leads',
      col_client: 'Customer',
      col_zone: 'Zone',
      col_total: 'Total',
      col_status: 'Status',
      col_date: 'Date',
      col_service_zone: 'Service & Zone',
      col_actions: 'Actions',
      col_channel: 'Channel',
      col_recipient: 'Recipient',
      col_subject: 'Subject / Snippet',
      col_scheduled: 'Scheduled / Sent',
      leads_title: 'Leads & Pipeline CRM',
      leads_sub: 'Filter leads, update pipeline statuses, inspect Law 25 consent logs, and export CSV.',
      export_csv: 'Export CSV',
      filter_all_status: 'All statuses',
      filter_all_zones: 'All zones',
      filter_apply: 'Filter',
      pricing_title: 'Services & Pricing Studio',
      pricing_sub: 'Load a Quebec industry preset or customize services, add-ons, and zone surcharges.',
      save_changes: 'Save Configuration',
      preset_title: '1-Click Industry Preset Loader',
      apply_preset: 'Apply Preset',
      biz_info_title: 'Business Profile & Quebec Taxes',
      lbl_biz_name: 'Business Name',
      lbl_phone: 'Phone',
      lbl_email: 'Email',
      lbl_website: 'Website',
      lbl_booking: 'Booking URL (Calendly / Cal.com)',
      lbl_default_lang: 'Default Language (Bill 96)',
      lbl_tps_num: 'GST / TPS Number (5%)',
      lbl_tvq_num: 'QST / TVQ Number (9.975%)',
      lbl_charge_taxes: 'Automatically calculate GST (5%) & QST (9.975%)',
      zones_title: 'Greater Montreal Service Zones & Travel Surcharges (CAD)',
      services_title: 'Service Catalog & Optional Add-ons',
      add_service: '+ Add Service',
      fu_title: 'Automated Follow-Ups & Outbox',
      fu_sub: 'Edit your FR/EN sequence templates and trigger scheduled follow-ups in one click.',
      run_due_btn: 'Run Due Follow-Ups',
      run_force_btn: 'Force Run All (Demo)',
      fu_templates_title: 'Cadence & Message Templates',
      save_templates: 'Save Templates',
      merge_help: 'Click a merge tag to insert it into the active template field:',
      outbox_title: 'Follow-Up Outbox',
      integrations_title: 'HMAC Webhooks & Delivery Settings',
      save_integrations: 'Save Integrations',
      lbl_webhook_url: 'Webhook URL (Zapier / Make / CRM)',
      lbl_webhook_secret: 'HMAC-SHA256 Signing Secret',
      lbl_notify_email: 'Internal Notification Email',
      smtp_env_note: 'SMTP, Resend, and Twilio credentials are read from environment variables (.env). Without an external provider configured, messages are safely logged in preview mode in the Outbox above.',
      app_title: 'Widget Customizer & Live Preview',
      app_sub: 'Customize colors, copy, and reveal behavior with real-time rendering via widget.js.',
      save_appearance: 'Save Appearance',
      lbl_primary_color: 'Primary Color',
      lbl_accent_color: 'Accent Color',
      lbl_initials: 'Logo Initials',
      lbl_widget_lang: 'Default Language',
      lbl_position: 'Floating Position',
      pos_br: 'Bottom Right',
      pos_bl: 'Bottom Left',
      lbl_reveal: 'Price Reveal Mode',
      rev_gated: 'After contact info (gated)',
      rev_instant: 'Instant preview',
      lbl_theme: 'Widget Theme',
      theme_light: 'Light',
      theme_dark: 'Dark',
      lbl_radius: 'Corner Radius',
      rad_sharp: 'Sharp',
      rad_rounded: 'Rounded',
      rad_soft: 'Soft',
      lbl_rbq: 'RBQ License Number',
      lbl_insured: 'Show « Insured · Greater Montreal » badge',
      lbl_hide_branding: 'White-label mode (hide « Powered by DevisMTL »)',
      lbl_sla_fr: 'Response SLA (FR)',
      lbl_sla_en: 'Response SLA (EN)',
      lbl_launcher_fr: 'Floating Launcher (FR)',
      lbl_launcher_en: 'Floating Launcher (EN)',
      lbl_headline_fr: 'Widget Headline (FR)',
      lbl_headline_en: 'Widget Headline (EN)',
      live_preview_title: 'Live Interactive Preview',
      inst_title: 'Universal Embed Center',
      inst_sub: 'Copy the snippet for any website builder or download a vector QR code for trucks and invoices.',
      snip_1_title: '1. Universal Floating Script (Recommended)',
      snip_1_desc: 'Adds a clean floating button across your site and opens the Shadow DOM quote calculator.',
      snip_2_title: '2. Inline Section Embed',
      snip_2_desc: 'Renders the calculator directly inside your Free Quote page.',
      snip_3_title: '3. Auto-Resizing Iframe',
      snip_3_desc: 'Ideal for builders or sandboxes that restrict third-party scripts.',
      snip_4_title: '4. Shareable Direct Link & Printable QR Code',
      qr_heading: 'Vector QR Code (SVG)',
      qr_desc: 'High-resolution scannable SVG for truck wraps, business cards, and paper estimates.',
      download_qr: 'Download SVG',
      copy_btn: 'Copy',
      guides_title: 'Platform Step-by-Step Guides',
      nt_title: 'Create New Tenant',
      nt_name: 'Business Name *',
      nt_slug: 'URL Slug (optional)',
      nt_industry: 'Industry Preset *',
      nt_lang: 'Default Language',
      cancel_btn: 'Cancel',
      create_btn: 'Create Tenant',
      no_leads: 'No leads match these filters.',
      no_followups: 'No follow-up messages queued yet.',
      copied: 'Copied to clipboard!',
      saved: 'Saved successfully.',
      deleted: 'Lead permanently deleted (Law 25).',
      confirm_preset: 'Replace current services with this industry preset?',
      confirm_delete_lead: 'Permanently delete this lead and all follow-up history (Law 25)? This cannot be undone.',
      details: 'Details',
      preview: 'Preview'
    }
  };

  const state = {
    lang: 'fr',
    user: null,
    presets: {},
    tenants: [],
    currentSlug: null,
    tenant: null,
    stats: null,
    leads: [],
    followups: [],
    templates: [],
    orders: [],
    orderSummary: null,
    activeTab: 'overview',
    lastFocusedTemplateInput: null,
    previewTimer: null
  };

  // --- Helpers ---
  function t(key) {
    return (I18N[state.lang] && I18N[state.lang][key]) || I18N.fr[key] || key;
  }

  function esc(str) {
    return String(str == null ? '' : str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function formatCAD(cents) {
    const num = (Number(cents) || 0) / 100;
    if (state.lang === 'fr') {
      return num.toLocaleString('fr-CA', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' $';
    }
    return '$' + num.toLocaleString('en-CA', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }

  function formatDate(iso) {
    if (!iso) return '—';
    const d = new Date(iso);
    if (isNaN(d.getTime())) return esc(iso);
    return d.toLocaleString(state.lang === 'fr' ? 'fr-CA' : 'en-CA', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  }

  function zoneLabel(zoneId) {
    const entry = ZONE_LABELS[zoneId];
    if (!entry) return zoneId || '—';
    return state.lang === 'en' ? entry.en : entry.fr;
  }

  function packageTierLabel(tier) {
    if (tier === 'essential') return t('tier_essential');
    if (tier === 'recommended') return t('tier_recommended');
    if (tier === 'premium') return t('tier_premium');
    return tier || '';
  }

  function packageTierBadge(tier) {
    if (!tier) return '';
    const cls = tier === 'premium'
      ? 'badge-tier-premium'
      : tier === 'recommended'
        ? 'badge-tier-recommended'
        : 'badge-tier-essential';
    return `<span class="badge ${cls}">${esc(packageTierLabel(tier))}</span>`;
  }

  function tenantDisplayName(tenant) {
    if (!tenant) return '';
    if (state.lang === 'en') {
      return tenant.name_en || tenant.business_name || tenant.name_fr || tenant.slug;
    }
    return tenant.name_fr || tenant.business_name || tenant.name_en || tenant.slug;
  }

  let toastTimer = null;
  function showToast(msg, kind) {
    const el = document.getElementById('toast');
    if (!el) return;
    el.textContent = msg;
    el.className = 'toast' + (kind === 'error' ? ' toast-error' : kind === 'success' ? ' toast-success' : '');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
      el.classList.add('hidden');
    }, 3400);
  }

  async function api(url, opts = {}) {
    const res = await fetch(url, {
      credentials: 'same-origin',
      headers: {
        'Content-Type': 'application/json',
        ...(opts.headers || {})
      },
      ...opts
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      const err = new Error(data.error || data.detail || `HTTP ${res.status}`);
      err.status = res.status;
      throw err;
    }
    return data;
  }

  function applyI18n() {
    document.documentElement.lang = state.lang;
    document.querySelectorAll('[data-lang-btn]').forEach((b) => {
      b.classList.toggle('active', b.getAttribute('data-lang-btn') === state.lang);
    });
    document.querySelectorAll('[data-i18n]').forEach((el) => {
      const key = el.getAttribute('data-i18n');
      if (I18N[state.lang][key] !== undefined) {
        el.textContent = I18N[state.lang][key];
      }
    });
    const search = document.getElementById('lead-search');
    if (search) {
      search.placeholder = state.lang === 'fr'
        ? 'Rechercher nom, courriel, téléphone, code postal...'
        : 'Search name, email, phone, postal code...';
    }
  }

  // --- Auth Flow ---
  async function checkAuth() {
    try {
      const data = await api('/api/auth/me');
      state.user = data.user;
      showApp();
      await bootstrapWorkspace();
    } catch (_err) {
      showLogin();
    }
  }

  function showLogin() {
    document.getElementById('login-view').classList.remove('hidden');
    document.getElementById('app-shell').classList.add('hidden');
  }

  function showApp() {
    document.getElementById('login-view').classList.add('hidden');
    document.getElementById('app-shell').classList.remove('hidden');
    const badge = document.getElementById('user-badge');
    if (badge && state.user) {
      badge.textContent = state.user.email || state.user.full_name || state.user.name || 'Admin';
    }
  }

  async function doLogin(email, password) {
    const errBox = document.getElementById('login-error');
    errBox.classList.add('hidden');
    try {
      const data = await api('/api/auth/login', {
        method: 'POST',
        body: JSON.stringify({ email, password })
      });
      state.user = data.user;
      showApp();
      await bootstrapWorkspace();
    } catch (err) {
      errBox.textContent = err.message || 'Identifiants invalides';
      errBox.classList.remove('hidden');
    }
  }

  async function doLogout() {
    try {
      await api('/api/auth/logout', { method: 'POST' });
    } catch (_e) { /* ignore */ }
    state.user = null;
    showLogin();
  }

  // --- Bootstrap & Tenant Switching ---
  async function bootstrapWorkspace() {
    const [presetsRes, tenantsRes, ordersRes] = await Promise.all([
      api('/api/admin/presets'),
      api('/api/admin/tenants'),
      api('/api/admin/orders').catch(() => ({ orders: [], summary: null }))
    ]);
    normalizePresets(presetsRes.presets);
    state.tenants = Array.isArray(tenantsRes.tenants) ? tenantsRes.tenants : [];
    state.orders = Array.isArray(ordersRes.orders) ? ordersRes.orders : [];
    state.orderSummary = ordersRes.summary || null;
    renderPresetDropdowns();
    renderTenantSelector();
    renderOrdersTab();

    if (state.tenants.length > 0) {
      const targetSlug = (state.currentSlug && state.tenants.some((x) => x.slug === state.currentSlug))
        ? state.currentSlug
        : state.tenants[0].slug;
      await selectTenant(targetSlug);
    }
  }

  function normalizePresets(raw) {
    const map = {};
    if (Array.isArray(raw)) {
      raw.forEach((p) => { if (p && p.id) map[p.id] = p; });
    } else if (raw && typeof raw === 'object') {
      Object.keys(raw).forEach((k) => { map[k] = raw[k]; });
    }
    state.presets = map;
  }

  function renderPresetDropdowns() {
    const keys = Object.keys(state.presets);
    const html = keys.map((k) => {
      const p = state.presets[k];
      const label = state.lang === 'en' ? (p.name_en || p.label_en || k) : (p.name_fr || p.label_fr || k);
      return `<option value="${esc(k)}">${esc((p.icon ? p.icon + ' ' : '') + label)}</option>`;
    }).join('');
    const ps = document.getElementById('preset-select');
    const nti = document.getElementById('nt-industry');
    const aoi = document.getElementById('ao-industry');
    if (ps) ps.innerHTML = html;
    if (nti) nti.innerHTML = html;
    if (aoi) aoi.innerHTML = html;
  }

  function renderTenantSelector() {
    const sel = document.getElementById('tenant-select');
    if (!sel) return;
    sel.innerHTML = state.tenants.map((ten) => {
      return `<option value="${esc(ten.slug)}">${esc(tenantDisplayName(ten))} (${esc(ten.slug)})</option>`;
    }).join('');
    if (state.currentSlug) sel.value = state.currentSlug;
  }

  async function selectTenant(slug) {
    state.currentSlug = slug;
    const sel = document.getElementById('tenant-select');
    if (sel) sel.value = slug;
    const qLink = document.getElementById('quick-quote-link');
    if (qLink) qLink.href = `/q/${encodeURIComponent(slug)}`;

    const [tRes, sRes, lRes, fRes] = await Promise.all([
      api(`/api/admin/tenants/${encodeURIComponent(slug)}`),
      api(`/api/admin/tenants/${encodeURIComponent(slug)}/stats`),
      api(`/api/admin/tenants/${encodeURIComponent(slug)}/leads`),
      api(`/api/admin/tenants/${encodeURIComponent(slug)}/followups`)
    ]);

    state.tenant = tRes.tenant;
    state.stats = sRes;
    state.leads = Array.isArray(lRes.leads) ? lRes.leads : [];
    state.followups = Array.isArray(fRes.followups) ? fRes.followups : [];
    state.templates = Array.isArray(fRes.templates) ? fRes.templates : (state.tenant.followup_templates || []);

    renderAllTabs();
  }

  function renderAllTabs() {
    renderOverview();
    renderLeadsTable();
    renderPricingStudio();
    renderFollowupsTab();
    renderAppearanceTab();
    renderInstallTab();
    renderOrdersTab();
  }

  function renderOrdersTab() {
    const sum = state.orderSummary || {};
    const mrrEl = document.getElementById('kpi-mrr');
    if (!mrrEl) return;
    mrrEl.textContent = formatCAD(sum.mrr_cents || 0);
    document.getElementById('kpi-rev').textContent = formatCAD(sum.total_revenue_cents || 0);
    document.getElementById('kpi-paid-orders').textContent = String(sum.paid_orders || 0);
    document.getElementById('kpi-pending-orders').textContent = String(sum.pending_orders || 0);
    const bp = sum.by_plan || {};
    document.getElementById('kpi-plan-split').textContent = `Ess: ${bp.essential || 0} · Pro: ${bp.pro || 0} · Multi: ${bp.multi || 0}`;

    const tbody = document.getElementById('orders-tbody');
    if (!tbody) return;
    if (!state.orders || state.orders.length === 0) {
      tbody.innerHTML = `<tr><td colspan="6" style="color:var(--ink-soft);text-align:center;padding:20px;">Aucune commande / No orders yet.</td></tr>`;
      return;
    }
    tbody.innerHTML = state.orders.map((o) => {
      const invUrl = o.invoice_url || `/order/${encodeURIComponent(o.order_number)}?token=${encodeURIComponent(o.access_token || '')}`;
      return `
        <tr>
          <td><strong>${esc(o.order_number)}</strong><br><span style="font-size:0.74rem;color:var(--ink-soft);">${esc(formatDate(o.created_at))}</span></td>
          <td><strong>${esc(o.business_name)}</strong><br><span style="font-size:0.78rem;color:var(--ink-muted);">${esc(o.customer_name)} · ${esc(o.customer_email)}</span><br><span style="font-size:0.74rem;color:var(--ink-soft);">${esc(o.billing_postal_code || '')} ${o.billing_region ? '· ' + esc(o.billing_region) : ''}</span></td>
          <td><strong>${esc(o.plan_id.toUpperCase())}</strong> (${esc(o.billing_cycle)})<br><span class="input-mono" style="font-size:0.75rem;">${esc(o.license_key)}</span></td>
          <td><strong>${esc(formatCAD(o.total_cents))}</strong></td>
          <td>
            <select class="select order-status-select" data-order="${esc(o.order_number)}" style="width:auto;padding:4px 8px;font-size:0.8rem;">
              <option value="paid" ${o.payment_status === 'paid' ? 'selected' : ''}>paid</option>
              <option value="pending" ${o.payment_status === 'pending' ? 'selected' : ''}>pending</option>
              <option value="cancelled" ${o.payment_status === 'cancelled' ? 'selected' : ''}>cancelled</option>
            </select>
          </td>
          <td style="white-space:nowrap;">
            <a href="${esc(invUrl)}" target="_blank" class="btn btn-outline btn-sm">📄 Facture ↗</a>
            ${o.tenant_slug ? `<a href="/simulator?tenant=${encodeURIComponent(o.tenant_slug)}" target="_blank" class="btn btn-outline btn-sm">Sim ↗</a>` : ''}
          </td>
        </tr>
      `;
    }).join('');
  }

  async function refreshOrders() {
    const res = await api('/api/admin/orders');
    state.orders = Array.isArray(res.orders) ? res.orders : [];
    state.orderSummary = res.summary || null;
    renderOrdersTab();
  }

  // --- TAB 1: OVERVIEW ---
  function renderOverview() {
    const s = state.stats;
    if (!s || !state.tenant) return;
    document.getElementById('ov-subtitle').textContent =
      `${tenantDisplayName(state.tenant)} • /q/${state.tenant.slug}`;

    document.getElementById('kpi-total-leads').textContent = String(s.total_leads || 0);
    document.getElementById('kpi-pipeline').textContent = formatCAD(s.pipeline_cents || 0);
    document.getElementById('kpi-booked-sub').textContent =
      (state.lang === 'fr' ? 'Réservé : ' : 'Booked: ') + formatCAD(s.booked_cents || 0);
    document.getElementById('kpi-conversion').textContent =
      (state.lang === 'fr' ? `${s.conversion_rate ?? 0} %` : `${s.conversion_rate ?? 0}%`);
    document.getElementById('kpi-pending-followups').textContent = String(s.pending_followups || 0);
    document.getElementById('kpi-sent-sub').textContent =
      (state.lang === 'fr' ? 'Envoyés : ' : 'Sent: ') + String(s.sent_followups || 0);

    const byStatus = s.by_status || {};
    document.getElementById('kpi-status-summary').textContent =
      `New: ${byStatus.new || 0} · Booked: ${byStatus.booked || 0}`;

    // Conversion Funnel
    const funnel = s.funnel || {};
    const fLoaded = Number(funnel.widget_loaded) || 0;
    const fOpened = Number(funnel.widget_opened) || 0;
    const fStep2 = Number(funnel.step_2) || 0;
    const fStep3 = Number(funnel.step_3) || 0;
    const fStep4 = Number(funnel.step_4) || 0;
    const fSub = Number(funnel.lead_submitted) || 0;
    const startRate = funnel.start_rate ?? 0;
    const compRate = funnel.completion_rate ?? 0;

    const funnelRatesEl = document.getElementById('funnel-rates');
    if (funnelRatesEl) {
      const pctSuffix = state.lang === 'fr' ? ' %' : '%';
      funnelRatesEl.innerHTML = `
        <span class="funnel-rate-pill">${esc(t('funnel_start_rate'))}: ${esc(startRate)}${pctSuffix}</span>
        <span class="funnel-rate-pill accent">${esc(t('funnel_comp_rate'))}: ${esc(compRate)}${pctSuffix}</span>
      `;
    }

    const funnelChartEl = document.getElementById('funnel-chart');
    if (funnelChartEl) {
      const funnelSteps = [
        { label: t('funnel_loaded'), count: fLoaded, final: false },
        { label: t('funnel_opened'), count: fOpened, final: false },
        { label: t('funnel_step2'), count: fStep2, final: false },
        { label: t('funnel_step3'), count: fStep3, final: false },
        { label: t('funnel_step4'), count: fStep4, final: false },
        { label: t('funnel_submitted'), count: fSub, final: true }
      ];
      const maxFunnel = Math.max(1, ...funnelSteps.map((st) => st.count));
      const baseDenom = fLoaded > 0 ? fLoaded : maxFunnel;
      funnelChartEl.innerHTML = funnelSteps.map((st) => {
        const widthPct = Math.min(100, Math.round((st.count / maxFunnel) * 100));
        const sharePct = baseDenom > 0 ? Math.min(100, Math.round((st.count / baseDenom) * 100)) : 0;
        return `
          <div class="funnel-row">
            <span class="funnel-label">${esc(st.label)}</span>
            <div class="funnel-track">
              <div class="funnel-fill ${st.final ? 'funnel-final' : ''}" style="width:${widthPct}%"></div>
            </div>
            <span class="funnel-val">${st.count} (${sharePct}%)</span>
          </div>
        `;
      }).join('');
    }

    // Zone bar chart
    const byZone = s.by_zone || {};
    const zoneEntries = Object.entries(byZone);
    const maxZone = Math.max(1, ...zoneEntries.map(([, v]) => Number(v) || 0));
    const total = Math.max(1, Number(s.total_leads) || 0);
    const zChart = document.getElementById('zone-chart');
    if (zoneEntries.length === 0) {
      zChart.innerHTML = `<div style="color:var(--ink-soft);font-size:0.86rem;">${esc(t('no_leads'))}</div>`;
    } else {
      zChart.innerHTML = zoneEntries.map(([zid, cnt]) => {
        const pct = Math.round(((Number(cnt) || 0) / maxZone) * 100);
        const share = Math.round(((Number(cnt) || 0) / total) * 100);
        return `
          <div class="zone-bar-row">
            <div class="zone-bar-meta">
              <span>${esc(zoneLabel(zid))}</span>
              <span>${cnt} (${share}%)</span>
            </div>
            <div class="zone-bar-track">
              <div class="zone-bar-fill" style="width:${pct}%"></div>
            </div>
          </div>
        `;
      }).join('');
    }

    // Status pills
    const sb = document.getElementById('status-breakdown');
    sb.innerHTML = VALID_STATUSES.map((st) => {
      return `<span class="badge badge-${st}">${esc(st)}: ${byStatus[st] || 0}</span>`;
    }).join('');

    // Recent leads
    const recent = Array.isArray(s.recent_leads) ? s.recent_leads : [];
    const tbody = document.getElementById('recent-leads-tbody');
    if (recent.length === 0) {
      tbody.innerHTML = `<tr><td colspan="4" style="color:var(--ink-soft);">${esc(t('no_leads'))}</td></tr>`;
    } else {
      tbody.innerHTML = recent.map((lead) => {
        const mid = Math.round(((lead.total_min_cents || 0) + (lead.total_max_cents || 0)) / 2);
        return `
          <tr style="cursor:pointer;" data-open-lead="${lead.id}">
            <td><strong>${esc(lead.customer_name)}</strong><br><span style="font-size:0.75rem;color:var(--ink-soft);">${esc(lead.reference || '')}</span></td>
            <td>${esc(lead.borough || zoneLabel(lead.zone_id))}</td>
            <td>${esc(formatCAD(mid))}</td>
            <td><span class="badge badge-${esc(lead.status)}">${esc(lead.status)}</span></td>
          </tr>
        `;
      }).join('');
    }
  }

  // --- TAB 2: LEADS & PIPELINE ---
  async function loadFilteredLeads() {
    if (!state.currentSlug) return;
    const q = document.getElementById('lead-search').value.trim();
    const status = document.getElementById('lead-status-filter').value;
    const zone = document.getElementById('lead-zone-filter').value;
    const params = new URLSearchParams();
    if (q) params.set('q', q);
    if (status) params.set('status', status);
    if (zone) params.set('zone', zone);
    const qs = params.toString() ? `?${params.toString()}` : '';
    const res = await api(`/api/admin/tenants/${encodeURIComponent(state.currentSlug)}/leads${qs}`);
    state.leads = Array.isArray(res.leads) ? res.leads : [];
    renderLeadsTable();
  }

  function renderLeadsTable() {
    const csvBtn = document.getElementById('export-csv-btn');
    if (csvBtn && state.currentSlug) {
      csvBtn.href = `/api/admin/tenants/${encodeURIComponent(state.currentSlug)}/leads.csv`;
    }
    const tbody = document.getElementById('leads-tbody');
    if (!tbody) return;
    if (state.leads.length === 0) {
      tbody.innerHTML = `<tr><td colspan="6" style="color:var(--ink-soft);text-align:center;padding:24px;">${esc(t('no_leads'))}</td></tr>`;
      return;
    }

    tbody.innerHTML = state.leads.map((lead) => {
      const svc = state.lang === 'en' ? (lead.service_name_en || lead.service_name_fr) : (lead.service_name_fr || lead.service_name_en);
      const minTotal = formatCAD(lead.total_min_cents);
      const maxTotal = formatCAD(lead.total_max_cents);
      const rangeStr = lead.total_min_cents === lead.total_max_cents ? minTotal : `${minTotal} – ${maxTotal}`;
      const tierBadge = packageTierBadge(lead.package_tier);
      const photoCount = Array.isArray(lead.photos) ? lead.photos.length : 0;
      const photoBadge = photoCount > 0 ? `<span class="badge badge-photo-count">📷 ${photoCount}</span>` : '';
      return `
        <tr>
          <td style="white-space:nowrap;">
            <strong>${esc(lead.reference || '#' + lead.id)}</strong><br>
            <span style="font-size:0.75rem;color:var(--ink-soft);">${esc(formatDate(lead.created_at))}</span>
          </td>
          <td>
            <strong>${esc(lead.customer_name)}</strong><br>
            <span style="font-size:0.78rem;color:var(--ink-muted);">${esc(lead.customer_email)}</span><br>
            <span style="font-size:0.76rem;color:var(--ink-soft);">${esc(lead.customer_phone || '')}</span>
          </td>
          <td>
            <strong>${esc(svc || lead.service_id)}</strong>
            ${tierBadge || photoBadge ? `<div style="display:flex;gap:5px;flex-wrap:wrap;margin:4px 0 2px;">${tierBadge}${photoBadge}</div>` : '<br>'}
            <span style="font-size:0.78rem;color:var(--ink-soft);">${esc(lead.postal_code)} · ${esc(lead.borough || zoneLabel(lead.zone_id))}</span>
          </td>
          <td><strong>${esc(rangeStr)}</strong></td>
          <td>
            <select class="select lead-row-status" data-lead-id="${lead.id}" style="width:auto;padding:4px 8px;font-size:0.8rem;">
              ${VALID_STATUSES.map((st) => `<option value="${st}" ${lead.status === st ? 'selected' : ''}>${st}</option>`).join('')}
            </select>
          </td>
          <td>
            <button type="button" class="btn btn-outline btn-sm" data-open-lead="${lead.id}">${esc(t('details'))}</button>
          </td>
        </tr>
      `;
    }).join('');
  }

  function openLeadDrawer(leadId) {
    const lead = state.leads.find((l) => Number(l.id) === Number(leadId))
      || (state.stats && Array.isArray(state.stats.recent_leads) && state.stats.recent_leads.find((l) => Number(l.id) === Number(leadId)));
    if (!lead) return;

    document.getElementById('drawer-lead-name').textContent = `${lead.customer_name} (${lead.reference || '#' + lead.id})`;
    document.getElementById('drawer-lead-meta').textContent = `${formatDate(lead.created_at)} · ${lead.lang ? lead.lang.toUpperCase() : 'FR'}`;

    const answers = lead.answers || {};
    const answerEntries = Object.entries(answers);
    const quote = lead.quote || {};
    const taxMin = quote.tax_min || {};
    const taxMax = quote.tax_max || {};
    const leadFollowups = state.followups.filter((f) => Number(f.lead_id) === Number(lead.id));
    const notesVal = lead.internal_notes !== undefined ? lead.internal_notes : (lead.notes || '');
    const photos = Array.isArray(lead.photos) ? lead.photos : [];
    const tierBadge = packageTierBadge(lead.package_tier);
    const pdfUrl = (lead.reference && lead.optout_token)
      ? `/quote/${encodeURIComponent(lead.reference)}?token=${encodeURIComponent(lead.optout_token)}`
      : (lead.quote_pdf_url || '');

    const body = document.getElementById('drawer-body');
    body.innerHTML = `
      <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px;margin-bottom:14px;">
        <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
          <span class="badge badge-${esc(lead.status)}">${esc(lead.status)}</span>
          ${tierBadge}
        </div>
        ${pdfUrl ? `<a href="${esc(pdfUrl)}" target="_blank" rel="noopener noreferrer" class="btn btn-outline btn-sm">${esc(t('quote_pdf_btn'))}</a>` : ''}
      </div>

      <div class="kv-grid">
        <div class="kv-box"><span>Courriel / Email</span><strong>${esc(lead.customer_email)}</strong></div>
        <div class="kv-box"><span>Téléphone / Phone</span><strong>${esc(lead.customer_phone || '—')}</strong></div>
        <div class="kv-box"><span>Code postal / Secteur</span><strong>${esc(lead.postal_code)} · ${esc(lead.borough || zoneLabel(lead.zone_id))}</strong></div>
        <div class="kv-box"><span>Service</span><strong>${esc(state.lang === 'en' ? lead.service_name_en : lead.service_name_fr)}</strong></div>
        ${lead.package_tier ? `<div class="kv-box"><span>${esc(t('drawer_package_tier'))}</span><div>${tierBadge}</div></div>` : ''}
      </div>

      <div class="card" style="padding:14px;margin-bottom:14px;">
        <strong style="display:block;margin-bottom:8px;">Ventilation TPS / TVQ (CAD)</strong>
        <div style="font-size:0.86rem;display:grid;gap:4px;">
          <div style="display:flex;justify-content:space-between;"><span>Sous-total / Subtotal:</span><strong>${esc(formatCAD(lead.subtotal_min_cents))} – ${esc(formatCAD(lead.subtotal_max_cents))}</strong></div>
          <div style="display:flex;justify-content:space-between;"><span>TPS (5 %):</span><span>${esc(formatCAD(taxMin.tps_cents || 0))} – ${esc(formatCAD(taxMax.tps_cents || 0))}</span></div>
          <div style="display:flex;justify-content:space-between;"><span>TVQ (9,975 %):</span><span>${esc(formatCAD(taxMin.tvq_cents || 0))} – ${esc(formatCAD(taxMax.tvq_cents || 0))}</span></div>
          <div style="display:flex;justify-content:space-between;border-top:1px solid var(--border);padding-top:6px;margin-top:4px;">
            <strong>Total TTC:</strong>
            <strong>${esc(formatCAD(lead.total_min_cents))} – ${esc(formatCAD(lead.total_max_cents))}</strong>
          </div>
        </div>
      </div>

      <div class="card" style="padding:14px;margin-bottom:14px;">
        <strong style="display:block;margin-bottom:8px;">${esc(t('drawer_photos_title'))} (${photos.length})</strong>
        ${photos.length ? `
          <div class="photo-thumb-grid">
            ${photos.map((p) => {
              const photoUrl = `/api/public/quotes/${encodeURIComponent(lead.reference)}/photos/${encodeURIComponent(p.stored_name)}?token=${encodeURIComponent(lead.optout_token || '')}`;
              return `
                <a href="${esc(photoUrl)}" target="_blank" rel="noopener noreferrer" class="photo-thumb-link" title="${esc(p.filename || p.stored_name)}">
                  <img src="${esc(photoUrl)}" alt="${esc(p.filename || 'Photo chantier')}" loading="lazy">
                  <span>${esc(p.filename || p.stored_name)}</span>
                </a>
              `;
            }).join('')}
          </div>
        ` : `<div style="font-size:0.83rem;color:var(--ink-soft);">${esc(t('drawer_no_photos'))}</div>`}
      </div>

      <div class="card" style="padding:14px;margin-bottom:14px;">
        <strong style="display:block;margin-bottom:8px;">Réponses &amp; Options</strong>
        ${answerEntries.length ? answerEntries.map(([k, v]) => `<div style="font-size:0.84rem;display:flex;justify-content:space-between;"><span>${esc(k)}</span><strong>${esc(v)}</strong></div>`).join('') : '<div style="font-size:0.84rem;color:var(--ink-soft);">—</div>'}
        ${Array.isArray(lead.addons) && lead.addons.length ? `<div style="margin-top:8px;font-size:0.82rem;color:var(--ink-muted);">Add-ons: ${esc(lead.addons.join(', '))}</div>` : ''}
      </div>

      <div class="card" style="padding:14px;margin-bottom:14px;background:var(--surface-subtle);">
        <strong style="display:block;margin-bottom:8px;">Audit de consentement — Loi 25 &amp; LCAP (CASL)</strong>
        <div style="font-size:0.8rem;display:grid;gap:4px;">
          <div><strong>Consentement / Consent:</strong> ${lead.consent_granted ? 'Oui / Yes' : 'Non / No'}</div>
          <div><strong>Horodatage / Timestamp:</strong> <span class="input-mono">${esc(lead.consent_timestamp || '—')}</span></div>
          <div><strong>Version / Texte:</strong> ${esc(lead.consent_version || lead.consent_text || 'v1-loi25')}</div>
          <div><strong>Empreinte IP / IP Hash:</strong> <span class="input-mono">${esc(lead.consent_ip_hash || '—')}</span></div>
          <div><strong>Désabonnement / Opt-out:</strong> ${lead.opted_out ? `Oui (${esc(formatDate(lead.opted_out_at))})` : 'Actif / Subscribed'}</div>
        </div>
      </div>

      <div class="card" style="padding:14px;margin-bottom:14px;">
        <strong style="display:block;margin-bottom:8px;">Historique des suivis (${leadFollowups.length})</strong>
        ${leadFollowups.length ? leadFollowups.map((f) => `
          <div style="font-size:0.8rem;padding:6px 0;border-bottom:1px solid var(--border);display:flex;justify-content:space-between;gap:8px;">
            <span><span class="badge badge-${esc(f.status)}">${esc(f.status)}</span> ${esc(f.channel)} — ${esc(f.subject || '')}</span>
            <span style="color:var(--ink-soft);white-space:nowrap;">${esc(formatDate(f.sent_at || f.scheduled_for))}</span>
          </div>
        `).join('') : '<div style="font-size:0.82rem;color:var(--ink-soft);">—</div>'}
      </div>

      <div class="field" style="margin-bottom:12px;">
        <label for="drawer-status-select">Statut pipeline</label>
        <select id="drawer-status-select" class="select">
          ${VALID_STATUSES.map((st) => `<option value="${st}" ${lead.status === st ? 'selected' : ''}>${st}</option>`).join('')}
        </select>
      </div>

      <div class="field" style="margin-bottom:14px;">
        <label for="drawer-notes">Notes internes</label>
        <textarea id="drawer-notes" class="textarea">${esc(notesVal)}</textarea>
      </div>

      <div style="display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;">
        <button type="button" id="drawer-delete-btn" class="btn btn-danger-outline">Supprimer définitivement (Loi 25)</button>
        <button type="button" id="drawer-save-btn" class="btn btn-primary">Enregistrer</button>
      </div>
    `;

    document.getElementById('drawer-save-btn').addEventListener('click', async () => {
      const nextStatus = document.getElementById('drawer-status-select').value;
      const nextNotes = document.getElementById('drawer-notes').value;
      try {
        await api(`/api/admin/tenants/${encodeURIComponent(state.currentSlug)}/leads/${lead.id}`, {
          method: 'PATCH',
          body: JSON.stringify({ status: nextStatus, notes: nextNotes, internal_notes: nextNotes })
        });
        showToast(t('saved'), 'success');
        closeLeadDrawer();
        await selectTenant(state.currentSlug);
      } catch (err) {
        showToast(err.message, 'error');
      }
    });

    document.getElementById('drawer-delete-btn').addEventListener('click', async () => {
      if (!window.confirm(t('confirm_delete_lead'))) return;
      try {
        await api(`/api/admin/tenants/${encodeURIComponent(state.currentSlug)}/leads/${lead.id}`, {
          method: 'DELETE'
        });
        showToast(t('deleted'), 'success');
        closeLeadDrawer();
        await selectTenant(state.currentSlug);
      } catch (err) {
        showToast(err.message, 'error');
      }
    });

    document.getElementById('lead-drawer-overlay').classList.remove('hidden');
  }

  function closeLeadDrawer() {
    document.getElementById('lead-drawer-overlay').classList.add('hidden');
  }

  // --- TAB 3: SERVICES & PRICING STUDIO ---
  function renderPricingStudio() {
    const ten = state.tenant;
    if (!ten) return;
    const cfg = ten.config || {};
    const tax = ten.tax || cfg.tax || { charge_taxes: true, tps_number: '', tvq_number: '' };

    const ps = document.getElementById('preset-select');
    if (ps && ten.industry && state.presets[ten.industry]) ps.value = ten.industry;

    document.getElementById('cfg-business-name').value = ten.name_fr || ten.business_name || '';
    document.getElementById('cfg-phone').value = ten.phone || '';
    document.getElementById('cfg-email').value = ten.email || '';
    document.getElementById('cfg-website').value = ten.website || cfg.website || '';
    document.getElementById('cfg-booking-url').value = ten.booking_url || '';
    document.getElementById('cfg-default-lang').value = ten.default_lang || 'fr';
    document.getElementById('cfg-tps-num').value = tax.tps_number || '';
    document.getElementById('cfg-tvq-num').value = tax.tvq_number || '';
    document.getElementById('cfg-charge-taxes').checked = tax.charge_taxes !== false;

    // Zones
    const zones = Array.isArray(ten.zones) ? ten.zones : (Array.isArray(cfg.zones) ? cfg.zones : []);
    const ze = document.getElementById('zones-editor');
    ze.innerHTML = zones.map((z, idx) => {
      const label = state.lang === 'en' ? (z.name_en || z.name_fr || z.id) : (z.name_fr || z.name_en || z.id);
      const dollars = ((Number(z.surcharge_cents) || 0) / 100).toFixed(2);
      return `
        <div class="zone-row" data-zone-idx="${idx}" style="display:flex;align-items:center;justify-content:space-between;gap:12px;">
          <label class="checkbox-row">
            <input type="checkbox" class="zone-enabled" ${z.enabled !== false ? 'checked' : ''}>
            <span>${esc(label)}</span>
          </label>
          <div style="display:flex;align-items:center;gap:6px;">
            <span style="font-size:0.8rem;color:var(--ink-soft);">+$ CAD</span>
            <input type="number" step="0.01" min="0" class="input zone-surcharge" value="${esc(dollars)}" style="width:105px;">
          </div>
        </div>
      `;
    }).join('');

    // Services
    renderServicesEditor();
  }

  function getWorkingServices() {
    const ten = state.tenant || {};
    return Array.isArray(ten.services) ? ten.services : (Array.isArray(ten.config && ten.config.services) ? ten.config.services : []);
  }

  function renderServicesEditor() {
    const services = getWorkingServices();
    const container = document.getElementById('services-editor');
    container.innerHTML = services.map((svc, sIdx) => {
      const baseDollars = ((Number(svc.base_cents) || 0) / 100).toFixed(2);
      const addons = Array.isArray(svc.addons) ? svc.addons : [];
      return `
        <div class="service-item" data-service-idx="${sIdx}">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;gap:10px;">
            <strong>#${sIdx + 1} · ${esc(svc.name_fr || svc.id || 'Service')}</strong>
            <button type="button" class="btn btn-danger-outline btn-sm remove-service-btn" data-sidx="${sIdx}">✕</button>
          </div>
          <div class="grid-4" style="gap:10px;margin-bottom:0;">
            <div class="field">
              <label>Nom FR</label>
              <input type="text" class="input svc-name-fr" value="${esc(svc.name_fr || '')}">
            </div>
            <div class="field">
              <label>Name EN</label>
              <input type="text" class="input svc-name-en" value="${esc(svc.name_en || '')}">
            </div>
            <div class="field">
              <label>Prix de base ($ CAD)</label>
              <input type="number" step="0.01" min="0" class="input svc-base" value="${esc(baseDollars)}">
            </div>
            <div class="field">
              <label>Fourchette / Spread (%)</label>
              <input type="number" step="1" min="0" max="100" class="input svc-spread" value="${esc(svc.spread_pct ?? 12)}">
            </div>
          </div>

          <div class="addon-list">
            <div style="display:flex;justify-content:space-between;align-items:center;">
              <span style="font-size:0.78rem;font-weight:700;color:var(--ink-soft);">Options additionnelles (Add-ons)</span>
              <button type="button" class="btn btn-outline btn-sm add-addon-btn" data-sidx="${sIdx}">+ Option</button>
            </div>
            ${addons.map((ad, aIdx) => `
              <div class="addon-row" data-addon-idx="${aIdx}">
                <input type="text" class="input addon-fr" placeholder="Libellé FR" value="${esc(ad.label_fr || '')}">
                <input type="text" class="input addon-en" placeholder="Label EN" value="${esc(ad.label_en || '')}">
                <input type="number" step="0.01" min="0" class="input addon-price" value="${esc(((Number(ad.price_cents) || 0) / 100).toFixed(2))}">
                <button type="button" class="btn btn-danger-outline btn-sm remove-addon-btn" data-sidx="${sIdx}" data-aidx="${aIdx}">✕</button>
              </div>
            `).join('')}
          </div>
        </div>
      `;
    }).join('');
  }

  function syncServicesFromDOM() {
    const services = getWorkingServices();
    document.querySelectorAll('#services-editor .service-item').forEach((card) => {
      const idx = Number(card.getAttribute('data-service-idx'));
      const svc = services[idx];
      if (!svc) return;
      svc.name_fr = card.querySelector('.svc-name-fr').value.trim();
      svc.name_en = card.querySelector('.svc-name-en').value.trim() || svc.name_fr;
      svc.base_cents = Math.max(0, Math.round((parseFloat(card.querySelector('.svc-base').value) || 0) * 100));
      svc.spread_pct = Math.max(0, Math.round(parseFloat(card.querySelector('.svc-spread').value) || 0));

      const addons = Array.isArray(svc.addons) ? svc.addons : [];
      card.querySelectorAll('.addon-row').forEach((row) => {
        const aIdx = Number(row.getAttribute('data-addon-idx'));
        if (!addons[aIdx]) return;
        addons[aIdx].label_fr = row.querySelector('.addon-fr').value.trim();
        addons[aIdx].label_en = row.querySelector('.addon-en').value.trim() || addons[aIdx].label_fr;
        addons[aIdx].price_cents = Math.max(0, Math.round((parseFloat(row.querySelector('.addon-price').value) || 0) * 100));
      });
      svc.addons = addons;
    });
    return services;
  }

  async function savePricingStudio() {
    if (!state.tenant) return;
    const services = syncServicesFromDOM();
    const zones = Array.isArray(state.tenant.zones) ? state.tenant.zones : (state.tenant.config?.zones || []);
    document.querySelectorAll('#zones-editor .zone-row').forEach((row) => {
      const idx = Number(row.getAttribute('data-zone-idx'));
      if (!zones[idx]) return;
      zones[idx].enabled = row.querySelector('.zone-enabled').checked;
      zones[idx].surcharge_cents = Math.max(0, Math.round((parseFloat(row.querySelector('.zone-surcharge').value) || 0) * 100));
    });

    const bizName = document.getElementById('cfg-business-name').value.trim();
    const tax = {
      charge_taxes: document.getElementById('cfg-charge-taxes').checked,
      tps_number: document.getElementById('cfg-tps-num').value.trim(),
      tvq_number: document.getElementById('cfg-tvq-num').value.trim()
    };

    const nextConfig = {
      ...(state.tenant.config || {}),
      website: document.getElementById('cfg-website').value.trim(),
      services,
      zones,
      tax
    };

    try {
      const res = await api(`/api/admin/tenants/${encodeURIComponent(state.currentSlug)}`, {
        method: 'PUT',
        body: JSON.stringify({
          name_fr: bizName || state.tenant.name_fr,
          name_en: state.tenant.name_en || bizName,
          phone: document.getElementById('cfg-phone').value.trim(),
          email: document.getElementById('cfg-email').value.trim(),
          booking_url: document.getElementById('cfg-booking-url').value.trim(),
          default_lang: document.getElementById('cfg-default-lang').value,
          services,
          zones,
          tax,
          config: nextConfig
        })
      });
      state.tenant = res.tenant;
      showToast(t('saved'), 'success');
      await bootstrapWorkspace();
    } catch (err) {
      showToast(err.message, 'error');
    }
  }

  // --- TAB 4: FOLLOW-UPS & OUTBOX ---
  function renderFollowupsTab() {
    const ten = state.tenant || {};
    const templates = Array.isArray(state.templates) ? state.templates : [];
    const te = document.getElementById('templates-editor');

    te.innerHTML = templates.map((tpl, idx) => {
      const stepTitle = state.lang === 'en'
        ? (tpl.label_en || tpl.label_fr || `Step ${idx + 1}`)
        : (tpl.label_fr || tpl.label_en || `Étape ${idx + 1}`);
      return `
        <div class="template-card" data-tpl-idx="${idx}">
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:10px;">
            <label class="checkbox-row">
              <input type="checkbox" class="tpl-enabled" ${tpl.enabled !== false ? 'checked' : ''}>
              <span>${esc(stepTitle)}</span>
            </label>
            <div style="display:flex;gap:8px;align-items:center;">
              <select class="select tpl-channel" style="width:auto;">
                <option value="email" ${tpl.channel === 'email' ? 'selected' : ''}>Email</option>
                <option value="sms" ${tpl.channel === 'sms' ? 'selected' : ''}>SMS</option>
                <option value="webhook" ${tpl.channel === 'webhook' ? 'selected' : ''}>Webhook</option>
              </select>
              <label style="font-size:0.78rem;color:var(--ink-soft);">Délai (min):</label>
              <input type="number" min="0" class="input tpl-delay" value="${esc(tpl.delay_minutes ?? 0)}" style="width:95px;">
            </div>
          </div>

          <div class="grid-2" style="gap:10px;margin-bottom:10px;">
            <div class="field">
              <label>Sujet FR</label>
              <input type="text" class="input tpl-sub-fr tpl-focusable" value="${esc(tpl.subject_fr || '')}">
            </div>
            <div class="field">
              <label>Subject EN</label>
              <input type="text" class="input tpl-sub-en tpl-focusable" value="${esc(tpl.subject_en || '')}">
            </div>
          </div>

          <div class="grid-2" style="gap:10px;">
            <div class="field">
              <label>Message FR</label>
              <textarea class="textarea tpl-body-fr tpl-focusable">${esc(tpl.body_fr || '')}</textarea>
            </div>
            <div class="field">
              <label>Message EN</label>
              <textarea class="textarea tpl-body-en tpl-focusable">${esc(tpl.body_en || '')}</textarea>
            </div>
          </div>
        </div>
      `;
    }).join('');

    // Track focused input for merge-tag insertion
    te.querySelectorAll('.tpl-focusable').forEach((el) => {
      el.addEventListener('focus', () => { state.lastFocusedTemplateInput = el; });
    });

    // Outbox table
    const ob = document.getElementById('outbox-tbody');
    if (state.followups.length === 0) {
      ob.innerHTML = `<tr><td colspan="6" style="color:var(--ink-soft);text-align:center;padding:20px;">${esc(t('no_followups'))}</td></tr>`;
    } else {
      ob.innerHTML = state.followups.map((f, idx) => `
        <tr>
          <td><span class="badge badge-${esc(f.status)}">${esc(f.status)}</span></td>
          <td>${esc(f.channel)}</td>
          <td>
            <strong>${esc(f.customer_name || '')}</strong><br>
            <span style="font-size:0.78rem;color:var(--ink-soft);">${esc(f.recipient)}</span>
          </td>
          <td>${esc(f.subject || (f.body || '').slice(0, 60))}</td>
          <td style="white-space:nowrap;font-size:0.78rem;">${esc(formatDate(f.sent_at || f.scheduled_for))}</td>
          <td><button type="button" class="btn btn-outline btn-sm preview-fu-btn" data-fu-idx="${idx}">${esc(t('preview'))}</button></td>
        </tr>
      `).join('');
    }

    // Integrations
    document.getElementById('int-webhook-url').value = ten.webhook_url || '';
    document.getElementById('int-webhook-secret').value = ten.webhook_secret || '';
    document.getElementById('int-notify-email').value = (ten.config && ten.config.notify_email) || ten.email || '';
  }

  function collectTemplatesFromDOM() {
    const out = [];
    document.querySelectorAll('#templates-editor .template-card').forEach((card, idx) => {
      const orig = state.templates[idx] || {};
      out.push({
        ...orig,
        step_index: orig.step_index ?? idx,
        enabled: card.querySelector('.tpl-enabled').checked,
        channel: card.querySelector('.tpl-channel').value,
        delay_minutes: Math.max(0, parseInt(card.querySelector('.tpl-delay').value, 10) || 0),
        subject_fr: card.querySelector('.tpl-sub-fr').value,
        subject_en: card.querySelector('.tpl-sub-en').value,
        body_fr: card.querySelector('.tpl-body-fr').value,
        body_en: card.querySelector('.tpl-body-en').value
      });
    });
    return out;
  }

  // --- TAB 5: APPEARANCE & LIVE PREVIEW ---
  function renderAppearanceTab() {
    const ten = state.tenant;
    if (!ten) return;
    const cfg = ten.config || {};
    const b = cfg.branding || {};

    const primary = b.primary_color || ten.brand_color || '#0F766E';
    const accent = b.accent_color || '#14B8A6';
    const initials = b.logo_text || b.logo_initials || (ten.name_fr || ten.slug || 'DM').slice(0, 2).toUpperCase();

    document.getElementById('app-primary-color').value = /^#[0-9a-f]{6}$/i.test(primary) ? primary : '#0f766e';
    document.getElementById('app-primary-hex').value = primary;
    document.getElementById('app-accent-color').value = /^#[0-9a-f]{6}$/i.test(accent) ? accent : '#14b8a6';
    document.getElementById('app-accent-hex').value = accent;
    document.getElementById('app-initials').value = initials;
    document.getElementById('app-lang').value = ten.default_lang || 'fr';
    document.getElementById('app-position').value = b.position || 'bottom-right';
    document.getElementById('app-reveal').value = b.reveal_mode || 'instant';
    document.getElementById('app-theme').value = b.theme || 'light';
    document.getElementById('app-radius').value = b.radius || 'rounded';
    document.getElementById('app-rbq').value = b.rbq_number || '';
    document.getElementById('app-insured').checked = Boolean(b.insured_badge);
    document.getElementById('app-hide-branding').checked = Boolean(b.hide_branding);
    document.getElementById('app-sla-fr').value = b.response_sla_fr || '';
    document.getElementById('app-sla-en').value = b.response_sla_en || '';
    document.getElementById('app-launcher-fr').value = b.launcher_label_fr || 'Soumission gratuite';
    document.getElementById('app-launcher-en').value = b.launcher_label_en || 'Free Quote';
    document.getElementById('app-headline-fr').value = b.headline_fr || 'Estimation instantanée en ligne';
    document.getElementById('app-headline-en').value = b.headline_en || 'Instant online estimate';

    mountAppearancePreview();
  }

  function buildBrandingFromDOM() {
    const existing = (state.tenant && state.tenant.config && state.tenant.config.branding) || {};
    return {
      ...existing,
      primary_color: document.getElementById('app-primary-hex').value.trim() || '#0F766E',
      accent_color: document.getElementById('app-accent-hex').value.trim() || '#14B8A6',
      logo_text: document.getElementById('app-initials').value.trim() || 'DM',
      position: document.getElementById('app-position').value,
      reveal_mode: document.getElementById('app-reveal').value,
      theme: document.getElementById('app-theme').value || 'light',
      radius: document.getElementById('app-radius').value || 'rounded',
      rbq_number: document.getElementById('app-rbq').value.trim(),
      insured_badge: document.getElementById('app-insured').checked,
      hide_branding: document.getElementById('app-hide-branding').checked,
      response_sla_fr: document.getElementById('app-sla-fr').value.trim(),
      response_sla_en: document.getElementById('app-sla-en').value.trim(),
      launcher_label_fr: document.getElementById('app-launcher-fr').value.trim(),
      launcher_label_en: document.getElementById('app-launcher-en').value.trim(),
      headline_fr: document.getElementById('app-headline-fr').value.trim(),
      headline_en: document.getElementById('app-headline-en').value.trim()
    };
  }

  function mountAppearancePreview() {
    const mountEl = document.getElementById('appearance-preview-mount');
    if (!mountEl || !state.currentSlug) return;
    const branding = buildBrandingFromDOM();
    const wLang = document.getElementById('app-lang').value || 'fr';
    document.getElementById('preview-lang-pill').textContent = wLang.toUpperCase();
    const previewBox = mountEl.closest('.preview-box');
    if (previewBox) {
      previewBox.classList.toggle('preview-dark', branding.theme === 'dark');
    }

    if (window.DevisMTL && typeof window.DevisMTL.mount === 'function') {
      window.DevisMTL.mount(mountEl, {
        tenant: state.currentSlug,
        mode: 'inline',
        lang: wLang,
        configOverride: {
          default_lang: wLang,
          branding
        }
      });
    } else {
      setTimeout(mountAppearancePreview, 100);
    }
  }

  // --- TAB 6: INSTALL CENTER & PURE-JS QR GENERATOR ---
  function renderInstallTab() {
    if (!state.currentSlug) return;
    const slug = state.currentSlug;
    const origin = window.location.origin;
    const directUrl = `${origin}/q/${slug}`;

    document.getElementById('snip-floating').textContent =
      `<script src="${origin}/widget.js" data-tenant="${slug}" async><\/script>`;

    document.getElementById('snip-inline').textContent =
      `<div data-devis-mtl-inline data-tenant="${slug}"></div>\n<script src="${origin}/widget.js" async><\/script>`;

    document.getElementById('snip-iframe').textContent =
      `<iframe id="devismtl-embed-${slug}" src="${origin}/embed/${slug}" style="width:100%;border:0;min-height:620px;" loading="lazy"></iframe>\n` +
      `<script>window.addEventListener('message',function(e){if(e.data&&e.data.type==='devis-mtl:resize'&&e.data.height){var f=document.getElementById('devismtl-embed-${slug}');if(f)f.style.height=e.data.height+'px';}});<\/script>`;

    document.getElementById('snip-direct').textContent = directUrl;

    // Generate crisp scannable SVG QR Code
    const qrContainer = document.getElementById('qr-svg-container');
    qrContainer.innerHTML = generateQRCodeSVG(directUrl, 176);

    // Platform guides
    const guides = state.lang === 'fr' ? [
      {
        name: 'WordPress (Block HTML / WPCode / Elementor)',
        steps: [
          'Copiez le « Script flottant universel » ou l’« Intégration en ligne » ci-dessus.',
          'Dans WordPress, utilisez l’extension gratuite WPCode (Header & Footer) et collez le script dans le pied de page (Footer) pour l’afficher partout.',
          'Ou ajoutez un bloc « HTML personnalisé » (ou widget HTML dans Elementor) sur votre page Soumission et enregistrez.'
        ]
      },
      {
        name: 'Wix (Intégration HTML / Paramètres)',
        steps: [
          'Pour le bouton flottant : ouvrez Paramètres → Code personnalisé → Ajouter un code dans Body - fin.',
          'Pour l’affichage dans une section : cliquez + Ajouter → Intégrer du code → Code HTML et collez le code Iframe auto-dimensionné.'
        ]
      },
      {
        name: 'Squarespace (Code Block / Injection)',
        steps: [
          'Allez dans Paramètres → Avancé → Injection de code → Pied de page pour installer le script flottant sur tout le site.',
          'Ou ajoutez un bloc « Code » sur votre page de contact avec le snippet en ligne.'
        ]
      },
      {
        name: 'Shopify (theme.liquid / Section Liquid)',
        steps: [
          'Dans Boutique en ligne → Thèmes → Modifier le code, ouvrez layout/theme.liquid.',
          'Collez le script flottant juste avant la balise </body> et enregistrez.'
        ]
      },
      {
        name: 'Webflow (Embed / Footer Code)',
        steps: [
          'Ouvrez Project Settings → Custom Code → Footer Code pour coller le script flottant.',
          'Ou glissez un élément « Embed » dans votre page pour afficher le calculateur en ligne.'
        ]
      },
      {
        name: 'GoDaddy (Website Builder HTML Section)',
        steps: [
          'Modifiez votre site → Ajouter une section → Fichiers et Web → HTML.',
          'Collez le snippet Iframe ou en ligne, ajustez la hauteur et publiez.'
        ]
      },
      {
        name: 'HTML Statique / React / Next.js',
        steps: [
          'Collez simplement le script flottant avant </body> ou montez-le dynamiquement via window.DevisMTL.mount(el, { tenant: "' + slug + '", mode: "inline" }).'
        ]
      }
    ] : [
      {
        name: 'WordPress (HTML Block / WPCode / Elementor)',
        steps: [
          'Copy the Universal Floating Script or Inline Embed snippet above.',
          'In WordPress, paste the floating script into WPCode → Footer to enable it site-wide.',
          'Or add a Custom HTML block (or Elementor HTML widget) on your Quote page and publish.'
        ]
      },
      {
        name: 'Wix (Custom Code / HTML Embed)',
        steps: [
          'For the floating launcher: go to Settings → Custom Code → Add Code to Body - end.',
          'For an inline section: click + Add → Embed Code → Embed HTML and paste the Auto-Resizing Iframe snippet.'
        ]
      },
      {
        name: 'Squarespace (Code Block / Code Injection)',
        steps: [
          'Open Settings → Advanced → Code Injection → Footer to install the floating script site-wide.',
          'Or insert a Code Block on your Estimate page with the Inline Embed snippet.'
        ]
      },
      {
        name: 'Shopify (theme.liquid / Custom Liquid)',
        steps: [
          'Open Online Store → Themes → Edit Code → layout/theme.liquid.',
          'Paste the Universal Floating Script right before </body> and save.'
        ]
      },
      {
        name: 'Webflow (Embed / Footer Code)',
        steps: [
          'Go to Project Settings → Custom Code → Footer Code and paste the floating script.',
          'Or drop an Embed element anywhere on a page for an inline calculator.'
        ]
      },
      {
        name: 'GoDaddy (Website Builder HTML Section)',
        steps: [
          'Edit your page → Add Section → Files & Web → HTML.',
          'Paste the Inline or Iframe snippet and publish.'
        ]
      },
      {
        name: 'Plain HTML / React / Next.js',
        steps: [
          'Include the floating script before </body> or call window.DevisMTL.mount(el, { tenant: "' + slug + '", mode: "inline" }).'
        ]
      }
    ];

    document.getElementById('platform-guides').innerHTML = guides.map((g) => `
      <details class="guide-item">
        <summary>${esc(g.name)}</summary>
        <ol>${g.steps.map((s) => `<li>${esc(s)}</li>`).join('')}</ol>
      </details>
    `).join('');
  }

  // --- Pure-JS QR Code SVG Generator (ISO/IEC 18004 Byte Mode, ECC-M, Versions 1-6) ---
  function generateQRCodeSVG(text, pxSize = 176) {
    const bytes = new TextEncoder().encode(text);
    // Version capacities (ECC-M total data codewords, ec per block, blocks, align centers)
    const SPECS = [
      null,
      { v: 1, size: 21, dataCw: 16, ecPerBlock: 10, blocks: 1, align: [] },
      { v: 2, size: 25, dataCw: 28, ecPerBlock: 16, blocks: 1, align: [6, 18] },
      { v: 3, size: 29, dataCw: 44, ecPerBlock: 26, blocks: 1, align: [6, 22] },
      { v: 4, size: 33, dataCw: 64, ecPerBlock: 18, blocks: 2, align: [6, 26] },
      { v: 5, size: 37, dataCw: 86, ecPerBlock: 24, blocks: 2, align: [6, 30] },
      { v: 6, size: 41, dataCw: 108, ecPerBlock: 16, blocks: 4, align: [6, 20, 34] }
    ];
    let spec = SPECS.slice(1).find((s) => bytes.length + 2 <= s.dataCw);
    if (!spec) spec = SPECS[6];
    const maxBytes = spec.dataCw - 2;
    const payload = bytes.slice(0, maxBytes);

    // GF(256) log/exp tables (poly 0x11d)
    const EXP = new Uint8Array(512);
    const LOG = new Uint8Array(256);
    let x = 1;
    for (let i = 0; i < 255; i++) {
      EXP[i] = x;
      EXP[i + 255] = x;
      LOG[x] = i;
      x <<= 1;
      if (x & 0x100) x ^= 0x11d;
    }
    const gfMul = (a, b) => (a === 0 || b === 0 ? 0 : EXP[LOG[a] + LOG[b]]);

    function rsGenPoly(deg) {
      let p = [1];
      for (let i = 0; i < deg; i++) {
        const next = new Array(p.length + 1).fill(0);
        const factor = EXP[i];
        for (let j = 0; j < p.length; j++) {
          next[j] ^= p[j];
          next[j + 1] ^= gfMul(p[j], factor);
        }
        p = next;
      }
      return p;
    }

    function rsRemainder(data, ecLen) {
      const gen = rsGenPoly(ecLen);
      const res = new Uint8Array(data.length + ecLen);
      res.set(data);
      for (let i = 0; i < data.length; i++) {
        const coef = res[i];
        if (coef !== 0) {
          for (let j = 0; j < gen.length; j++) {
            res[i + j] ^= gfMul(gen[j], coef);
          }
        }
      }
      return res.slice(data.length);
    }

    // Build bit stream: Mode 0100 (4 bits) + len (8 bits) + bytes + terminator + pad
    const bits = [];
    const pushBits = (val, len) => {
      for (let i = len - 1; i >= 0; i--) bits.push((val >>> i) & 1);
    };
    pushBits(0b0100, 4);
    pushBits(payload.length, 8);
    for (const b of payload) pushBits(b, 8);
    const totalDataBits = spec.dataCw * 8;
    const termLen = Math.min(4, totalDataBits - bits.length);
    pushBits(0, termLen);
    while (bits.length % 8 !== 0) bits.push(0);
    const padBytes = [0xec, 0x11];
    let pIdx = 0;
    while (bits.length < totalDataBits) {
      pushBits(padBytes[pIdx % 2], 8);
      pIdx++;
    }

    const dataBytes = new Uint8Array(spec.dataCw);
    for (let i = 0; i < spec.dataCw; i++) {
      let val = 0;
      for (let b = 0; b < 8; b++) val = (val << 1) | bits[i * 8 + b];
      dataBytes[i] = val;
    }

    // Split into blocks & compute ECC
    const blockLen = Math.floor(spec.dataCw / spec.blocks);
    const dataBlocks = [];
    const ecBlocks = [];
    for (let b = 0; b < spec.blocks; b++) {
      const slice = dataBytes.slice(b * blockLen, (b + 1) * blockLen);
      dataBlocks.push(slice);
      ecBlocks.push(rsRemainder(slice, spec.ecPerBlock));
    }
    const finalCw = [];
    for (let i = 0; i < blockLen; i++) {
      for (let b = 0; b < spec.blocks; b++) finalCw.push(dataBlocks[b][i]);
    }
    for (let i = 0; i < spec.ecPerBlock; i++) {
      for (let b = 0; b < spec.blocks; b++) finalCw.push(ecBlocks[b][i]);
    }

    // Matrix initialization
    const N = spec.size;
    const mat = Array.from({ length: N }, () => new Int8Array(N).fill(-1));
    const isFunc = Array.from({ length: N }, () => new Uint8Array(N));

    function setMod(r, c, val, func = true) {
      if (r < 0 || r >= N || c < 0 || c >= N) return;
      mat[r][c] = val ? 1 : 0;
      if (func) isFunc[r][c] = 1;
    }

    function drawFinder(r0, c0) {
      for (let dr = -1; dr <= 7; dr++) {
        for (let dc = -1; dc <= 7; dc++) {
          const r = r0 + dr;
          const c = c0 + dc;
          if (r < 0 || r >= N || c < 0 || c >= N) continue;
          const inBox = dr >= 0 && dr <= 6 && dc >= 0 && dc <= 6;
          const dark = inBox && (dr === 0 || dr === 6 || dc === 0 || dc === 6 || (dr >= 2 && dr <= 4 && dc >= 2 && dc <= 4));
          setMod(r, c, dark ? 1 : 0, true);
        }
      }
    }
    drawFinder(0, 0);
    drawFinder(0, N - 7);
    drawFinder(N - 7, 0);

    // Alignment patterns
    if (spec.align.length >= 2) {
      for (const r of spec.align) {
        for (const c of spec.align) {
          if (isFunc[r][c]) continue;
          for (let dr = -2; dr <= 2; dr++) {
            for (let dc = -2; dc <= 2; dc++) {
              const dark = Math.max(Math.abs(dr), Math.abs(dc)) !== 1;
              setMod(r + dr, c + dc, dark ? 1 : 0, true);
            }
          }
        }
      }
    }

    // Timing patterns
    for (let i = 8; i < N - 8; i++) {
      const bit = i % 2 === 0 ? 1 : 0;
      if (!isFunc[6][i]) setMod(6, i, bit, true);
      if (!isFunc[i][6]) setMod(i, 6, bit, true);
    }

    // Dark module & reserve format info
    setMod(N - 8, 8, 1, true);
    for (let i = 0; i < 9; i++) {
      if (!isFunc[8][i]) isFunc[8][i] = 1;
      if (!isFunc[i][8]) isFunc[i][8] = 1;
    }
    for (let i = 0; i < 8; i++) {
      if (!isFunc[8][N - 1 - i]) isFunc[8][N - 1 - i] = 1;
      if (!isFunc[N - 1 - i][8]) isFunc[N - 1 - i][8] = 1;
    }

    // Place data bits (zigzag)
    let bitIdx = 0;
    const totalBits = finalCw.length * 8;
    let up = true;
    for (let right = N - 1; right >= 1; right -= 2) {
      if (right === 6) right = 5;
      for (let vert = 0; vert < N; vert++) {
        const r = up ? N - 1 - vert : vert;
        for (let lr = 0; lr < 2; lr++) {
          const c = right - lr;
          if (!isFunc[r][c]) {
            let b = 0;
            if (bitIdx < totalBits) {
              b = (finalCw[bitIdx >> 3] >>> (7 - (bitIdx & 7))) & 1;
            }
            mat[r][c] = b;
            bitIdx++;
          }
        }
      }
      up = !up;
    }

    // Apply Mask 0 ((r + c) % 2 === 0) or choose best mask 0..7
    const maskFn = [
      (r, c) => (r + c) % 2 === 0,
      (r) => r % 2 === 0,
      (_r, c) => c % 3 === 0,
      (r, c) => (r + c) % 3 === 0,
      (r, c) => (Math.floor(r / 2) + Math.floor(c / 3)) % 2 === 0,
      (r, c) => ((r * c) % 2) + ((r * c) % 3) === 0,
      (r, c) => (((r * c) % 2) + ((r * c) % 3)) % 2 === 0,
      (r, c) => (((r + c) % 2) + ((r * c) % 3)) % 2 === 0
    ];

    function applyFormat(mGrid, maskId) {
      // ECC M = 00 -> data5 = (00 << 3) | maskId
      let d = maskId & 7;
      let rem = d << 10;
      for (let i = 14; i >= 10; i--) {
        if ((rem >>> i) & 1) rem ^= 0x537 << (i - 10);
      }
      const fmt = ((d << 10) | rem) ^ 0x5412;
      for (let i = 0; i <= 5; i++) mGrid[8][i] = (fmt >>> i) & 1;
      mGrid[8][7] = (fmt >>> 6) & 1;
      mGrid[8][8] = (fmt >>> 7) & 1;
      mGrid[7][8] = (fmt >>> 8) & 1;
      for (let i = 9; i < 15; i++) mGrid[14 - i][8] = (fmt >>> i) & 1;

      for (let i = 0; i < 8; i++) mGrid[8][N - 1 - i] = (fmt >>> i) & 1;
      for (let i = 8; i < 15; i++) mGrid[N - 15 + i][8] = (fmt >>> i) & 1;
    }

    function penalty(g) {
      let score = 0;
      for (let r = 0; r < N; r++) {
        let run = 1;
        for (let c = 1; c < N; c++) {
          if (g[r][c] === g[r][c - 1]) {
            run++;
            if (run === 5) score += 3;
            else if (run > 5) score += 1;
          } else run = 1;
        }
      }
      for (let c = 0; c < N; c++) {
        let run = 1;
        for (let r = 1; r < N; r++) {
          if (g[r][c] === g[r - 1][c]) {
            run++;
            if (run === 5) score += 3;
            else if (run > 5) score += 1;
          } else run = 1;
        }
      }
      return score;
    }

    let bestGrid = null;
    let bestScore = Infinity;
    for (let m = 0; m < 8; m++) {
      const g = mat.map((row, r) => row.map((v, c) => (isFunc[r][c] ? v : (v ^ (maskFn[m](r, c) ? 1 : 0)))));
      applyFormat(g, m);
      const sc = penalty(g);
      if (sc < bestScore) {
        bestScore = sc;
        bestGrid = g;
      }
    }

    const quiet = 4;
    const vb = N + quiet * 2;
    let rects = '';
    for (let r = 0; r < N; r++) {
      for (let c = 0; c < N; c++) {
        if (bestGrid[r][c] === 1) {
          rects += `<rect x="${c + quiet}" y="${r + quiet}" width="1" height="1"/>`;
        }
      }
    }
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${vb} ${vb}" width="${pxSize}" height="${pxSize}" shape-rendering="crispEdges"><rect width="${vb}" height="${vb}" fill="#ffffff"/><g fill="#0f172a">${rects}</g></svg>`;
  }

  // --- Event Wiring ---
  function bindEvents() {
    // Language toggle
    document.querySelectorAll('[data-lang-btn]').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.lang = btn.getAttribute('data-lang-btn') === 'en' ? 'en' : 'fr';
        applyI18n();
        if (state.user) {
          renderPresetDropdowns();
          renderTenantSelector();
          renderAllTabs();
        }
      });
    });

    // Login form
    document.getElementById('login-form').addEventListener('submit', (e) => {
      e.preventDefault();
      doLogin(
        document.getElementById('login-email').value.trim(),
        document.getElementById('login-password').value
      );
    });

    document.getElementById('demo-signin-btn').addEventListener('click', () => {
      document.getElementById('login-email').value = DEMO_EMAIL;
      document.getElementById('login-password').value = DEMO_PASS;
      doLogin(DEMO_EMAIL, DEMO_PASS);
    });

    document.getElementById('logout-btn').addEventListener('click', doLogout);

    // Tenant switcher
    document.getElementById('tenant-select').addEventListener('change', (e) => {
      selectTenant(e.target.value);
    });

    // Tabs
    document.querySelectorAll('.tab-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const tab = btn.getAttribute('data-tab');
        state.activeTab = tab;
        document.querySelectorAll('.tab-btn').forEach((b) => b.classList.toggle('active', b === btn));
        document.querySelectorAll('.tab-panel').forEach((p) => p.classList.toggle('hidden', p.id !== `tab-${tab}`));
        if (tab === 'appearance') mountAppearancePreview();
      });
    });

    // New Tenant modal
    const closeNT = () => document.getElementById('new-tenant-overlay').classList.add('hidden');
    document.getElementById('open-new-tenant-btn').addEventListener('click', () => {
      document.getElementById('new-tenant-overlay').classList.remove('hidden');
    });
    document.getElementById('close-new-tenant-btn').addEventListener('click', closeNT);
    document.getElementById('cancel-new-tenant-btn').addEventListener('click', closeNT);
    document.getElementById('new-tenant-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const bizName = document.getElementById('nt-name').value.trim();
      const rawSlug = document.getElementById('nt-slug').value.trim();
      const autoSlug = (rawSlug || bizName)
        .normalize('NFD').replace(/[\u0300-\u036f]/g, '')
        .toLowerCase()
        .replace(/[^a-z0-9]+/g, '-')
        .replace(/^-+|-+$/g, '') || ('client-' + Date.now());
      const payload = {
        business_name: bizName,
        name_fr: bizName,
        name_en: bizName,
        slug: autoSlug,
        industry: document.getElementById('nt-industry').value,
        default_lang: document.getElementById('nt-lang').value,
        phone: document.getElementById('nt-phone').value.trim(),
        email: document.getElementById('nt-email').value.trim(),
        website: document.getElementById('nt-website').value.trim(),
        booking_url: document.getElementById('nt-booking').value.trim()
      };
      try {
        const res = await api('/api/admin/tenants', {
          method: 'POST',
          body: JSON.stringify(payload)
        });
        closeNT();
        document.getElementById('new-tenant-form').reset();
        state.currentSlug = res.tenant.slug;
        await bootstrapWorkspace();
        showToast(t('saved'), 'success');
      } catch (err) {
        showToast(err.message, 'error');
      }
    });

    // Overview refresh & recent lead click
    document.getElementById('ov-refresh-btn').addEventListener('click', () => selectTenant(state.currentSlug));
    document.getElementById('recent-leads-tbody').addEventListener('click', (e) => {
      const tr = e.target.closest('[data-open-lead]');
      if (tr) openLeadDrawer(tr.getAttribute('data-open-lead'));
    });

    // Leads filters & inline status change & drawer
    document.getElementById('leads-refresh-btn').addEventListener('click', loadFilteredLeads);
    document.getElementById('lead-status-filter').addEventListener('change', loadFilteredLeads);
    document.getElementById('lead-zone-filter').addEventListener('change', loadFilteredLeads);
    document.getElementById('lead-search').addEventListener('keydown', (e) => {
      if (e.key === 'Enter') loadFilteredLeads();
    });

    document.getElementById('leads-tbody').addEventListener('change', async (e) => {
      if (!e.target.classList.contains('lead-row-status')) return;
      const leadId = e.target.getAttribute('data-lead-id');
      const status = e.target.value;
      try {
        await api(`/api/admin/tenants/${encodeURIComponent(state.currentSlug)}/leads/${leadId}`, {
          method: 'PATCH',
          body: JSON.stringify({ status })
        });
        showToast(t('saved'), 'success');
        await selectTenant(state.currentSlug);
      } catch (err) {
        showToast(err.message, 'error');
      }
    });

    document.getElementById('leads-tbody').addEventListener('click', (e) => {
      const btn = e.target.closest('[data-open-lead]');
      if (btn) openLeadDrawer(btn.getAttribute('data-open-lead'));
    });

    document.getElementById('close-drawer-btn').addEventListener('click', closeLeadDrawer);
    document.getElementById('lead-drawer-overlay').addEventListener('click', (e) => {
      if (e.target.id === 'lead-drawer-overlay') closeLeadDrawer();
    });

    // Pricing Studio
    document.getElementById('apply-preset-btn').addEventListener('click', async () => {
      if (!window.confirm(t('confirm_preset'))) return;
      const industry = document.getElementById('preset-select').value;
      try {
        const res = await api(`/api/admin/tenants/${encodeURIComponent(state.currentSlug)}/apply-preset`, {
          method: 'POST',
          body: JSON.stringify({ preset_id: industry, industry })
        });
        state.tenant = res.tenant;
        renderPricingStudio();
        mountAppearancePreview();
        showToast(t('saved'), 'success');
      } catch (err) {
        showToast(err.message, 'error');
      }
    });

    document.getElementById('add-service-btn').addEventListener('click', () => {
      const services = syncServicesFromDOM();
      services.push({
        id: 'service_' + (services.length + 1),
        icon: '✨',
        name_fr: 'Nouveau service',
        name_en: 'New service',
        description_fr: '',
        description_en: '',
        base_cents: 15000,
        spread_pct: 12,
        fields: [],
        addons: []
      });
      renderServicesEditor();
    });

    document.getElementById('services-editor').addEventListener('click', (e) => {
      const remSvc = e.target.closest('.remove-service-btn');
      if (remSvc) {
        const services = syncServicesFromDOM();
        services.splice(Number(remSvc.getAttribute('data-sidx')), 1);
        renderServicesEditor();
        return;
      }
      const addAd = e.target.closest('.add-addon-btn');
      if (addAd) {
        const services = syncServicesFromDOM();
        const svc = services[Number(addAd.getAttribute('data-sidx'))];
        if (svc) {
          svc.addons = svc.addons || [];
          svc.addons.push({
            id: 'addon_' + (svc.addons.length + 1),
            label_fr: 'Nouvelle option',
            label_en: 'New add-on',
            price_cents: 3500
          });
          renderServicesEditor();
        }
        return;
      }
      const remAd = e.target.closest('.remove-addon-btn');
      if (remAd) {
        const services = syncServicesFromDOM();
        const svc = services[Number(remAd.getAttribute('data-sidx'))];
        if (svc && Array.isArray(svc.addons)) {
          svc.addons.splice(Number(remAd.getAttribute('data-aidx')), 1);
          renderServicesEditor();
        }
      }
    });

    document.getElementById('save-pricing-btn').addEventListener('click', savePricingStudio);

    document.querySelectorAll('.zone-scope-btn').forEach((btn) => {
      btn.addEventListener('click', async () => {
        if (!state.currentSlug) return;
        const scope = btn.getAttribute('data-scope');
        try {
          const res = await api(`/api/admin/tenants/${encodeURIComponent(state.currentSlug)}/zone-scope`, {
            method: 'POST',
            body: JSON.stringify({ coverage_scope: scope })
          });
          state.tenant = res.tenant;
          renderPricingStudio();
          showToast(t('saved'), 'success');
        } catch (err) {
          showToast(err.message, 'error');
        }
      });
    });

    const ordersRefreshBtn = document.getElementById('orders-refresh-btn');
    if (ordersRefreshBtn) {
      ordersRefreshBtn.addEventListener('click', () => refreshOrders().catch((err) => showToast(err.message, 'error')));
    }

    const adminOrderForm = document.getElementById('admin-new-order-form');
    if (adminOrderForm) {
      adminOrderForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        try {
          const res = await api('/api/admin/orders', {
            method: 'POST',
            body: JSON.stringify({
              business_name: document.getElementById('ao-biz').value.trim(),
              customer_name: document.getElementById('ao-name').value.trim(),
              customer_email: document.getElementById('ao-email').value.trim(),
              industry: document.getElementById('ao-industry').value,
              plan_id: document.getElementById('ao-plan').value,
              billing_postal_code: document.getElementById('ao-postal').value.trim(),
              setup_addon: document.getElementById('ao-setup').checked,
              promo_code: document.getElementById('ao-promo').value.trim(),
              coverage_scope: 'all_quebec',
              lang: state.lang
            })
          });
          adminOrderForm.reset();
          showToast(`${res.order.order_number} · ${t('saved')}`, 'success');
          await bootstrapWorkspace();
        } catch (err) {
          showToast(err.message, 'error');
        }
      });
    }

    const ordersTbody = document.getElementById('orders-tbody');
    if (ordersTbody) {
      ordersTbody.addEventListener('change', async (e) => {
        if (!e.target.classList.contains('order-status-select')) return;
        const orderNum = e.target.getAttribute('data-order');
        const paymentStatus = e.target.value;
        try {
          await api(`/api/admin/orders/${encodeURIComponent(orderNum)}`, {
            method: 'PATCH',
            body: JSON.stringify({ payment_status: paymentStatus })
          });
          showToast(t('saved'), 'success');
          await refreshOrders();
        } catch (err) {
          showToast(err.message, 'error');
        }
      });
    }

    // Follow-ups & Outbox
    document.getElementById('merge-chips').addEventListener('click', (e) => {
      const chip = e.target.closest('.chip');
      if (!chip) return;
      const tag = chip.getAttribute('data-tag');
      const target = state.lastFocusedTemplateInput || document.querySelector('#templates-editor .tpl-body-fr');
      if (!target) return;
      const start = target.selectionStart || target.value.length;
      const end = target.selectionEnd || target.value.length;
      target.value = target.value.slice(0, start) + tag + target.value.slice(end);
      target.focus();
      target.setSelectionRange(start + tag.length, start + tag.length);
    });

    document.getElementById('save-templates-btn').addEventListener('click', async () => {
      const templates = collectTemplatesFromDOM();
      try {
        const res = await api(`/api/admin/tenants/${encodeURIComponent(state.currentSlug)}/followup-templates`, {
          method: 'PUT',
          body: JSON.stringify({ templates })
        });
        state.templates = res.templates || templates;
        showToast(t('saved'), 'success');
      } catch (err) {
        showToast(err.message, 'error');
      }
    });

    async function runFollowups(forceAll) {
      try {
        const res = await api(`/api/admin/tenants/${encodeURIComponent(state.currentSlug)}/followups/run`, {
          method: 'POST',
          body: JSON.stringify({ force_all: forceAll })
        });
        showToast(`Processed: ${res.processed} | Sent: ${res.sent} | Failed: ${res.failed} | Skipped: ${res.skipped}`, 'success');
        await selectTenant(state.currentSlug);
      } catch (err) {
        showToast(err.message, 'error');
      }
    }
    document.getElementById('run-due-btn').addEventListener('click', () => runFollowups(false));
    document.getElementById('run-force-btn').addEventListener('click', () => runFollowups(true));
    document.getElementById('refresh-followups-btn').addEventListener('click', () => selectTenant(state.currentSlug));

    document.getElementById('outbox-tbody').addEventListener('click', (e) => {
      const btn = e.target.closest('.preview-fu-btn');
      if (!btn) return;
      const f = state.followups[Number(btn.getAttribute('data-fu-idx'))];
      if (!f) return;
      document.getElementById('preview-modal-title').textContent = f.subject || `${f.channel.toUpperCase()} Preview`;
      document.getElementById('preview-modal-body').innerHTML = `
        <div style="font-size:0.82rem;color:var(--ink-muted);margin-bottom:12px;">
          <strong>${esc(f.channel)}</strong> → ${esc(f.recipient)} · <span class="badge badge-${esc(f.status)}">${esc(f.status)}</span>
          ${f.error ? `<div class="alert-error" style="margin-top:8px;">${esc(f.error)}</div>` : ''}
        </div>
        <div style="background:var(--surface-subtle);border:1px solid var(--border);border-radius:10px;padding:16px;white-space:pre-wrap;font-size:0.86rem;">${esc(f.body || f.body_text || '')}</div>
      `;
      document.getElementById('preview-modal-overlay').classList.remove('hidden');
    });

    document.getElementById('close-preview-modal-btn').addEventListener('click', () => {
      document.getElementById('preview-modal-overlay').classList.add('hidden');
    });

    document.addEventListener('keydown', (e) => {
      if (e.key !== 'Escape') return;
      ['new-tenant-overlay', 'lead-drawer-overlay', 'preview-modal-overlay'].forEach((id) => {
        const el = document.getElementById(id);
        if (el && !el.classList.contains('hidden')) {
          el.classList.add('hidden');
        }
      });
    });

    document.getElementById('save-integrations-btn').addEventListener('click', async () => {
      if (!state.tenant) return;
      const nextConfig = {
        ...(state.tenant.config || {}),
        notify_email: document.getElementById('int-notify-email').value.trim()
      };
      try {
        const res = await api(`/api/admin/tenants/${encodeURIComponent(state.currentSlug)}`, {
          method: 'PUT',
          body: JSON.stringify({
            webhook_url: document.getElementById('int-webhook-url').value.trim(),
            webhook_secret: document.getElementById('int-webhook-secret').value.trim(),
            config: nextConfig
          })
        });
        state.tenant = res.tenant;
        showToast(t('saved'), 'success');
      } catch (err) {
        showToast(err.message, 'error');
      }
    });

    // Appearance color sync & live preview
    const syncColor = (pickerId, hexId) => {
      const p = document.getElementById(pickerId);
      const h = document.getElementById(hexId);
      p.addEventListener('input', () => {
        h.value = p.value;
        schedulePreview();
      });
      h.addEventListener('input', () => {
        if (/^#[0-9a-f]{6}$/i.test(h.value.trim())) p.value = h.value.trim();
        schedulePreview();
      });
    };
    syncColor('app-primary-color', 'app-primary-hex');
    syncColor('app-accent-color', 'app-accent-hex');

    ['app-initials', 'app-lang', 'app-position', 'app-reveal', 'app-theme', 'app-radius', 'app-rbq', 'app-insured', 'app-hide-branding', 'app-sla-fr', 'app-sla-en', 'app-launcher-fr', 'app-launcher-en', 'app-headline-fr', 'app-headline-en'].forEach((id) => {
      const el = document.getElementById(id);
      if (el) {
        el.addEventListener('input', schedulePreview);
        el.addEventListener('change', schedulePreview);
      }
    });

    function schedulePreview() {
      clearTimeout(state.previewTimer);
      state.previewTimer = setTimeout(mountAppearancePreview, 180);
    }

    document.getElementById('save-appearance-btn').addEventListener('click', async () => {
      if (!state.tenant) return;
      const branding = buildBrandingFromDOM();
      const nextConfig = {
        ...(state.tenant.config || {}),
        branding
      };
      try {
        const res = await api(`/api/admin/tenants/${encodeURIComponent(state.currentSlug)}`, {
          method: 'PUT',
          body: JSON.stringify({
            brand_color: branding.primary_color,
            default_lang: document.getElementById('app-lang').value,
            config: nextConfig
          })
        });
        state.tenant = res.tenant;
        showToast(t('saved'), 'success');
      } catch (err) {
        showToast(err.message, 'error');
      }
    });

    // Install Center copy & QR download
    document.querySelectorAll('.copy-btn').forEach((btn) => {
      btn.addEventListener('click', async () => {
        const pre = document.getElementById(btn.getAttribute('data-copy-target'));
        if (!pre) return;
        try {
          await navigator.clipboard.writeText(pre.textContent);
          showToast(t('copied'), 'success');
        } catch (_e) {
          showToast(pre.textContent, 'success');
        }
      });
    });

    document.getElementById('download-qr-btn').addEventListener('click', () => {
      const svg = document.getElementById('qr-svg-container').innerHTML;
      const blob = new Blob([svg], { type: 'image/svg+xml;charset=utf-8' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `devismtl-qr-${state.currentSlug || 'quote'}.svg`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    });
  }

  document.addEventListener('DOMContentLoaded', () => {
    applyI18n();
    bindEvents();
    checkAuth();
  });
})();
