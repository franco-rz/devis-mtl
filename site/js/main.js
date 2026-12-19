/* Language toggle (French first, Bill 96) and the optional live-demo button. */
(function () {
  "use strict";

  var STORAGE_KEY = "devismtl-lang";
  var root = document.documentElement;

  function readStoredLang() {
    try {
      return window.localStorage.getItem(STORAGE_KEY);
    } catch (e) {
      return null;
    }
  }

  function setLang(lang, persist) {
    lang = lang === "en" ? "en" : "fr";
    root.setAttribute("data-lang", lang);
    root.setAttribute("lang", lang === "en" ? "en-CA" : "fr-CA");
    document.querySelectorAll("[data-set-lang]").forEach(function (btn) {
      btn.setAttribute("aria-pressed", String(btn.getAttribute("data-set-lang") === lang));
    });
    document.querySelectorAll("[data-alt-fr]").forEach(function (img) {
      img.setAttribute("alt", img.getAttribute(lang === "en" ? "data-alt-en" : "data-alt-fr"));
    });
    document.title = lang === "en"
      ? "DevisMTL · Instant quotes for Quebec contractors"
      : "DevisMTL · Devis instantanés pour les entrepreneurs du Québec";
    if (persist) {
      try {
        window.localStorage.setItem(STORAGE_KEY, lang);
      } catch (e) {
        /* private mode: the choice just isn't remembered */
      }
    }
    document.dispatchEvent(new CustomEvent("devismtl:lang", { detail: { lang: lang } }));
  }

  function initLiveDemo() {
    var cfg = window.DEVISMTL_SITE_CONFIG || {};
    var url = typeof cfg.LIVE_DEMO_URL === "string" ? cfg.LIVE_DEMO_URL.trim() : "";
    var btn = document.getElementById("live-demo-btn");
    var soon = document.getElementById("live-demo-soon");
    if (!btn || !soon) return;
    var ok = false;
    try {
      ok = url !== "" && new URL(url).protocol === "https:";
    } catch (e) {
      ok = false;
    }
    if (ok) {
      btn.href = url;
      btn.hidden = false;
      soon.hidden = true;
    }
  }

  var params = new URLSearchParams(window.location.search);
  var initial = params.get("lang") || readStoredLang() || "fr";
  window.DevisMTLLang = function () {
    return root.getAttribute("data-lang") === "en" ? "en" : "fr";
  };

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll("[data-set-lang]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        setLang(btn.getAttribute("data-set-lang"), true);
      });
    });
    initLiveDemo();
    setLang(initial, false);
  });
})();
