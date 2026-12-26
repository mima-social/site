# App screenshots

The landing page shows the Mima app through **images**, not live HTML. Real
screenshots can't be used: they contain real people's names, faces and posts.
So this folder holds **dummy pages** that recreate the real app UI, filled with
fictional people and posts, and a script that renders them to WebP images in
`site-assets/app/`.

## Quick start

```sh
python3 app-shots/build.py   # write the dummy pages (app-shots/*.html)
sh app-shots/render.sh       # render them to site-assets/app/*.webp
```

`render.sh` needs Google Chrome (headless) and `cwebp` (`brew install webp`).
It starts a temporary static server on port 8799 (override with `PORT=`), so
run it from anywhere; it works from the repo root. To render only some
pictures, name them: `sh app-shots/render.sh agent-button sort-menu`.

To look at a dummy page in a browser, serve the repo root
(`python3 -m http.server`) and open, for example, `/app-shots/board.html`.

## How it works

1. **Styles copied from the app.** `app.css` reproduces the Mima desktop app's
   UI from `mima-social/desktop` at the `v0.8.0` tag:
   - tokens from `src/styles/globals.css` (Ube theme, light mode: colours,
     type scale, radii, shadows);
   - the components each view shows, matched value by value. `build.py`'s
     comments name the file for each piece.

   Every view uses one shell, `page()` in `build.py`, and every CSS rule that
   belongs to the 0.8.0 look is scoped to the body class `v08`:
   - **Title bar** (`App.tsx`): the logo with its "beta" pill
     (`common/MimaLogo.tsx`), News and Conversations with the unread count,
     the "Connect Mima to your agent" button (`common/ConnectAgentButton.tsx`),
     the theme toggle.
   - **News Wall header** (`common/PageHeader.tsx`, `news_head_08()`): account
     chips in alphabetical order with no "+" once every network is connected
     (`Conversations/PlatformFilterToggles.tsx`, `utils/platform-order.ts`);
     Timeline / Board and All / Saved as icon-and-label segments on a lifted
     white thumb (`ViewToggle.tsx`, `SavedFilterToggle.tsx`); Sort and Lists
     as outlined pills (`FeedSortDropdown.tsx`, `ListsPicker.tsx`). The
     controls wrap under the title when the window is too narrow for one row.
   - **Timeline posts** (`post_08()`): one lifted card per row
     (`globals.css` `.timeline-card`), the body starting at the author's
     name, and only the actions the post's network supports
     (`PostCard.tsx`): Reply, Save and Share everywhere; Repost and Like on
     Bluesky, Mastodon and Substack, not on X or LinkedIn. Your own post adds
     Delete, or shows "Posting…", or "Not sent" with Retry, Edit and Discard
     (`NewsWall/UnsentPostActions.tsx`).
   - **Board** (`NewsWall/BentoGrid.tsx`, `post_08(board=...)`): columns at
     least 20rem wide, each tile a lifted card with "View post" or "View
     thread" over a post whose time sits beside the network's mark.
   - **Conversations** (`ConversationsView.tsx`, `ConversationListItem.tsx`,
     `row_08()`): the list on one lifted card; unread counts in
     `ui/CountBadge.tsx` colours; a busy conversation's row shows its AI
     summary. An open conversation (`ConversationModal.tsx`, `conv_dialog()`)
     is a dialog over a scrim that covers the whole window.
   - **Composer** (`composer_08()`: `Omnibox/Composer.tsx`,
     `PlatformSelector.tsx`): Insert emoji, the "Post to" label, five raised
     round network buttons in alphabetical order, and the shortcut keys in
     the browser's monospace face. Bluesky, Mastodon and Substack start
     selected, LinkedIn and X not; the landing page's compose pictures and the
     cross-posting guide's show all five switched on.
   - **Settings** (`Settings/SettingsModal.tsx`): eight tabs, the current one
     underlined in the accent colour.

   The demo persona has all five networks connected: Bluesky, LinkedIn,
   Mastodon, Substack, X.

   Two screenshots of the running app at 0.8.0 (Settings > Accounts over
   Conversations, and onboarding with every network connected) were used to
   check the shell. Where they and the source disagreed, the pages follow the
   screenshots: the current Settings tab's underline is the accent colour,
   shortcut keys are monospace, a dialog's scrim covers the title bar and
   composer, and LinkedIn's mark is solid everywhere.

   Copied as-is from the app repo:
   - `fonts/`: Gen Interface JP (UI, and its Display cut in SemiBold and Bold),
     Source Sans 3 (what people wrote) and Source Serif 4 italic (AI text).
   - `icons.svg`: the app's icon set (`src/assets/icons/*.svg`) plus the solid
     platform marks from `src/components/common/PlatformIcon.tsx`, among them the
     app's Substack mark. It includes the
     app's own Claude and OpenAI marks (`Claude.svg`, `OpenAI.svg`), which
     the Connectors cards show.

2. **Fake content in one place.** `build.py` holds every person, post and
   conversation, and writes the pages:

   | Page | Shows | Used for |
   |---|---|---|
   | `board.html` | News Wall, Board view: three columns of tiles with a post from each of the five networks in view. Drawn as a 1104px window (see Rendering) | Hero tour: "One feed for your people" |
   | `compose.html` | The same board, an empty text box with no placeholder, all five networks selected | Hero tour: "Compose once" (the site types into it) |
   | `compose-typed.html` | The same with the message typed in, at the true scale (a 960px window, two columns) | Phone version of the compose tab; Learn: the composer close-up |
   | `conversations.html` | Conversations list: pinned, two unread (one a public reply on Substack), a reminder, Mima's own conversation. Drawn as a 1104px window | Hero tour: "Every conversation" |
   | `feed.html` | News Wall, Timeline view: the two-row header at 960px and posts on cards | Frame for the "Catch up" scroller |
   | `timeline-strip.html` | A tall strip of eleven Timeline cards, newest first, no chrome; a Substack Note and article among them | Scrolls inside the "Catch up" frame |
   | `summary.html` | A private Mastodon conversation with two people, open, with the catch-up AI summary | Phone/backup view |
   | `summary-card.html` | Just that conversation dialog, close up | AI section |
   | `thread.html` | An open Bluesky DM over the Conversations list | Landing page: decorative picture |
   | `phone.html` | Loads any page in a 390px frame | Phone renders (see below) |
   | `accounts-card.html` | Settings, Accounts tab with all five networks connected, in the app's order, "Experimental" on the web-connector accounts (dialog alone) | Learn: cross-posting guide |
   | `post-status.html` | Your own posts on the News Wall: Posting…, Not sent (Retry / Edit / Discard), and sent to five networks, with no Delete because X and LinkedIn copies can't be deleted (0.8.1) | Learn: cross-posting guide |
| `delete-crosspost.html` | Two of your own posts at `v0.8.1`: one sent to Bluesky, Mastodon and Substack, its actions ending in Delete; one sent to Bluesky and X, with no Delete (`PostCard.tsx`, `useCopiesCanDelete.ts`, `ipc/posts.ts` `checkEveryCopyDeletable`) | Learn: deleting a cross-post |
   | `sort-menu.html` | The News Wall at `v0.8.0` with the sort menu open: Newest, Most active, Least active, Recent interaction (`utils/feed-sort.ts`) | Learn: cross-posting guide |
   | `omni-reply.html` | The composer replying to your own cross-post: the reply context, Reply, all five networks selected | Learn: cross-posting guide |
   | `accounts.html` | The same Settings dialog over Conversations, as the app opens it. No picture is made from it | Spare view |
   | `inbox-summary.html` | Conversations list with an AI summary row for a busy conversation | Learn: inbox guide |
| `connectors-card.html` | Settings at `v0.8.1` (eight tabs), Connectors tab: Local MCP server on, Claude Desktop connected, the other three app cards not yet connected (dialog alone) | Learn: AI agents guide |
| `agent-button.html` | The top of the News Wall with the header's "Connect Mima to your agent" button | Learn: AI agents guide |
| `lists-rail.html` | News Wall Timeline at 1280px with the Lists rail: a Bluesky list selected, a Mastodon list with the new-posts dot. At this width the header has no Lists dropdown | Learn: lists guide |
| `agent-chat.html` | **Not a Mima view.** A generic, unbranded AI chat window: asked "Over the last week, which of my posts have done the best on each network?", it answers in plain text: "Checking your accounts…", what it will do, "Used Mima ›", then a table (Network, Top post, Likes, Reposts, Replies) with a row for each of the five networks, and one bullet. Invented posts and numbers for the cast's Rosa Lin | The "Give your AI Assistant social awareness" section (still and animation) |
| `agent-people.html` | **Not a Mima view.** The same chat window with a question about people: asked "Who's waiting on a reply from me?", it answers in plain text with three bullets (Tomás Ruiz on Bluesky, Ines Okafor on Substack, camerawork on Mastodon) and a closing note. It agrees with the Conversations picture. Labelled "Example: made-up people" | Hero tour: "Connect to your AI Assistant" |
| `conversations-07.html` | Conversations at `v0.8.1`, the whole window (the name is from the release that first drew it): the shared page header with the five account chips (`PlatformFilterToggles.tsx`), All / Public / Private and All / Unread; the list as one lifted card with a pinned row, two unread rows with `CountBadge` counts, a row with a reminder, one row drawn hovered so Pin conversation and Set reminder show, a public reply on Substack among the unread, and Mima's own conversation last (`ConversationsView.tsx`, `ConversationListItem.tsx`, `SystemConversationListItem.tsx`). Its shell was checked against a screenshot of the running app; the rows were not. `conversations.html` is the landing page's shorter cut of the same list | Guides: find your way around; and, cropped to the composer, `composer.webp` |
| `settings-general.html` | Settings as Mima > Settings… opens it: the General tab with Appearance (Light / Dark / System, System selected), Accent color (Ube selected) and Version ("Your version: Mima v0.8.1") with Check for updates (dialog alone). The eight tabs are wider than the dialog, so the last runs off its edge, as in the app. Matched to `Settings/SettingsModal.tsx` and `Settings/PreferencesPanel.tsx` at `v0.8.1`; drawn from the source, not checked against the running app | Guides: find your way around |
| `onboard-networks.html` | Onboarding's first step as a new person sees it: the Welcome heading and the Connect tiles in the app's order (Bluesky, LinkedIn Web Connector, Mastodon, Substack Web Connector, X Web Connector, X OAuth coming soon), Continue not yet available (dialog alone). The tiles' region scrolls in the app, so the last row is cut. A screenshot of the running app with every network connected confirms the tiles' order, marks and the scrolling region; the not-yet-connected state shown here was not seen running. Matched to `Onboarding/GettingStartedModal.tsx` and `Accounts/ConnectAccountForm.tsx` at `v0.8.1`; drawn from the source, not checked against the running app | Guides: install and connect |
| `news-wall.html` | The News Wall Timeline at `v0.8.1`: the `anim-news` page under its own name | Guides: `news-wall.webp` |
| `news-wall-saved.html` | The News Wall Timeline at `v0.8.1` with Saved switched on (`SavedFilterToggle.tsx`) and only saved posts, each bookmark filled (`PostCard.tsx`: Bookmark Filled, `.action-btn-bookmark-active` in `globals.css`). Saved lists by date saved, so the posts' ages need not run in order | Guides: find your way around |
| `substack-wall.html` | The News Wall Timeline with two Substack posts: a Note, and an article, whose link card is the post (cover, the publication's domain, title, and the article's opening lines; `substack-parsers.ts`, `PostCard.tsx` `LinkCardComponent`). Both show Reply, Repost, Like, Save and Share | Learn: Mima 0.8.0, Substack |
| `notifications-card.html` | Settings, Notifications tab (`Settings/NotificationsPanel.tsx`): "Show unread conversations count" on, "Alert me about new activity" on, the "Alert me about" grid with a row per connected network, sound and Dock bounce off, "Who it's from" chosen (dialog alone) | Learn: Mima 0.8.0, notifications |
| `video-post.html` | Your own post at the top of the News Wall while its video is sent to Bluesky, Mastodon and Substack: dimmed, with "Processing video… 40%" and a progress bar in place of the actions (`PostCard.tsx`, `media/MediaUploadStatus.tsx`) | Learn: Mima 0.8.0, video |
| `video-compose.html` | The composer with a video attached: its tile above the text box with the length and size, the file name and Remove (`Omnibox/MediaAttachmentStrip.tsx`, `media/VideoTile.tsx`), and Bluesky, Mastodon and Substack selected | Learn: Mima 0.8.0, video |

   People and media are fictional:
   - handles use reserved `.example` domains or `_demo` suffixes so none can
     belong to a real account;
   - avatars (`assets/avatars/a0–a7.png`) and post photos
     (`assets/posts/*.webp`) are AI-generated, each with its generation prompt
     embedded or in a `.json` sidecar.

   **The AI chat window** (`agent-chat.html` and `agent-people.html`, both from
   `chat_page()` in `build.py` and styled by `agent-chat.css`, not
   `app.css`) stands in for whichever AI app someone connects to Mima's MCP
   server. Keep it generic: neutral greys and a plain sans, no Claude, ChatGPT
   or other product name, logo or look (the Claude and OpenAI marks in
   `icons.svg` are for the Connectors cards only). The assistant only reads;
   Mima's server cannot post or reply.

   The assistant answers in **plain Markdown text**, the way agents do: a
   sentence, a table, a bullet list. No avatars, network icons, chips or cards:
   those would read as MCP Apps (answers the server draws), which Mima does not
   ship at v0.7.0. "Mima" appears only as a word ("Used Mima ›"). Ask it only
   what the shipped tools can answer (`electron/main/mcp/tools.ts` in
   mima-social/desktop): the posts question needs `list_accounts`, then
   `get_author_posts` with `since: "7d"`, which returns likes, reposts and
   replies; the people question needs `list_conversations`, which says whose
   message is last in each conversation. The content is invented; say so
   wherever a picture is shown: the title bar carries "Example: made-up posts"
   (or "made-up people") on every render ("Example" alone on the phone render), and the alt text and the note under the section's window say it too. The phone
   render drops the plan sentence and the days so the answer fits.

3. **Rendering.** `render.sh` loads each page in headless Chrome at 2× pixel
   density and converts it to WebP:

   | Output | Window (CSS px) | Notes |
   |---|---|---|
   | `board`, `compose`, `conversations` | 960 × 648 | The hero tour. Each is a 1104 × 745 window drawn into this size (`html.wide` in `app.css`, zoom 960 / 1104), so the Board has three columns wide enough for a post's action row, and the chrome matches across the three |
   | `feed` | 960 × 648 | True scale, to match `timeline-strip` |
   | `agent-people` | 960 × 648 | The generic AI chat window, at the tour's size. Has a phone render too |
   | `agent-chat` | 780 × 600 | The same window for the agent section: narrower, so its text is larger on the page and the answer fills it. Has a phone render too |
   | `thread` | 800 × 540 | |
   | `summary` | 800 × 660 | |
   | `summary-card` | 720 × 542 | Close-up for the AI section |
   | `timeline-strip` | 960 × 3949 | The strip's own height (measure the page if its posts change), so it repeats with no seam |
   | `inbox-summary` | 960 × 648 | Learn |
   | `accounts-card` | 720 × 800 | Learn. Ends under the fifth account |
   | `post-status` | 960 × 890 | Learn. The height fits the three posts |
   | `sort-menu` | 960 × 420 | Learn |
   | `omni-reply` | 960 × 648 | Learn |
| `delete-crosspost` | 960 × 720 | Learn. The height fits the two posts |
   | `compose-typed-desk` | 960 × 648, cropped to the bottom 288 px | Learn: just the composer |
| `connectors-card` | 720 × 928 | Learn. The height fits the dialog's content: change it if the cards change |
| `agent-button` | 960 × 360 | Learn. Short, so the header button reads |
| `lists-rail` | 1280 × 800 | Learn. The rail only shows at 1280px and wider |
| `onboard-networks` | 672 × 640 | Guides. The onboarding dialog's own size |
| `news-wall` | 960 × 648 | Guides |
| `news-wall-saved` | 960 × 648 | Guides |
| `composer` | 960 × 900 from `conversations-07.html` (the same composer), cropped to the bottom 140 px | Guides: just the composer. The taller window leaves the band above it empty |
| `conversations-07` | 960 × 866 | Guides. The height fits the eight rows and the composer: change it if the rows change |
| `settings-general` | 720 × 808 | Guides. The height fits the General panel |
| `substack-wall` | 960 × 928 | Learn. The height fits the two posts: change it if they change |
| `notifications-card` | 720 × 1014 | Learn. The height fits the Notifications panel |
| `video-post` | 960 × 1002 | Learn. The height fits the pending post and the one under it |
| `video-compose` | 960 × 648, cropped to the bottom 288 px | Learn: just the composer, with its video tile |
   | `<view>-m` (phones) | 390 × 520, via `phone.html` | The narrow layout in `app.css` (`max-width: 520px`) reflows the UI, then the result is cropped to 780 × 1040. This layout is the site's own: the app's window is never under 800px wide. It drops the agent button, the theme toggle and the header's switches, and has one Board column |

   Headless Chrome won't make a window narrower than ~500px, which is why the
   phone frames go through `phone.html` (a 390px iframe).

## Which release a picture matches

Every picture has a sidecar, `site-assets/app/<file>.json`, written by
`render.sh` (stills) and `animate.py` (animations) through `provenance.py`.
Its `appVersion` is the Mima release whose tag the view was compared with, or
`null` when no release vouches for it. `tools/guides_drift.py` reads it to
list the pictures a new release has left behind (README, "Keeping Guides in
step with the app").

- **One place sets versions:** `VIEW_VERSIONS` in `provenance.py`, keyed by
  view. A view that isn't listed is `null`.
- **Raise a view's version only after** comparing its markup and styles with
  `mima-social/desktop` at that tag and looking at the new render. A release
  shipping is not a reason: `null` is the honest value for a view nobody
  compared.
- **An animation** takes the release all its views share, else `null`.
- **Edit the map, never a sidecar.** `tests/test_provenance.py` fails when a
  sidecar disagrees with the map.
- These views are at `0.8.1`: `agent-button`, `connectors-card`,
  `conversations-07` (and `composer`), `lists-rail`, `news-wall`,
  `news-wall-saved`, `onboard-networks`, `settings-general`, the five
  `anim-*` views behind `connect-claude-desktop`, `post-status`, `omni-reply`
  and `delete-crosspost`: no source
  file they copy changed between `v0.8.0` and `v0.8.1` except the Delete rule
  and the version line, and each render was looked at. The other views stay at
  `0.8.0`, the release they were last compared with. The Guides pages cite
  these pictures, so `tools/guides_drift.py` compares against this number.
- The phone frames (`-m`) carry their view's version, but their layout is the
  site's own reflow, which no release vouches for.

## Design review

The design detector (Impeccable) checks these pages against
[`DESIGN.md`](DESIGN.md) in this folder, which describes the **app's** design
system, not the website's. When it flags a page:

1. Find the app's value for that element at the release tag.
2. If the page drifted from the app, fix the page and re-render its pictures.
3. If the page matches the app and the app's value is a token missing from
   `DESIGN.md`, add the token there.
4. If the page matches the app and the finding is still right (a contrast or
   heading problem in the app itself), leave the page faithful and report it
   to `mima-social/desktop`.

Do not add ignore entries for these pages to `.impeccable/config.json`.

## Animations

A Learn guide can show a feature in motion. An animation is a **scene**: a
script that plays over the dummy pages, with a pointer that glides and clicks.
No screen recording is involved, so the people stay fictional and a re-render
gives the same video.

```sh
python3 app-shots/build.py            # the dummy pages the scenes play over
python3 app-shots/animate.py          # every scene (or name one)
```

`animate.py` needs Google Chrome, `ffmpeg` and `cwebp` (`brew install ffmpeg webp`).
For each scene it writes `site-assets/app/<scene>.mp4` (H.264, no sound),
`<scene>-poster.webp` (the still shown before it plays) and `<scene>.mp4.json`
(origin, the Mima release it matches, size, length and a description in
words). When a step has no pointer movement, click or clock, the renderer
reuses the first still after the fade for the rest of that step. Use a clock
for any view that changes on its own. Chrome gets up to three attempts per
capture. Up to three captures run at once. Set `WORKERS=1` on a busy machine
or `WORKERS=6` to restore the previous concurrency.

To add one:

1. **Make a view for each state** in `build.py`: one dummy page per moment
   the app looks different (before the click, while it works, after). Name
   them `anim-<what>`. Give the thing to be clicked a `data-anim="<name>"`
   attribute when it has no class of its own.
2. **Write the scene** in `scenes.py`: its window size, and steps of
   `view`, `ms`, an optional `to` selector the pointer glides to, and `click`.
   The file's docstring lists every field. For typing or streaming text, one
   view can draw itself: mark its step `clock` and give the page a
   `window.mimaFrame(ms)` that sets the page for that moment (see
   `agent-chat`). Give the step `from` to open on a later moment of that clock.
3. **Watch it** before rendering: serve the repo root and open
   `/app-shots/player.html?scene=<scene>`. It loops.
4. **Render**, then look at frames from the video, not only the player.
5. **Use it in a guide** like a picture, on its own line:
   `![What happens, step by step](/site-assets/app/<scene>.mp4 "Caption")`.
   The alt text is the only version a screen reader or an AI agent gets, so
   it says what happens in order.

How it works: `player.html` draws the frame for any time `t`
(`?scene=<scene>&t=<ms>`), as a pure function of `t`. `animate.py` writes
`scenes.js` from `scenes.py`, screenshots one frame per 1/fps second in
headless Chrome at 1.5× pixel density, and joins them with `ffmpeg`. The views
sit in stacked iframes and crossfade.

On the page (`learn-src/md.py`, `learn/learn.js`), an animation is a muted,
looping `<video>` with controls. It plays while it is on screen and pauses
when it leaves. Readers who ask for reduced motion see the poster and start
it themselves.

| Scene | Window (CSS px) | Length | Used for |
|---|---|---|---|
| `connect-claude-desktop` | 960 × 800 | 12 s | Learn: MCP server guide |
| `agent-chat` | 780 × 600 | 12.5 s | Landing page: "Give your AI Assistant social awareness". Opens as the question is sent (`from`), so no frame is an empty chat |

## How the site uses the images

- **Hero tour** (`index.html` `#shot`, `launch.js`): the four tabs crossfade
  between `board`, `compose`, `conversations` and `agent-people`.
  - The compose tab zooms 2× into the lower left of `compose.webp`, where the
    text box and the "Post to" row are. The typed message is real HTML over
    the image (`.typing` in `launch.css`), positioned in container units so
    it lines up at any size.
  - `.typing` is aimed at the text box: `left` 2.99% (the text starts 28.7px
    into the 960px picture), `bottom` 9.46% (the line is centred 67.8px from
    the bottom), `font-size` 1.3587cqw (the app's 15px type at the picture's
    960 / 1104 scale), in the site's UI face, which is the app's.
  - Change the composer's position, the window's scale or the render size
    and you must re-aim all three. Check with `/#tour-compose` at 1280px and
    at a width between 601 and 900px.
- **Catch up** (`.scroller`): `feed.webp` is the static frame. `timeline-strip`
  scrolls behind a window cut over the feed area: `top` 25.31% and `height`
  57.25% in `launch.css` (from under the two-row header at 164px to the
  composer's top edge at 535px, of 648). The loop distance in
  `@keyframes timeline` is the strip's height ÷ width × 100cqw:
  3949 ÷ 960 × 100 = 411.354cqw. The pause button's `top` uses the same
  25.31%.
  - The strip's cards sit where the frame's do, and its 12px of space above
    and below make the 24px gap where it repeats.
  - Change the header's height, the composer's, or the strip's posts and you
    must re-cut the window and recompute the loop.
- **Give your AI Assistant social awareness** (`.chat-win`): `agent-chat.webp` is the
  still, and `agent-chat.mp4` plays over it while the section is on screen,
  with a pause button under the window, beside the caption. Phones and reduced
  motion keep the still.
- **AI section**: `summary-card.webp`.
- **Learn guides** use the Learn views above as figures in their Markdown
  (`![alt](/site-assets/app/<view>.webp "caption")`), plus `conversations.webp`.
- **Phones** (≤ 600px): every `<picture>` swaps to the `-m` image; the zoom,
  typing and scroller are off.
- `index.html` declares each picture's pixel size. Keep `board`, `compose`,
  `conversations`, `feed`, `summary-card` and the `-m` files at theirs.

## Social share image

`og.html` is the source for `site-assets/og-image.jpg` (the link-preview card,
2400 × 1260). It reuses the board screenshot, so re-render it after the app
shots change:

```sh
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new \
  --force-device-scale-factor=2 --virtual-time-budget=4000 --window-size=1200,630 \
  --screenshot=site-assets/og.png http://localhost:8765/app-shots/og.html
sips -s format jpeg -s formatOptions 88 site-assets/og.png --out site-assets/og-image.jpg && rm site-assets/og.png
```

## Changing things

- **Different fake content:** edit `build.py`, then run both commands.
- **The app's UI changed:** update `app.css` (and the markup helpers in
  `build.py`) to match the release's tag in `mima-social/desktop`, re-render,
  and raise the view's entry in `provenance.py`. Compare each piece with the
  file at the tag, not with the diff since the last release: a file that did
  not change can still differ from a page that was drawn wrong. Check the
  hero tour, the "Catch up" scroller and the AI section afterwards; overlay
  positions depend on the layout ("How the site uses the images").
- **New fake photo or avatar:** generate it, save it under `assets/`, and keep
  its prompt with it (embedded, or as a `.json` sidecar), so every image's
  origin is on record.

These pages copy the app by hand, so they drift when the app's design changes.
The longer-term fix, rendering the app's own components with fixture data in
the desktop repo, is mima-social/desktop#1396.
