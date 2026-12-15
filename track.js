// Download events, shared by the landing page, Learn, Guides and /download
// (mima-social/site#81; moved here from launch.js). Each event goes to Google
// Analytics and to the desktop app's PostHog project, where downloads are
// compared with first app launches as a cohort funnel (mima-social/site#16).
// PostHog gets a bare beacon, no library: an anonymous one-off id, no cookies,
// no person profile.
//
//   download_clicked           a Download button on the landing page (intent)
//   download_started           /download started the .dmg on a Mac
//   download_retry_clicked     the manual link on /download
//   download_page_unsupported  /download seen on something that isn't a Mac
//   download_link_emailed      the email-me-the-link form was sent
//
// Every Download button links to /download?from=<placement>. On load this
// also copies the page's campaign tags (utm_*) onto those links, so the
// download page can report them.
//
// payload(), gaEvent() and forward() are pure and tested in tests/track.test.mjs.
(function (root) {
  "use strict";
  var POSTHOG_KEY = "phc_ArqsTR3VWXKrFuV3Pv3uV69QuvHAS2xwWjFqDYyVEdE9";
  var POSTHOG_URL = "https://eu.i.posthog.com/i/v0/e/";
  var UTM = ["utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"];

  function anonId() {
    if (root.crypto && root.crypto.randomUUID) return root.crypto.randomUUID();
    return Date.now().toString(36) + Math.random().toString(36).slice(2);
  }

  // The PostHog body for `event`. `props` are the event's own properties
  // (placement, link_url, from, os); the fixed ones always win. `page` is
  // { href, search, referrer, id, now } of the page sending it.
  function payload(event, props, page) {
    var all = {};
    var key;
    for (key in props) if (Object.prototype.hasOwnProperty.call(props, key)) all[key] = props[key];
    all.$process_person_profile = false;
    all.$current_url = page.href;
    all.$referrer = page.referrer || "$direct";
    all.platform = "mac";
    all.arch = "arm64";
    all.channel = "beta";
    all.release = "latest";
    var params = new URLSearchParams(page.search || "");
    UTM.forEach(function (name) { if (params.get(name)) all[name] = params.get(name); });
    return { api_key: POSTHOG_KEY, event: event, distinct_id: page.id, timestamp: page.now, properties: all };
  }

  // The same event for gtag(): [name, parameters]. download_clicked keeps the
  // name it has always had in Google Analytics.
  function gaEvent(event, props) {
    var params = {};
    for (var key in props) if (Object.prototype.hasOwnProperty.call(props, key) && key.charAt(0) !== "$") params[key] = props[key];
    params.transport_type = "beacon";
    return [event === "download_clicked" ? "download_click" : event, params];
  }

  function track(event, props) {
    props = props || {};
    try {
      if (root.navigator && root.navigator.sendBeacon) {
        // A text/plain body keeps this a simple request (no CORS preflight); PostHog parses it as JSON.
        root.navigator.sendBeacon(POSTHOG_URL, JSON.stringify(payload(event, props, {
          href: root.location.href,
          search: root.location.search,
          referrer: root.document.referrer,
          id: anonId(),
          now: new Date().toISOString()
        })));
      }
    } catch (e) { /* never block the download */ }
    if (typeof root.gtag === "function") {
      var ga = gaEvent(event, props);
      root.gtag("event", ga[0], ga[1]);
    }
  }

  // `href` with the utm_* tags from `search` (the page's own query) added, if
  // it is a link to the download page. Anything else comes back untouched.
  function forward(href, search) {
    var page = new URLSearchParams(search || "");
    var url;
    try { url = new URL(href, "https://www.mima.social"); } catch (e) { return href; }
    if (!/(^|\.)mima\.social$/.test(url.hostname) || url.pathname.replace(/\/$/, "") !== "/download") return href;
    var changed = false;
    UTM.forEach(function (name) {
      if (page.get(name) && !url.searchParams.has(name)) { url.searchParams.set(name, page.get(name)); changed = true; }
    });
    return changed ? url.href : href;
  }

  var api = { track: track, payload: payload, gaEvent: gaEvent, forward: forward, POSTHOG_URL: POSTHOG_URL };
  if (typeof module === "object" && module.exports) module.exports = api;
  root.MimaTrack = api;
  if (!root.document) return;

  function decorate() {
    Array.prototype.forEach.call(root.document.querySelectorAll("a[data-download]"), function (link) {
      var href = link.getAttribute("href");
      var next = forward(href, root.location.search);
      if (next !== href) link.setAttribute("href", next);
    });
  }
  if (root.document.readyState === "loading") root.document.addEventListener("DOMContentLoaded", decorate);
  else decorate();
})(typeof window !== "undefined" ? window : globalThis);
