/*
 * "Essayez-le / Try it" playground.
 *
 * This file does NOT calculate prices. Every number shown comes from
 * data/quotes/*.json, which scripts/build_site_data.py generates by running the
 * real DevisMTL engine (app.pricing.calculate_quote). If a combination was not
 * pre-computed, the page says so instead of guessing.
 */
(function () {
  "use strict";

  var T = {
    fr: {
      notServed: "Selon le vrai moteur, ce code postal est hors de la zone desservie par cet entrepreneur de démonstration : aucun prix n'est offert.",
      notComputed: "Cette combinaison n'a pas été pré-calculée pour le site. Lancez DevisMTL vous-même (python3 run.py) pour obtenir ce prix.",
      tooManyAddons: function (n) { return "Le site a pré-calculé les devis avec au plus " + n + " extra à la fois. Lancez DevisMTL vous-même pour en combiner davantage."; },
      loadError: "Impossible de charger les prix. Rechargez la page.",
      quoteTitle: "Votre devis",
      item: "Détail",
      amount: "Montant",
      subtotal: "Sous-total (avant taxes)",
      travel: "Déplacement",
      travelNone: "Aucun frais de déplacement pour ce secteur",
      tps: "TPS (5 %)",
      tvq: "TVQ (9,975 %)",
      total: "Total estimé (taxes incluses)",
      rangeNote: "Le devis est une fourchette : l'entrepreneur confirme le prix final.",
      tiersTitle: "Bon / Mieux / Meilleur",
      tier: "Forfait",
      tierSub: "Avant taxes",
      tierTotal: "Taxes incluses",
      shown: "(affiché ci-dessus)",
      none: "Aucun",
      noAddons: "Aucun extra pour ce service."
    },
    en: {
      notServed: "According to the real engine, this postal code is outside the area this demo contractor serves, so no price is offered.",
      notComputed: "This combination wasn't pre-computed for the website. Run DevisMTL yourself (python3 run.py) to get this price.",
      tooManyAddons: function (n) { return "The website pre-computed quotes with at most " + n + " extra at a time. Run DevisMTL yourself to combine more."; },
      loadError: "Couldn't load the prices. Please reload the page.",
      quoteTitle: "Your quote",
      item: "Item",
      amount: "Amount",
      subtotal: "Subtotal (before tax)",
      travel: "Travel",
      travelNone: "No travel fee for this area",
      tps: "GST (5%)",
      tvq: "QST (9.975%)",
      total: "Estimated total (taxes included)",
      rangeNote: "The quote is a range: the contractor confirms the final price.",
      tiersTitle: "Good / Better / Best",
      tier: "Package",
      tierSub: "Before tax",
      tierTotal: "Taxes included",
      shown: "(shown above)",
      none: "None",
      noAddons: "No extras for this service."
    }
  };

  // Positions in a packed quote (see QUOTE_LAYOUT in scripts/build_site_data.py).
  var Q = { LINES: 0, SUB_MIN: 1, SUB_MAX: 2, TPS_MIN: 3, TPS_MAX: 4, TVQ_MIN: 5, TVQ_MAX: 6, TOT_MIN: 7, TOT_MAX: 8, ZONE: 9, TIERS: 10 };

  var index = null;
  var quoteFiles = {};
  var state = { trade: null, service: null, answers: {}, addons: [], postal: null };

  function lang() { return window.DevisMTLLang ? window.DevisMTLLang() : "fr"; }
  function t(key) { return T[lang()][key]; }
  function pick(obj, base) { return obj[base + "_" + lang()] || obj[base + "_fr"] || ""; }

  // Display formatting only (mirrors app.montreal.format_cad); no arithmetic on prices.
  function money(cents) {
    var neg = cents < 0;
    var abs = Math.abs(cents);
    var dollars = Math.floor(abs / 100);
    var rem = String(abs % 100).padStart(2, "0");
    var sign = neg ? "-" : "";
    if (lang() === "en") {
      return sign + "$" + dollars.toLocaleString("en-CA") + "." + rem + " CAD";
    }
    return sign + String(dollars).replace(/\B(?=(\d{3})+(?!\d))/g, "\u00a0") + "," + rem + "\u00a0$";
  }
  function range(min, max) { return min === max ? money(min) : money(min) + " – " + money(max); }

  function el(tag, attrs, text) {
    var node = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (k) { node.setAttribute(k, attrs[k]); });
    if (text !== undefined && text !== null) node.textContent = text;
    return node;
  }

  function currentPreset() {
    return index.presets.find(function (p) { return p.id === state.trade; });
  }
  function currentService() {
    return currentPreset().services.find(function (s) { return s.id === state.service; });
  }

  function fillSelect(select, items, selected) {
    select.textContent = "";
    items.forEach(function (it) {
      var opt = el("option", { value: it.value }, it.label);
      if (it.value === selected) opt.selected = true;
      select.appendChild(opt);
    });
  }

  function resetServiceState(service) {
    state.answers = {};
    service.fields.forEach(function (f) {
      var choices = f.type === "select" ? f.options.map(function (o) { return o.value; }) : f.values;
      state.answers[f.id] = choices.indexOf(f.default) >= 0 ? f.default : choices[0];
    });
    state.addons = [];
  }

  function renderForm() {
    var trade = document.getElementById("pg-trade");
    fillSelect(trade, index.presets.map(function (p) {
      return { value: p.id, label: (p.icon ? p.icon + " " : "") + pick(p, "name") };
    }), state.trade);

    var preset = currentPreset();
    fillSelect(document.getElementById("pg-service"), preset.services.map(function (s) {
      return { value: s.id, label: pick(s, "name") };
    }), state.service);

    var service = currentService();
    var box = document.getElementById("pg-fields");
    box.textContent = "";
    service.fields.forEach(function (f) {
      var group = el("div", { class: "pg-group" });
      var id = "pg-f-" + f.id;
      group.appendChild(el("label", { for: id }, pick(f, "label")));
      var sel = el("select", { id: id, "data-field": f.id });
      var items = f.type === "select"
        ? f.options.map(function (o) { return { value: o.value, label: pick(o, "label") }; })
        : f.values.map(function (v) { return { value: v, label: v }; });
      fillSelect(sel, items, state.answers[f.id]);
      group.appendChild(sel);
      box.appendChild(group);
    });

    var addons = document.getElementById("pg-addons");
    addons.textContent = "";
    if (!service.addons.length) {
      addons.appendChild(el("p", { class: "muted" }, t("noAddons")));
    }
    service.addons.forEach(function (a) {
      var id = "pg-a-" + a.id;
      var row = el("div", { class: "pg-check" });
      var input = el("input", { type: "checkbox", id: id, "data-addon": a.id });
      input.checked = state.addons.indexOf(a.id) >= 0;
      row.appendChild(input);
      row.appendChild(el("label", { for: id }, pick(a, "label")));
      addons.appendChild(row);
    });

    fillSelect(document.getElementById("pg-postal"), index.postal_codes.map(function (p) {
      return { value: p.code, label: p.code + " · " + pick(p, "place") };
    }), state.postal);
  }

  function message(text, cls) {
    var box = document.getElementById("pg-result");
    box.textContent = "";
    box.appendChild(el("p", { class: "notice " + (cls || "") }, text));
  }

  function lookup() {
    var service = currentService();
    var key = [
      service.fields.map(function (f) { return state.answers[f.id]; }).join(","),
      state.addons.slice().sort().join("+"),
      state.postal
    ].join("|");
    var file = quoteFiles[state.trade];
    var byService = file && file[service.id];
    return byService && Object.prototype.hasOwnProperty.call(byService, key) ? byService[key] : null;
  }

  function row(tbody, label, value, cls) {
    var tr = el("tr", cls ? { class: cls } : null);
    tr.appendChild(el("th", { scope: "row" }, label));
    tr.appendChild(el("td", null, value));
    tbody.appendChild(tr);
  }

  function renderResult() {
    var postal = index.postal_codes.find(function (p) { return p.code === state.postal; });
    if (!postal.serviced) return message(t("notServed"), "notice-warn");
    if (state.addons.length > index.max_addons) return message(t("tooManyAddons")(index.max_addons), "notice-warn");
    if (!quoteFiles[state.trade]) return;
    var q = lookup();
    if (!q) return message(t("notComputed"), "notice-warn");

    var service = currentService();
    var box = document.getElementById("pg-result");
    box.textContent = "";
    box.appendChild(el("h3", null, t("quoteTitle") + " · " + pick(service, "name")));
    box.appendChild(el("p", { class: "muted" }, postal.code + " · " + pick(postal, "place") + " · " + pick(postal, "zone")));

    var table = el("table", { class: "quote-table" });
    var thead = el("thead");
    var hr = el("tr");
    hr.appendChild(el("th", { scope: "col" }, t("item")));
    hr.appendChild(el("th", { scope: "col" }, t("amount")));
    thead.appendChild(hr);
    table.appendChild(thead);
    var body = el("tbody");
    var li = lang() === "en" ? 1 : 0;
    q[Q.LINES].forEach(function (line) {
      row(body, service.labels[line[0]][li], money(line[1]));
    });
    if (!q[Q.ZONE]) row(body, t("travel"), t("travelNone"), "row-soft");
    table.appendChild(body);
    var foot = el("tfoot");
    row(foot, t("subtotal"), range(q[Q.SUB_MIN], q[Q.SUB_MAX]), "row-sub");
    row(foot, t("tps"), range(q[Q.TPS_MIN], q[Q.TPS_MAX]));
    row(foot, t("tvq"), range(q[Q.TVQ_MIN], q[Q.TVQ_MAX]));
    row(foot, t("total"), range(q[Q.TOT_MIN], q[Q.TOT_MAX]), "row-total");
    table.appendChild(foot);
    box.appendChild(table);
    box.appendChild(el("p", { class: "muted small" }, t("rangeNote")));

    if (index.tiers.length && q.length > Q.TIERS) {
      box.appendChild(el("h4", null, t("tiersTitle")));
      var tt = el("table", { class: "tier-table" });
      var th = el("thead");
      var thr = el("tr");
      [t("tier"), t("tierSub"), t("tierTotal")].forEach(function (h) { thr.appendChild(el("th", { scope: "col" }, h)); });
      th.appendChild(thr);
      tt.appendChild(th);
      var tb = el("tbody");
      index.tiers.forEach(function (tier, i) {
        var v = q[Q.TIERS + i];
        var tr = el("tr", i === 0 ? { class: "tier-active" } : null);
        var name = pick(tier, "name") + (pick(tier, "badge") ? " · " + pick(tier, "badge") : "") + (i === 0 ? " " + t("shown") : "");
        tr.appendChild(el("th", { scope: "row" }, name));
        tr.appendChild(el("td", null, range(v[0], v[1])));
        tr.appendChild(el("td", null, range(v[2], v[3])));
        tb.appendChild(tr);
      });
      tt.appendChild(tb);
      box.appendChild(tt);
    }
  }

  function loadTrade(tradeId) {
    if (quoteFiles[tradeId]) return Promise.resolve();
    var preset = index.presets.find(function (p) { return p.id === tradeId; });
    return fetch(preset.quotes_file).then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    }).then(function (data) { quoteFiles[tradeId] = data; });
  }

  function update() {
    renderForm();
    loadTrade(state.trade).then(renderResult).catch(function () { message(t("loadError"), "notice-error"); });
  }

  function onChange(evt) {
    var target = evt.target;
    if (target.id === "pg-trade") {
      state.trade = target.value;
      var preset = currentPreset();
      state.service = preset.services[0].id;
      resetServiceState(preset.services[0]);
    } else if (target.id === "pg-service") {
      state.service = target.value;
      resetServiceState(currentService());
    } else if (target.id === "pg-postal") {
      state.postal = target.value;
    } else if (target.hasAttribute("data-field")) {
      state.answers[target.getAttribute("data-field")] = target.value;
    } else if (target.hasAttribute("data-addon")) {
      var id = target.getAttribute("data-addon");
      state.addons = state.addons.filter(function (a) { return a !== id; });
      if (target.checked) state.addons.push(id);
    }
    var focusId = target.id;
    update();
    var again = document.getElementById(focusId);
    if (again) again.focus();
  }

  document.addEventListener("DOMContentLoaded", function () {
    var form = document.getElementById("pg-form");
    if (!form) return;
    form.addEventListener("change", onChange);
    form.addEventListener("submit", function (e) { e.preventDefault(); });
    fetch("data/quotes.json").then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    }).then(function (data) {
      index = data;
      state.trade = index.presets[0].id;
      state.service = index.presets[0].services[0].id;
      resetServiceState(index.presets[0].services[0]);
      state.postal = index.postal_codes[0].code;
      update();
      document.addEventListener("devismtl:lang", function () { if (index) update(); });
    }).catch(function () { message(t("loadError"), "notice-error"); });
  });
})();
