/* Theme toggle and section tabs for the briefs hub.
   Works from file:// and http(s). Remembers light/dark in localStorage.
   If nothing is saved, the page follows prefers-color-scheme.
*/
(function () {
  var STORAGE_KEY = "briefs-hub-theme";
  var root = document.documentElement;

  function systemTheme() {
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches
      ? "dark"
      : "light";
  }

  function savedTheme() {
    try {
      var t = localStorage.getItem(STORAGE_KEY);
      if (t === "light" || t === "dark") return t;
    } catch (e) {}
    return null;
  }

  function currentTheme() {
    var attr = root.getAttribute("data-theme");
    if (attr === "light" || attr === "dark") return attr;
    return systemTheme();
  }

  function syncToggle(theme) {
    var btn = document.getElementById("theme-toggle");
    if (!btn) return;
    var next = theme === "dark" ? "light" : "dark";
    var label = "Switch to " + next + " mode";
    btn.setAttribute("aria-label", label);
    btn.setAttribute("title", label);
    btn.setAttribute("aria-pressed", theme === "dark" ? "true" : "false");
  }

  function applyTheme(theme) {
    root.setAttribute("data-theme", theme);
    try {
      localStorage.setItem(STORAGE_KEY, theme);
    } catch (e) {}
    syncToggle(theme);
  }

  function panelIdFromHash() {
    var raw = (location.hash || "").replace(/^#/, "");
    if (raw === "tech" || raw === "car" || raw === "steam" || raw === "spies" || raw === "adam" || raw === "latest") return raw;
    return "latest";
  }

  function activateTab(id, pushHash) {
    var tabs = document.querySelectorAll('[role="tab"][data-tab]');
    var panels = document.querySelectorAll('[role="tabpanel"][data-tab-panel]');
    var found = false;
    tabs.forEach(function (tab) {
      var on = tab.getAttribute("data-tab") === id;
      tab.setAttribute("aria-selected", on ? "true" : "false");
      tab.setAttribute("tabindex", on ? "0" : "-1");
      if (on) found = true;
    });
    if (!found) return activateTab("latest", pushHash);
    panels.forEach(function (panel) {
      var on = panel.getAttribute("data-tab-panel") === id;
      if (on) {
        panel.removeAttribute("hidden");
      } else {
        panel.setAttribute("hidden", "");
      }
    });
    if (pushHash) {
      var next = "#" + id;
      if (location.hash !== next) {
        if (history.replaceState) history.replaceState(null, "", next);
        else location.hash = id;
      }
    }
  }

  function initTabs() {
    var tablist = document.querySelector('[role="tablist"]');
    if (!tablist) return;
    var tabs = Array.prototype.slice.call(tablist.querySelectorAll('[role="tab"][data-tab]'));
    tablist.addEventListener("click", function (event) {
      var tab = event.target.closest('[role="tab"][data-tab]');
      if (!tab || !tablist.contains(tab)) return;
      event.preventDefault();
      activateTab(tab.getAttribute("data-tab"), true);
    });
    tablist.addEventListener("keydown", function (event) {
      var keys = { ArrowLeft: -1, ArrowRight: 1, Home: "home", End: "end" };
      if (!(event.key in keys)) return;
      event.preventDefault();
      var current = tabs.indexOf(document.activeElement);
      if (current < 0) current = tabs.findIndex(function (t) { return t.getAttribute("aria-selected") === "true"; });
      var next;
      if (keys[event.key] === "home") next = 0;
      else if (keys[event.key] === "end") next = tabs.length - 1;
      else next = (current + keys[event.key] + tabs.length) % tabs.length;
      tabs[next].focus();
      activateTab(tabs[next].getAttribute("data-tab"), true);
    });
    window.addEventListener("hashchange", function () {
      activateTab(panelIdFromHash(), false);
    });
    activateTab(panelIdFromHash(), false);
  }

  function init() {
    syncToggle(currentTheme());
    var btn = document.getElementById("theme-toggle");
    if (btn) {
      btn.addEventListener("click", function () {
        applyTheme(currentTheme() === "dark" ? "light" : "dark");
      });
    }
    initTabs();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }

  if (window.matchMedia) {
    var mq = window.matchMedia("(prefers-color-scheme: dark)");
    var onChange = function () {
      if (savedTheme()) return;
      root.removeAttribute("data-theme");
      syncToggle(currentTheme());
    };
    if (mq.addEventListener) mq.addEventListener("change", onChange);
    else if (mq.addListener) mq.addListener(onChange);
  }
})();
