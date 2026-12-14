// The /download page (mima-social/site#81): starts the .dmg by itself on a Mac
// desktop browser, once, and never anywhere else. Phones and tablets get the
// email-me-the-link form; Windows and Linux get a link to the newsletter.
//
// platform(), plan() and placement() are pure and tested in
// tests/download.test.mjs. The rest wires them to the page.
(function (root) {
  "use strict";

  var FILE = "/download/mima.dmg";       // _redirects sends it to the latest .dmg
  var STARTED = "mima-download-started"; // sessionStorage: a reload must not download again
  var DELAY = 500;                       // ms between the page appearing and the download

  // Which system the visitor is on: "mac", "ios", "android", "windows", "linux"
  // or "other". An iPad that asks for desktop sites calls itself a Macintosh, so
  // a Mac that reports more than one touch point is treated as an iPad. `nav`
  // takes navigator's userAgent and maxTouchPoints, and userAgentData.platform
  // as uaPlatform.
  function platform(nav) {
    var ua = String((nav && nav.userAgent) || "");
    var claimed = String((nav && nav.uaPlatform) || "");
    var touches = Number(nav && nav.maxTouchPoints) || 0;
    if (/iPhone|iPad|iPod/.test(ua)) return "ios";
    if (/Android/.test(ua)) return "android";
    var mac = touches <= 1 ? "mac" : "ios";
    // The browser's own answer, where it gives one (Chromium only).
    if (claimed === "macOS") return mac;
    if (claimed === "Windows") return "windows";
    if (claimed === "Linux") return "linux";
    if (claimed === "iOS") return "ios";
    if (claimed === "Android") return "android";
    if (claimed && claimed !== "Unknown") return "other";
    if (/Windows/.test(ua)) return "windows";
    if (/Macintosh|Mac OS X/.test(ua)) return mac;
    if (/CrOS/.test(ua)) return "other";
    if (/Linux|X11/.test(ua)) return "linux";
    return "other";
  }

  // What the page does about the download:
  //   "unsupported"  not a Mac: never download
  //   "off"          ?nodl=1, for looking at the page without downloading
  //   "already"      this tab started it before (a reload)
  //   "wait"         prerendered or in a background tab: start when it is seen
  //   "start"        start it
  function plan(state) {
    if (!state || state.os !== "mac") return "unsupported";
    if (state.nodl) return "off";
    if (state.started) return "already";
    if (state.prerendering || !state.visible) return "wait";
    return "start";
  }

  // Where the visitor clicked Download, from ?from=<placement> (hero,
  // learn_bar, email, …). Anything that isn't a short plain word is "direct".
  function placement(search) {
    var m = /[?&]from=([^&#]*)/.exec(String(search || ""));
    return m && /^[a-z0-9_-]{1,40}$/.test(m[1]) ? m[1] : "direct";
  }

  // The email-me-the-link form. Two requests, kept apart on purpose:
  //   1. /api/email-download sends the download link. It is never told about
  //      the "send me updates" tick.
  //   2. A ticked address then goes to the same Loops form as the landing
  //      page's signup, so Loops sends a confirmation email (double opt-in)
  //      before anyone joins the list. A stranger's address can't be signed up.
  //      The Updates list must be Public in Loops for the form to accept it.
  var LOOPS_FORM = "https://app.loops.so/api/newsletter-form/cmqbfegi407730j0m5jakbstp";
  var UPDATES_LIST = "cmqydyxrc4l7d0jy7drbq25ig";
  var SOURCE = "Download page at mima.social 2026.q4";

  function emailRequest(email, website) {
    return {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email: email, website: website })
    };
  }
  function updatesRequest(email) {
    return {
      url: LOOPS_FORM,
      options: {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: "email=" + encodeURIComponent(email) +
          "&source=" + encodeURIComponent(SOURCE) +
          "&mailingLists=" + encodeURIComponent(UPDATES_LIST),
        keepalive: true
      }
    };
  }
  // Only with the box ticked, after the download email went, and never for a
  // bot that filled the honeypot (the function pretends those worked).
  function wantsUpdates(state) {
    return !!(state && state.ticked && state.sent && !state.website);
  }

  // Start the file without navigating this tab: it loads in a hidden frame.
  // If the file's host is down or blocked (a company network, say), the frame
  // gets the browser's error page and this page, its steps and its "download
  // Mima again" link all stay. location.assign() used to put that error page in
  // place of the whole tab.
  function startDownload(doc, file) {
    var frame = doc.createElement("iframe");
    frame.setAttribute("aria-hidden", "true");
    frame.tabIndex = -1;
    frame.style.display = "none";
    frame.src = file;
    doc.body.appendChild(frame);
    return frame;
  }

  // What the status chip says for a plan(). The page can't know whether a
  // download in the background worked, so the chip says what the page did,
  // never that the file arrived; "Didn't start? Download Mima again" sits
  // right under it.
  function chipText(next) {
    if (next === "start") return "Your download is starting…";
    if (next === "already") return "Your download was started earlier";
    return "";
  }

  var api = { platform: platform, plan: plan, placement: placement, chipText: chipText, startDownload: startDownload, emailRequest: emailRequest, updatesRequest: updatesRequest, wantsUpdates: wantsUpdates, FILE: FILE };
  if (typeof module === "object" && module.exports) module.exports = api;
  root.MimaDownload = api;
  if (typeof document === "undefined") return;

  // ---- the page ----
  var nav = navigator;
  var os = platform({
    userAgent: nav.userAgent,
    uaPlatform: nav.userAgentData && nav.userAgentData.platform,
    maxTouchPoints: nav.maxTouchPoints
  });
  var from = placement(location.search);
  var nodl = /[?&]nodl=1(&|$)/.test(location.search);
  var remembered = false;
  // This runs in <head>, so the right headline is in place before the page
  // paints: download.css shows the parts for html[data-dl].
  var html = document.documentElement;
  html.setAttribute("data-dl", os === "mac" ? "mac" : (os === "ios" || os === "android") ? "touch" : "other");
  // A phone that followed the emailed link already has the link: no form again.
  if (from === "email") html.setAttribute("data-dl-from", "email");
  // A real phone is not a Mac the page failed to recognise, so it gets no
  // "On a Mac already?" link. An iPad that calls itself a Macintosh keeps it.
  if (/iPhone|iPod|Android/.test(nav.userAgent)) html.setAttribute("data-dl-phone", "");

  function started() {
    try { return sessionStorage.getItem(STARTED) === "1"; } catch (e) { return remembered; }
  }
  function remember() {
    remembered = true;
    try { sessionStorage.setItem(STARTED, "1"); } catch (e) { /* private mode: this page view still remembers */ }
  }
  function track(event, extra) {
    var props = { placement: from, from: from, link_url: new URL(FILE, location.href).href };
    for (var key in extra) props[key] = extra[key];
    try { if (root.MimaTrack) root.MimaTrack.track(event, props); } catch (e) { /* never block the download */ }
  }
  function show(text) {
    var chip = document.getElementById("dl-chip");
    if (!chip) return;
    chip.hidden = false;
    // The text goes in a frame after the chip appears, so screen readers
    // announce it as a change to the live region.
    var say = function () { document.getElementById("dl-chip-text").textContent = text; };
    if (root.requestAnimationFrame) root.requestAnimationFrame(say); else say();
  }
  function decide() {
    return plan({ os: os, nodl: nodl, started: started(), prerendering: !!document.prerendering, visible: document.visibilityState === "visible" });
  }
  function act() {
    var next = decide();
    if (next === "already") { show(chipText(next)); return; }
    if (next === "wait") {
      var again = function () {
        document.removeEventListener("prerenderingchange", again);
        document.removeEventListener("visibilitychange", again);
        act();
      };
      document.addEventListener("prerenderingchange", again);
      document.addEventListener("visibilitychange", again);
      return;
    }
    if (next !== "start") return;
    setTimeout(function () {
      // Things can change in half a second (the tab was hidden, another script
      // run got here first), so ask again before sending 220 MB.
      if (decide() !== "start") { act(); return; }
      remember();
      show(chipText("start"));
      document.title = "Thanks for downloading Mima";
      track("download_started");
      startDownload(document, FILE);
    }, DELAY);
  }

  // The email-me-the-link form, as on the landing page's sheet (#12).
  function emailForm() {
    var form = document.getElementById("dl-form");
    if (!form) return;
    var input = document.getElementById("dl-email");
    var updates = document.getElementById("dl-updates");
    var error = document.getElementById("dl-error");
    var done = document.getElementById("dl-done");
    var submit = form.querySelector("button");
    input.addEventListener("input", function () { error.textContent = ""; input.removeAttribute("aria-invalid"); });
    function fail(msg) {
      error.textContent = msg;
      input.setAttribute("aria-invalid", "true");
      submit.disabled = false;
      submit.removeAttribute("aria-busy");
    }
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var email = input.value.trim();
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { fail("Enter a valid email address."); input.focus(); return; }
      submit.disabled = true;
      submit.setAttribute("aria-busy", "true");
      var website = form.elements.website.value;
      fetch("/api/email-download", emailRequest(email, website))
        .then(function (res) { return res.json().catch(function () { return {}; }).then(function (data) { return { ok: res.ok, data: data, status: res.status }; }); })
        .then(function (r) {
          if (r.ok && r.data.ok) {
            track("download_link_emailed", { os: os });
            if (wantsUpdates({ ticked: updates.checked, sent: true, website: website })) {
              var ask = updatesRequest(email);
              fetch(ask.url, ask.options).catch(function () { /* the download email already went; updates are optional */ });
              document.getElementById("dl-confirm").hidden = false;
            }
            form.hidden = true;
            done.hidden = false;
            done.focus();
          } else {
            fail(r.status === 429 ? "Too many requests. Try again in a minute." : (r.data.error || "Something went wrong. Please try again."));
          }
        })
        .catch(function () { fail("Couldn’t reach the server. Check your connection and try again."); });
    });
  }

  function ready() {
    Array.prototype.forEach.call(document.querySelectorAll("[data-retry]"), function (link) {
      link.addEventListener("click", function (e) {
        track("download_retry_clicked", { os: os });
        // A plain click downloads in the hidden frame too, so a host that is
        // down can't take the page away. Anything else (a new tab, "Download
        // Linked File") is left to the browser.
        if (e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
        e.preventDefault();
        startDownload(document, FILE);
      });
    });
    if (os !== "mac") {
      track("download_page_unsupported", { os: os });
      emailForm();
      return;
    }
    act();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", ready);
  else ready();
})(typeof window !== "undefined" ? window : globalThis);
