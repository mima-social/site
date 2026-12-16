# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Primary: people overwhelmed by keeping up across several social networks. Their friends, news and conversations are scattered across Bluesky, X, LinkedIn and Mastodon, each app competing for their attention with its own algorithmic feed. They want to keep up with their people without the noise, and without opening a dozen apps.

The landing page's job (tracking issue mima-social/desktop#1348): answer "what does Mima do, and why should I download it?", get them to download, and keep the rest in touch via newsletter and Discord.

## Product Purpose

Mima is a free desktop app (macOS, Apple Silicon) that brings a person's social networks into one calm place: one feed of the people they follow, one composer to post to several networks, and one place for their conversations. Success: a visitor understands that in seconds, downloads it, and connects their accounts.

## Positioning

Lead with (user-confirmed):

- **Calm, no algorithm.** Your feed is your people; Mima does not rank for engagement or show ads.
- **Everything in one place.** Reading, posting and conversations across networks in one app, not just scheduling posts.

Privacy and local-first architecture are true and supporting, explained earnestly for those who care, not the headline.

## Operating Context

- Desktop app, installed from a .dmg (signed and notarized, auto-updating). One account per network at launch.
- Connecting: Bluesky and Mastodon sign in through the browser (OAuth; Mima never sees the password). X and LinkedIn (Beta) sign in inside a Mima window; the user is warned this is experimental and may violate those platforms' terms.
- In-app copy and onboarding are the canonical value proposition; the site must stay in sync with the onboarding welcome.

## Capabilities and Constraints

Shipped (latest release v0.8.1, 2026-12-15; only the entries marked 0.7.0, 0.8.0 or 0.8.1 were checked at those tags):

- **Networks:** Bluesky, Mastodon (full read, post, reply, like, repost, DMs); X and LinkedIn (Beta: read timeline, mentions and DMs; posting and replying are *assisted*: Mima opens the platform's composer pre-filled and the user clicks Post there; assisted posts carry text, links and media: up to 4 images and videos on X, up to 20 images or 1 MP4 video on LinkedIn). Networks appear in alphabetical order in the app (0.8.0): Bluesky, LinkedIn, Mastodon, Substack, X.
- **Substack (0.8.0):** a Beta web connector, connected in Settings > Accounts after an "Experimental Feature - Use with Caution" warning (may violate Substack's terms; the account could be suspended). Reads Notes and article cards from subscriptions into the News Wall, and replies, mentions and one-to-one DMs into Conversations. Posts Notes directly (up to 4 images, or 1 MP4/WebM video up to 15 minutes), replies, likes, restacks (Mima's button says "Repost"), deletes own Notes, answers existing DMs (images only). Do not claim: starting a new DM, message requests, group chats, restack with a note, media in article comment threads, publishing articles, reading full articles in Mima, Substack lists.
- **Video (0.8.0):** one video per post on Bluesky (100 MB, 3 minutes), Mastodon (99 MB), Substack and LinkedIn (MP4); X takes up to 4 images and videos (2 minutes 20 seconds). Direct on Bluesky, Mastodon and Substack; assisted on X and LinkedIn. Mima does not trim, compress or convert. Upload progress shows on the pending post in the News Wall; do not claim a progress line inside Conversations.
- **Notifications (0.8.0):** a Dock badge with the unread conversation count (on by default; "Show unread conversations count"), and optional Mac alerts for new DMs, mentions and replies ("Alert me about new activity", off by default, per network). Only while Mima is running. No quiet-hours setting. Do not promise instant alerts: new X DMs show up sooner since 0.8.1 (some used to take several minutes), but the tag gives no figure; say "not instant", never a number.
- **News Wall:** unified Timeline and Board views; duplicate cross-posts collapse into one card.
- **Staying signed in (0.8.1):** a dropped internet connection no longer makes Mima ask to sign in again to X, LinkedIn or Substack, and starting offline no longer does for Bluesky.
- **Deleting (0.8.1):** **Delete** on your own post's card deletes every copy of the send at once, including copies with different text on other cards, only when every posted copy, and every copy still sending, can be deleted: Bluesky, Mastodon and Substack Notes. For example, X and LinkedIn can't delete (web connectors), and neither can Substack articles or DMs, so a post with any such copy has no Delete; nor does one while Mima can't yet confirm every copy's account can delete. A "Probably posted" copy is never deleted by Delete; its Discard removes it from Mima only. Offline or on a timeout the card comes back, but a delete already sent may still land later. A failed copy brings the card back with a toast naming the network. Your own posts and replies are no longer aged out of Mima's local store (older ones under a since-changed handle may still be). Do not claim deleting on X or LinkedIn, or deleting one copy of a cross-post.
- **Omnibox:** one composer posting to several networks at once (direct to Bluesky/Mastodon; assisted to X/LinkedIn).
- **Conversations:** messages, mentions and DMs from all connected networks, unread badge, pin, reminders to resurface, optional AI thread summaries.
- **Filters:** hide reposts; respects Bluesky/Mastodon mute and block lists. The local Muted Accounts feature was removed in 0.8.0: do not claim muting in Mima.
- **Lists (0.7.0):** lists from Bluesky and Mastodon, imported read-only, filter the Timeline (not the Board). No editing in Mima, no X lists yet.
- **Composer polish (0.7.0):** searchable emoji picker. The Timeline holds new posts behind an "N new posts" button while the reader is scrolled down.
- **Agent connection (0.7.0):** a local, read-only MCP server, off by default, for Claude Desktop, Codex (ChatGPT app), Claude Code, Goose and other local-MCP apps; set up from "Connect Mima to your agent" in the header or Settings > Connectors. Loopback only, token-protected. Do not claim "nothing leaves your Mac": text the agent reads goes to the agent and the company running its model. Cloud chats (claude.ai, ordinary ChatGPT) cannot reach it. Updates (0.8.1): "Restart to update" installs with an AI app connected, but only when updating from 0.8.1 on; from 0.7.0 or 0.8.0 the user quits the AI app once. Installing from the .dmg: quit connected AI apps first. The AI app may need a restart after an update.
- **AI (optional):** Thread Summaries via a local model (Llama 3.2 3B, ~2GB, offline) or the user's own OpenAI/Anthropic/Google key, or off.

Copy decisions (user, 2026-10-14; scoped to the landing page on 2026-12-01): on the landing page (`index.html`), X and LinkedIn may be presented alongside Bluesky and Mastodon without Beta labels or assisted-posting caveats ("People care about capability, not minutiae"); "Compose once … post it to every network" stays there. `llms.txt` and the Learn guides describe assisted posting precisely, because agents repeat them as fact.

Copy decisions (owner, 2026-11-25, mima-social/site#50): the website sells what AI does for you and does not reassure people who don't want AI ("They are not a customer"). No "works with no AI", "off until you turn it on" or "see what's AI and what's human" copy, and no bring-your-own-key copy (being removed, desktop#2300). The MCP server is a main feature. The Privacy facts below still bind every claim.

Not shipped (do not claim): Windows/Linux/Intel builds, Telegram, RSS, newsletters other than Substack (and no publishing of Substack articles), WhatsApp, Signal, topic clustering, hate/toxicity screening, multiple accounts per network, direct posting or DMing on X/LinkedIn, open source.

Undecided: public download URL (repo is private; placeholder until hosted), demo video, future pricing ("free at launch", paid features possible later).

## Brand Commitments

- Name: Mima (Mima Labs LTD, England & Wales). Brand guide: `~/Dropbox/2 Areas/Mima/MimaStyleGuide` (Mima.pdf, styles.css, icons, logo, squiggles, marketing backgrounds) is binding.
- Voice: friendly, calm, a little playful with a mature tone. Sentence case; no em dashes in UI copy; AI-generated text set in serif italic.
- In-app line: "Mima collects all your social feeds and friends in one calm place."
- Logo: looping M "looping you in, no matter where you are coming from." Animated M draw-on is approved for the heading.

## Evidence on Hand

- Real app (can be screenshotted by the founders); onboarding copy; brand guide; marketing backgrounds; app icons.
- Testimonials: only the quotes approved on mima-social/site#20, word for word (trimmed only with "…"), with the name, role line, link and photo each person agreed to. `tests/test_testimonials.py` holds the approved text. Add or change a quote on the issue first.
- Absent, do not fabricate: further testimonials, user counts, press, benchmarks, reviews, real app screenshots in this repo, the demo video.

## Product Principles

1. Your people, not the platform's priorities: chronology and choice over engagement ranking.
2. One place, honestly: say exactly what each network supports, including Beta limits.
3. Calm by default: nothing in the product or page should feel like it is fighting for attention.
4. Private because of how it is built: data and accounts live on the user's Mac, and we explain the mechanism plainly, including its limits.

## Privacy and Security Facts (for earnest explanation)

- No Mima backend for user content: sync, storage and AI run on the user's Mac; network calls go from the Mac to each platform. Content is "processed locally on your device and is not received or stored by us"; never used for ads, analytics or AI training.
- Account credentials and tokens encrypted with macOS Keychain (Electron safeStorage). Bluesky/Mastodon sign in via OAuth in the default browser, so Mima never sees those passwords.
- X/LinkedIn sign in on the platform's own login page inside a sandboxed Mima window with no Mima script on it; network capture starts only after the session cookie appears, and no code reads password fields or submitted form data (verified against `next`, 2026-10-14). Mima keeps only the signed-in session cookies locally (and X request auth headers in memory). Claim to use: "We never store your passwords", never "we never see" for X/LinkedIn.
- Website copy rule (user, 2026-10-14): mention Mac only in download contexts; elsewhere say "your computer(s)". Don't call telemetry "opt-in" while the app's consent toggles default to on; "You choose what to share before anything is sent" is accurate.
- Local database is a SQLite file on the Mac and is **not** encrypted at rest (rely on macOS FileVault); do not claim an encrypted database.
- Telemetry (PostHog EU): crash reports, network names, feature taps, launch ping; excludes post/message content, credentials and contact names; shown before anything is sent, toggles default on (opt-out). Do not claim "nothing ever leaves your device".
- AI summaries are fully local only with the local model; bring-your-own-key sends content to that provider.
- App is sandboxed, signed with Developer ID, hardened runtime, notarized by Apple.
- Camera (0.8.1): a web connector's own page (X's "Confirm with Face" at sign-in, the assisted composer or reply) may use the camera, video only, only in a window the user can see, after the macOS prompt. Never the main window, a hidden capture window, the microphone, or a third-party frame. The video goes to the platform's page, not to Mima.
- The website (not the app) runs Google Analytics (G-GHJGZHDR95) without a consent prompt; the user chose to keep it as is (2026-10-14).
