// track.js (#81): the cookie-less PostHog beacon and the Google Analytics call,
// shared by the landing page, Learn, Guides and /download. The first test pins
// what launch.js sent for download_clicked before the code moved here, so the
// #16 funnel keeps counting the same thing.
import test from "node:test";
import assert from "node:assert/strict";

import t from "../track.js";

const ctx = {
  href: "https://www.mima.social/?utm_source=bsky&utm_campaign=launch&x=1",
  search: "?utm_source=bsky&utm_campaign=launch&x=1",
  referrer: "https://bsky.app/",
  id: "anon-1",
  now: "2026-12-11T12:00:00.000Z"
};
const click = { placement: "hero", link_url: "https://www.mima.social/download" };

test("download_clicked is the beacon launch.js used to send", () => {
  assert.deepEqual(t.payload("download_clicked", click, ctx), {
    api_key: "phc_ArqsTR3VWXKrFuV3Pv3uV69QuvHAS2xwWjFqDYyVEdE9",
    event: "download_clicked",
    distinct_id: "anon-1",
    timestamp: "2026-12-11T12:00:00.000Z",
    properties: {
      $process_person_profile: false,
      $current_url: "https://www.mima.social/?utm_source=bsky&utm_campaign=launch&x=1",
      $referrer: "https://bsky.app/",
      platform: "mac",
      arch: "arm64",
      channel: "beta",
      release: "latest",
      placement: "hero",
      link_url: "https://www.mima.social/download",
      utm_source: "bsky",
      utm_campaign: "launch"
    }
  });
});

test("it goes to the EU project, with no person profile and no referrer made up", () => {
  assert.equal(t.POSTHOG_URL, "https://eu.i.posthog.com/i/v0/e/");
  const p = t.payload("download_started", { from: "email" }, { ...ctx, referrer: "", search: "", href: "https://www.mima.social/download/?from=email" });
  assert.equal(p.properties.$process_person_profile, false);
  assert.equal(p.properties.$referrer, "$direct");
  assert.equal(p.properties.from, "email");
  assert.equal("utm_source" in p.properties, false);
});

test("an event's own properties never replace the fixed ones", () => {
  const p = t.payload("download_started", { $process_person_profile: true, platform: "windows", os: "windows" }, ctx);
  assert.equal(p.properties.$process_person_profile, false);
  assert.equal(p.properties.platform, "mac");
  assert.equal(p.properties.os, "windows");
});

test("Google Analytics keeps download_click and takes the new events by their own names", () => {
  assert.deepEqual(t.gaEvent("download_clicked", click), ["download_click", {
    link_url: "https://www.mima.social/download", placement: "hero", transport_type: "beacon"
  }]);
  assert.deepEqual(t.gaEvent("download_started", { from: "hero", placement: "hero", link_url: "u" }), ["download_started", {
    from: "hero", placement: "hero", link_url: "u", transport_type: "beacon"
  }]);
  assert.equal(t.gaEvent("download_link_emailed", click)[0], "download_link_emailed");
});
