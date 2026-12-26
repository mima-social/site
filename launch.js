// The phone download sheet's two requests, kept apart on purpose (#23), as on
// /download:
//   1. /api/email-download sends the download link. It is never told about
//      the "send me updates" tick.
//   2. A ticked address then goes to the same Loops form as the landing
//      page's signup, so Loops sends a confirmation email (double opt-in)
//      before anyone joins the list. A stranger's address can't be signed up.
//      The Updates list must be Public in Loops for the form to accept it.
// tests/launch.test.mjs loads this file without a page, so each part below
// stops when there is no document.
var MimaSheet = (function () {
  "use strict";
  var LOOPS_FORM = "https://app.loops.so/api/newsletter-form/cmqbfegi407730j0m5jakbstp";
  var UPDATES_LIST = "cmqydyxrc4l7d0jy7drbq25ig";
  var SOURCE = "Mobile download sheet at mima.social 2026.q4";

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
  // bot that filled the honeypot.
  function wantsUpdates(state) {
    return !!(state && state.ticked && state.sent && !state.website);
  }
  var api = { emailRequest: emailRequest, updatesRequest: updatesRequest, wantsUpdates: wantsUpdates };
  if (typeof module === "object" && module.exports) module.exports = api;
  return api;
})();

// Which headline words rotate. fits(word) says whether the heading keeps its
// width and lines with that word in it; the list repeats the first word at
// the end for the no-script reading, and that repeat never rotates. After a
// width change the rotation carries on from the word showing, or from the
// start if that word no longer fits.
var MimaSwap = (function () {
  "use strict";
  function fitting(all, fits) {
    return all.filter(function (word, i) {
      if (i > 0 && word === all[0]) return false;
      return fits(word);
    });
  }
  function place(words, showing) {
    return Math.max(0, words.indexOf(showing));
  }
  var api = { fitting: fitting, place: place };
  if (typeof module === "object" && module.exports) module.exports.MimaSwap = api;
  return api;
})();

// Launch page motion: the wordmark draw-on, the rotating headline word and the
// feature showcase. Everything is readable without it.
(function () {
  "use strict";
  if (typeof document === "undefined") return;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var ease = "cubic-bezier(0.45, 0, 0.55, 1)";

  // Draw the M once, then fade in "ima": 500ms in all.
  var m = document.querySelector(".wordmark-m");
  var ima = document.querySelector(".wordmark-ima");
  if (m && ima) {
    if (reduce || !m.animate) {
      m.style.strokeDashoffset = 0;
      ima.style.opacity = 1;
    } else {
      m.animate([{ strokeDashoffset: 1 }, { strokeDashoffset: 0 }], { duration: 350, easing: ease, fill: "forwards" })
        .finished.then(function () {
          ima.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 150, easing: "ease-out", fill: "forwards" });
        });
    }
  }

  // "none of the algorithms. / drama. / ads. …" keeps cycling. The word's box
  // glides to each new width so the rest of the line slides rather than
  // jumps. Only words that fit the heading's width (phones are narrower than
  // the longest one) and keep it on its current lines take part
  // ("missed conversations." usually sits out), and the heading height is
  // locked. Both are worked out again when the window's width changes, so a
  // window narrowed after loading doesn't clip and a widened one gets the
  // long word back. One timer drives the rotation. It holds while the tab is
  // hidden.
  var swap = document.querySelector(".swap");
  if (swap && !reduce) {
    var all = swap.getAttribute("data-words").split("|");
    var h1 = swap.closest("h1");
    var meas = document.createElement("span");
    meas.className = "swap";
    meas.setAttribute("aria-hidden", "true");
    meas.style.cssText = "position:absolute;visibility:hidden;width:auto;left:0;top:0";
    h1.appendChild(meas);
    var widthOf = function (word) {
      meas.textContent = word;
      return meas.getBoundingClientRect().width;
    };
    var words = [];
    var w = 0;
    var showing = all[0];
    var spin = null;
    var next = function () {
      spin = null;
      if (words.length < 2) return;
      if (document.hidden) { spin = setTimeout(next, 1000); return; }
      w = (w + 1) % words.length;
      showing = words[w];
      swap.classList.add("out");
      swap.style.width = widthOf(showing) + "px";
      spin = setTimeout(function () {
        swap.textContent = showing;
        swap.classList.remove("out");
        spin = setTimeout(next, w === 0 ? 2600 : 1600);
      }, 350);
    };
    var fit = function () {
      swap.classList.remove("sizing");
      swap.style.width = "";
      h1.style.minHeight = "";
      swap.textContent = all[0];
      var base = h1.offsetHeight;
      words = MimaSwap.fitting(all, function (word) {
        swap.textContent = word;
        return h1.offsetHeight === base && widthOf(word) <= h1.clientWidth;
      });
      w = MimaSwap.place(words, showing);
      showing = words[w] || all[0];
      swap.textContent = showing;
      h1.style.minHeight = base + "px";
      if (words.length < 2) return;
      swap.style.width = widthOf(showing) + "px";
      void swap.offsetWidth;
      swap.classList.add("sizing");
      if (!spin) spin = setTimeout(next, 1100);
    };
    (document.fonts ? document.fonts.ready : Promise.resolve()).then(function () {
      fit();
      var wide = window.innerWidth;
      var settle = null;
      window.addEventListener("resize", function () {
        if (window.innerWidth === wide) return;
        wide = window.innerWidth;
        clearTimeout(settle);
        settle = setTimeout(fit, 150);
      });
    });
  }

  // Feature tabs drive the app window; they auto-advance until the visitor
  // takes over (hover, focus or a click).
  var tabs = Array.prototype.slice.call(document.querySelectorAll(".feature"));
  var shots = Array.prototype.slice.call(document.querySelectorAll("#shot > [data-shot]"));
  var dots = Array.prototype.slice.call(document.querySelectorAll(".dots span"));
  var panel = document.getElementById("shot");
  if (!tabs.length) return;
  var current = 0;
  var timer = null;
  var paused = false;

  function select(i, focus) {
    current = (i + tabs.length) % tabs.length;
    tabs.forEach(function (t, n) {
      var on = n === current;
      t.setAttribute("aria-selected", on ? "true" : "false");
      t.tabIndex = on ? 0 : -1;
      if (dots[n]) dots[n].classList.toggle("on", on);
    });
    var key = tabs[current].getAttribute("data-shot");
    shots.forEach(function (img) { img.classList.toggle("on", img.getAttribute("data-shot") === key); });
    panel.setAttribute("aria-labelledby", tabs[current].id);
    if (focus) tabs[current].focus();
    composeScene(key === "compose");
  }

  // Compose: the same board, zooming into the composer while the words type
  // in, then back out to the whole board.
  var zoomWrap = document.querySelector("#shot .zoom-wrap");
  var typing = zoomWrap && zoomWrap.querySelector(".typing");
  var typed = typing && typing.querySelector(".typed");
  var phrase = "Big news: our garden map is live!";
  var sceneTimers = [];
  var typeTimer = null;
  function later(fn, ms) { sceneTimers.push(setTimeout(fn, ms)); }
  function composeScene(on) {
    sceneTimers.forEach(clearTimeout);
    sceneTimers = [];
    clearInterval(typeTimer);
    if (!zoomWrap) return;
    zoomWrap.classList.remove("zoom");
    typing.classList.remove("on");
    typed.textContent = "";
    if (!on) return;
    if (reduce) { typed.textContent = phrase; typing.classList.add("on"); return; }
    later(function () { zoomWrap.classList.add("zoom"); }, 400);
    later(function () {
      typing.classList.add("on");
      var i = 0;
      typeTimer = setInterval(function () {
        i += 1;
        typed.textContent = phrase.slice(0, i);
        if (i >= phrase.length) clearInterval(typeTimer);
      }, 45);
    }, 1400);
    later(function () { zoomWrap.classList.remove("zoom"); }, 4300);
  }

  function start() {
    if (reduce || timer) return;
    timer = setInterval(function () { if (!paused && !document.hidden) select(current + 1); }, 6000);
  }
  var pauseBtn = document.querySelector(".pause");
  function stop() {
    clearInterval(timer);
    timer = null;
    if (pauseBtn) { pauseBtn.setAttribute("aria-pressed", "true"); pauseBtn.setAttribute("aria-label", "Play the feature tour"); }
  }
  if (pauseBtn) {
    if (reduce) pauseBtn.hidden = true;
    pauseBtn.addEventListener("click", function () {
      if (timer) { stop(); return; }
      pauseBtn.setAttribute("aria-pressed", "false");
      pauseBtn.setAttribute("aria-label", "Pause the feature tour");
      select(current + 1);
      start();
    });
  }

  tabs.forEach(function (t, n) {
    t.addEventListener("click", function () { stop(); select(n); });
    t.addEventListener("keydown", function (e) {
      var k = e.key;
      if (k === "ArrowDown" || k === "ArrowRight") { e.preventDefault(); stop(); select(current + 1, true); }
      if (k === "ArrowUp" || k === "ArrowLeft") { e.preventDefault(); stop(); select(current - 1, true); }
      if (k === "Home") { e.preventDefault(); stop(); select(0, true); }
      if (k === "End") { e.preventDefault(); stop(); select(tabs.length - 1, true); }
    });
  });
  var showcase = document.querySelector(".showcase");
  showcase.addEventListener("mouseenter", function () { paused = true; });
  showcase.addEventListener("mouseleave", function () { paused = false; });
  showcase.addEventListener("focusin", function () { paused = true; });
  showcase.addEventListener("focusout", function () { paused = false; });
  // #tour-compose / #tour-conversations / #tour-agent open the tour on that tab (for links
  // and previews).
  var hashTab = location.hash.indexOf("#tour-") === 0 ? location.hash.slice(6) : "";
  var hashIndex = tabs.map(function (t) { return t.getAttribute("data-shot"); }).indexOf(hashTab);
  if (hashIndex > 0) { select(hashIndex); stop(); } else start();
})();

// Keep the feed still until the timeline enters the viewport. Visibility
// and the visitor's pause button are independent, so scrolling can't undo a pause.
(function () {
  "use strict";
  if (typeof document === "undefined") return;
  var win = document.querySelector(".scroller-win");
  var btn = win && win.querySelector(".scroll-pause");
  if (!win || !btn) return;
  if (!("IntersectionObserver" in window)) return;
  new IntersectionObserver(function (entries) {
    var visible = entries[entries.length - 1].isIntersecting;
    if (visible) win.classList.add("timeline-ready");
    win.classList.toggle("offscreen", !visible);
  }).observe(win);
  var held = false;
  function apply(paused) { win.classList.toggle("paused", paused); }
  btn.addEventListener("click", function () {
    held = !held;
    btn.setAttribute("aria-pressed", held ? "true" : "false");
    btn.setAttribute("aria-label", held ? "Play the scrolling timeline" : "Pause the scrolling timeline");
    apply(held);
  });
  win.addEventListener("mouseenter", function () { apply(true); });
  win.addEventListener("mouseleave", function () { apply(held); });
})();

// The agent chat plays while it is on screen and stops when it leaves or its
// button is pressed. Phones and reduced motion keep the still (launch.css), so
// the video is never fetched there.
(function () {
  "use strict";
  if (typeof document === "undefined") return;
  var win = document.querySelector(".chat-win");
  var video = win && win.querySelector("video");
  var btn = document.querySelector(".chat-cap .chat-pause");
  if (!video || !btn) return;
  var calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (calm || !("IntersectionObserver" in window)) { win.classList.add("still"); return; }
  var phone = window.matchMedia("(max-width: 600px)");
  var held = false;
  var seen = false;
  function sync() {
    if (seen && !held && !phone.matches) {
      var playing = video.play();
      if (playing && playing.catch) playing.catch(function () {});
    } else video.pause();
  }
  btn.addEventListener("click", function () {
    held = !held;
    btn.setAttribute("aria-pressed", held ? "true" : "false");
    btn.setAttribute("aria-label", held ? "Play the chat animation" : "Pause the chat animation");
    sync();
  });
  new IntersectionObserver(function (entries) {
    seen = entries[entries.length - 1].isIntersecting;
    sync();
  }, { threshold: 0.5 }).observe(win);
})();

// Doodles: every few seconds a brand squiggle draws itself somewhere in the
// hero margins, lingers, then fades. Decorative only; skipped under reduced
// motion and while the tab is hidden.
(function () {
  "use strict";
  if (typeof document === "undefined") return;
  var layer = document.querySelector(".doodles");
  if (!layer || !layer.animate || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  var shapes = { SimpleHoop: [158, 51], MLoop: [94, 128], DoubleLoop: [201, 122], BounceIn: [191, 97], Repeat: [278, 58], Upset: [178, 169] };
  var names = Object.keys(shapes);
  var colours = ["#c6a3e0", "#b188d2", "#ff7ab0", "#dabfeb"];
  var NS = "http://www.w3.org/2000/svg";
  var live = 0;
  // Outer edges of the headline area only (x as a fraction of the width, y in
  // px from the top), clear of the logo, headline, button and showcase.
  var spots = [[0.03, 160], [0.05, 330], [0.86, 60], [0.88, 250], [0.84, 400], [0.72, 6]];
  function draw() {
    if (document.hidden || live >= 2) return;
    var name = names[Math.floor(Math.random() * names.length)];
    var size = shapes[name];
    var spot = spots[Math.floor(Math.random() * spots.length)];
    if (window.innerWidth < 900) return;
    var w = 100 + Math.random() * 50;
    var svg = document.createElementNS(NS, "svg");
    svg.setAttribute("class", "doodle");
    svg.setAttribute("viewBox", "-10 -10 " + (size[0] + 20) + " " + (size[1] + 20));
    svg.style.width = w + "px";
    svg.style.left = (spot[0] * 100) + "%";
    svg.style.top = spot[1] + "px";
    svg.style.stroke = colours[Math.floor(Math.random() * colours.length)];
    svg.style.transform = "rotate(" + Math.round(Math.random() * 50 - 25) + "deg)";
    var use = document.createElementNS(NS, "use");
    use.setAttribute("href", "#sq-" + name);
    svg.appendChild(use);
    layer.appendChild(svg);
    live += 1;
    var drawOn = svg.animate([{ strokeDashoffset: 1 }, { strokeDashoffset: 0 }], { duration: 1400, easing: "cubic-bezier(0.45, 0, 0.55, 1)", fill: "forwards" });
    drawOn.finished.then(function () {
      return svg.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 900, delay: 2600, easing: "ease-in", fill: "forwards" }).finished;
    }).then(function () { svg.remove(); live -= 1; });
  }
  setTimeout(draw, 1800);
  setInterval(draw, 4200);
})();

// Count Download clicks (intent, not completed downloads). The beacon itself is
// in track.js, shared with Learn, Guides and /download, which counts the
// downloads that start (mima-social/site#16, #81).
(function () {
  "use strict";
  if (typeof document === "undefined") return;

  function track(event, link, placement) {
    // Never block the download: without track.js the click still goes through.
    try { if (window.MimaTrack) window.MimaTrack.track(event, { placement: placement, link_url: link.href }); } catch (e) { /* nothing to do */ }
  }

  // Phones and tablets can't run the Mac app, so Download opens a sheet that
  // emails them the link instead (#12).
  var sheet = document.getElementById("desktop-sheet");
  var touch = window.matchMedia && matchMedia("(hover: none) and (pointer: coarse)");
  var useSheet = !!(sheet && typeof sheet.showModal === "function" && touch);
  var sheetLink = null;
  var sheetPlacement = "hero";

  Array.prototype.forEach.call(document.querySelectorAll("[data-download]"), function (link) {
    link.addEventListener("click", function (e) {
      var placement = link.closest(".band") ? "closing_band" : "hero";
      if (useSheet && touch.matches) {
        e.preventDefault();
        sheetLink = link;
        sheetPlacement = placement;
        sheet.showModal();
        return;
      }
      track("download_clicked", link, placement);
    });
  });

  if (!useSheet) return;
  // Learn pages send phones here with #get-mima, so the sheet opens straight away.
  if (location.hash === "#get-mima" && touch.matches) {
    sheetPlacement = "learn";
    sheetLink = document.querySelector("[data-download]");
    history.replaceState(null, "", location.pathname + location.search);
    sheet.showModal();
  }
  var form = document.getElementById("sheet-form");
  var input = document.getElementById("sheet-email");
  var updates = document.getElementById("sheet-updates");
  var error = document.getElementById("sheet-error");
  var done = document.getElementById("sheet-done");
  var submit = form.querySelector("button.join");

  sheet.querySelector("[data-close]").addEventListener("click", function () { sheet.close(); });
  // Tapping the dimmed backdrop closes the sheet too.
  sheet.addEventListener("click", function (e) { if (e.target === sheet) sheet.close(); });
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
    fetch("/api/email-download", MimaSheet.emailRequest(email, website))
      .then(function (res) { return res.json().catch(function () { return {}; }).then(function (data) { return { ok: res.ok, data: data, status: res.status }; }); })
      .then(function (r) {
        if (r.ok && r.data.ok) {
          track("download_link_emailed", sheetLink, sheetPlacement);
          if (MimaSheet.wantsUpdates({ ticked: updates.checked, sent: true, website: website })) {
            var ask = MimaSheet.updatesRequest(email);
            fetch(ask.url, ask.options).catch(function () { /* the download email already went; updates are optional */ });
            done.querySelector(".sent-confirm").hidden = false;
          }
          sheet.classList.add("is-done");
          done.focus();
        } else {
          fail(r.status === 429 ? "Too many requests. Try again in a minute." : (r.data.error || "Something went wrong. Please try again."));
        }
      })
      .catch(function () { fail("Couldn’t reach the server. Check your connection and try again."); });
  });
})();
