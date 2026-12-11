---
name: Mima desktop app (fixture pages)
description: The design system the dummy app pages in this folder follow. It is the desktop app's, not the website's.
colors:
  a-50: "#f5f0f8"
  a-100: "#ecdcf5"
  a-200: "#dabfeb"
  a-300: "#c6a3e0"
  a-400: "#b188d2"
  a-500: "#9b6fc4"
  a-600: "#8351b4"
  a-700: "#6b4394"
  a-800: "#543773"
  a-900: "#3d2952"
  background: "#f8f8f8"
  card: "#ffffff"
  foreground: "#0f0f0f"
  muted: "#f1f1f3"
  muted-foreground: "#67677e"
  subtle-foreground: "#6b6b84"
  border: "#e2e2e8"
  border-strong: "#b9b9c5"
  warning: "#d97706"
  destructive: "#dc2626"
  like-on-surface: "#b91c1c"
  like-surface: "#fbe9e9"
  status-success: "#16a34a"
  status-success-text: "#166534"
  status-success-surface: "#e7f5ec"
  switch-track: "#b4bcb7"
  static-black: "#010101"
  static-white: "#f8f8f8"
  window-close: "#ff5f57"
  window-minimize: "#febc2e"
  window-zoom: "#28c840"
  bluesky: "#1185fe"
  mastodon: "#6364ff"
  linkedin: "#0a66c2"
  substack: "#ff6719"
  substack-glyph: "#c94a0a"
  status-warning-text: "#92400e"
  scrim: "#00000080"
typography:
  ui:
    fontFamily: "Gen Interface JP, Inter, -apple-system, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.45
  display:
    fontFamily: "Gen Interface JP Display, Gen Interface JP, Inter, sans-serif"
    fontSize: "24px"
    fontWeight: 600
    lineHeight: 1.2
  user-content:
    fontFamily: "Source Sans 3, Inter, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.45
  ai-voice:
    fontFamily: "Source Serif 4, Georgia, serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.45
  code:
    fontFamily: "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"
    fontSize: "12px"
    fontWeight: 400
    lineHeight: 1.33
  share-card-display:
    fontFamily: "MimaDisplay, Avenir Next, Helvetica Neue, Helvetica, Arial, sans-serif"
    fontSize: "52px"
    fontWeight: 800
    lineHeight: 1.04
  share-card-ui:
    fontFamily: "MimaUI, Helvetica Neue, Helvetica, Arial, sans-serif"
    fontSize: "15px"
    fontWeight: 600
    lineHeight: 1.3
rounded:
  tag: "4px"
  checkbox: "6px"
  menu-item: "8px"
  sm: "12px"
  md: "16px"
  lg: "20px"
  xl: "24px"
  switch: "48px"
  pill: "999px"
---

# The app's design system, for the fixture pages

The pages in `app-shots/` are fixtures: they recreate the Mima desktop app so
the site can show it with fictional people (see `README.md` here). They follow
the **app's** design system, so the design detector checks them against this
file, not the website's `DESIGN.md` at the repo root.

The source of truth is `mima-social/desktop`: `src/styles/globals.css` (Ube
theme, light mode) and `docs/design-system.md`. The values above mirror the
tokens `app.css` declares in `:root`, last matched at the `v0.8.0` tag. When a
fixture needs a value that is not here, find the app's token for it and add
both; a value with no app token is drift in the fixture.

- **Type:** Gen Interface JP for the interface, its Display cut for page
  titles, Source Sans 3 for what people wrote, Source Serif 4 italic for
  AI-written text.
- **Engagement colours:** a liked post uses `like-on-surface` on
  `like-surface` (the app's `.action-btn-like-active`), which meets WCAG AA.
  The app's brighter `--like` red does not, so the fixtures do not use it for
  text.
- **Window chrome:** `window-close`, `window-minimize` and `window-zoom` are
  the macOS title-bar buttons, drawn so a picture reads as an app window.
- **Share cards:** `og.html` and `og-learn.html` are the website's link-preview
  cards, which frame an app picture in the website's own faces (the
  `share-card-*` roles). Everything else on them follows the root `DESIGN.md`.
- **Networks:** a network's fill (`bluesky`, `mastodon`, `linkedin`,
  `substack`; X is `static-black`) is for a filled chip or a tile's circle. A
  glyph on a plain surface uses the platform glyph colour, which for Substack
  is the darker `substack-glyph` (`--platform-substack-glyph`), because the
  orange fill is under 3:1 on white. `static-black` and `static-white` are the
  theme-fixed inks on those fills (`--static-black`, `--static-white`).
- **Beta marks:** the logo's "beta" pill is `a-900` on `a-100`
  (`ui/BetaBadge.tsx`). A Connect tile's "Beta" tag is `status-warning-text`
  on a 10% `warning` wash.
- **Small radii:** `tag` is Tailwind's `rounded` (keyboard keys, the Connect
  tiles' Beta tag, a video tile's caption), `checkbox` the styleguide's
  `.checkbox`, `menu-item` its `.menu-item`.
- **Shadows** (`globals.css`): `--shadow-chip` under the current segment of a
  view switch, `--shadow-card` under a Timeline card and the Conversations
  list, `--shadow-media` under a post's media, `--shadow-toggle` under the
  composer's network buttons, `--shadow-menu` under a menu.
- **Headings:** the News Wall's title is an `h2` (`PageHeader as="h2"`) and a
  link card's title an `h4` (`LinkCardComponent`), as in the app.
- **Dialog headings:** dialog titles are `h2`, as Radix `Dialog.Title` renders them
  in the app.
- **Dialogs:** `scrim` (`--scrim`, `--alpha-light-50`) covers the whole
  window under a dialog, title bar and composer included. The current
  Settings tab is underlined in `a-600` (`--accent`).
- **Network badges:** an account card and an open conversation name the
  network on its fill (`.platform-*-bg`): `static-black` text on `bluesky`,
  `mastodon` and `substack`, `static-white` on `linkedin` and on X's
  `static-black`. A web-connector account's "Experimental" pill is
  `status-warning-text` on a 10% `warning` wash with a 20% `warning` edge.
- **Sending states:** "Not sent" is `destructive` text with the Danger icon
  (`UnsentPostActions.tsx`). A post that is still sending is drawn at 60%
  opacity and its "Posting…" line at 60% again (`PostCard.tsx`), which is
  below AA; the fixtures keep it, because it is the app's.
- **Shortcut keys:** `kbd` uses the `code` face (the browser's monospace) at
  the caption size, on `card`.
- **Board:** a tile is the same lifted surface as a Timeline card
  (`--shadow-card`, `xl` radius). "View post" is a ghost button in
  `muted-foreground`.
- **AI text:** the summary is `ai-voice` at 1.7 line height
  (`--text-system`); its sparkle is `a-500` (`--primary`) and a reference
  arrow `a-600` (`--primary-text`).
