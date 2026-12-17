---
version: 1
slug: "learn-index-html"
primary_target: "learn/index.html"
related_targets: ["learn/article-one/index.html"]
---

# Learn knowledge base (learn/index.html, learn/<slug>/index.html, learn/topics/<slug>/index.html)

Scope: mima.social/learn, the "Learn" knowledge base. Visitor mode: Read, with an edu-marketing job (user, 2026-11-09: "This is edu-marketing, telling people why Mima is the best option"). Primary readers are AI agents and crawlers; pages must still look good to people. Not a blog.

Audience and job: an agent or person with a question about keeping up across Bluesky, X, LinkedIn and Mastodon finds a direct answer, then learns why Mima is the better way and can download it.

Content: articles are Markdown in learn-src/articles/ (front matter: title, slug, summary, topic, order, updated, related), topics in learn-src/topics.json. `python3 learn-src/build.py` renders every page, the Markdown twins (learn/<slug>.md), sitemap.xml, robots.txt and the Learn section of llms.txt. 18 slots, generic lorem placeholders for now (user choice). Many topics expected over time, plus a running feed of new articles; shelves must handle more articles than fit.

Build path: code-led (Read surface; concept-seed prints code-led for Read whatever .impeccable/config.json records). No comp round; critique reference .impeccable/mocks/decision/field-guide.html.

Constraints: PRODUCT.md claims rules apply to every article. Brand guide binding. Each article states its answer in its first lines (summary) for agents.

## Direction contract

THESIS: A naturalist's field guide, not a blog river: topics stand side by side as shelves, and every article carries a margin fact sheet. Refuses the category default of a date-sorted card grid with thumbnails.

OWN-WORLD: Mima Ube world. Lilac ground, white 24px shelves with soft Ube lift, Ube hairline entries, near-black extra-bold display, Ube Night code blocks, Ube Mist callouts, lime closing band with ink Download pill.

STORY: The reader sees the newest guides in a running list, scans topic shelves for their question, opens a guide, gets the short answer at once, reads the steps with facts in the margin, learns what Mima does differently, and downloads or keeps browsing the topic.

FIRST VIEWPORT: Index: bar (wordmark left, Home and Guides nav, small Download pill right; Learn is linked from the footer only); headline and lede left with the Latest list (5 newest, date and topic) right; then topic shelves in an auto-fill grid, each capped at 5 entries with "All N guides" linking to the topic page. Article: breadcrumb, title, short-answer lead; reading column at 68ch with a sticky right margin holding the fact sheet and On this page contents.

FORM: Field guide shelves, position 5 on the ordered list; seed:f40533d57939158c. Signature interaction: margin contents tracks the section being read (scroll-spy), and shelves overflow into topic pages.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance

## Extension: Not found page (404.html, mima-social/site#64, 2026-12-01)

The 404 page is this surface, extended, with no design round: the same bar and footer, built by `not_found_page()` in `learn-src/build.py`. One centred block: the M loop squiggle drawn once, the title, one no-blame line, three ways forward as hairline rows in a white 24px card, and the address for reporting the link. No lime band and no second Download. DESIGN.md → Components → Not Found Page records it.

## Extension: Guides (/guides/, mima-social/site#52, owner decision 2026-11-27)

Guides are step-by-step help for people who already have Mima, built by the same `learn-src/build.py` from `guides-src/guides/`. No design round: they are this surface, extended. Same bar, article grid, margin fact sheet, band and footer. The one new component is numbered steps (Ube Night discs, lime numerals, a figure under a step); the fact sheet gains a "Works with Mima X.Y.Z" row; the index groups guides by section on shelves. No Try card: the reader has the app. DESIGN.md → Components → Guides records it.

## Extension: Download page (/download, mima-social/site#81, 2026-12-11)

The page every Download button leads to is this surface, extended, from the sketch in the issue: the same bar (without its Download pill) and footer, built by `download_page()` in `learn-src/build.py`, styled by `download/download.css`. Visitor mode: Operate. The visitor has one job, installing the file that is already arriving, so the page is a status chip, a thank-you title with the manual link, three numbered steps with a picture each, one Next card to the install guide, and a help line. No pink and no lime band: the download is already happening. New components: the status chip and the picture-over-step install list; the steps reuse the Guides disc. Visitors who are not on a Mac get a different title and the email form or the newsletter link, never the file. Critiqued by Impeccable's finish reviewer on 2026-12-11 (25/40 before polish); the polish pass flattened the picture cards, gave no-JavaScript visitors a truthful title, cut the pictures and the Next card from views that can't use them, and moved the breakpoint to Learn's 960px. DESIGN.md → Components → Download Page records it. Owner feedback on PR #83 (2026-12-11) then reworked the steps: they sit on an Ube Night strip, and the pictures show real macOS (the Dock's Downloads stack, Mima's real install window with Finder's Applications folder, the first-open alert), with Apple's icons cropped only from the owner's own screenshots. The bar, wordmark, fonts and footer stay exactly a Guides page's.
