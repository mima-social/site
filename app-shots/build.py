#!/usr/bin/env python3
"""Generate the dummy Mima app pages in this folder from fake content.

Run `python3 app-shots/build.py`, then `sh app-shots/render.sh` to turn them
into the screenshots the site uses. Everything here is fictional: no real
people, handles or posts. Keep the markup in step with mima-social/desktop
(see README.md).
"""

import pathlib

HERE = pathlib.Path(__file__).parent
AV = "../assets/avatars/a{}.png"
ME = "../assets/plates/thread-avatar.png"
THUMB = "../assets/plates/link-thumb.png"
PH = "../assets/posts/{}.webp"

WORDMARK = (HERE.parent / "site-assets" / "wordmark-path.txt").read_text().strip()


def icon(name, cls="i"):
    return f'<svg class="{cls}" aria-hidden="true"><use href="icons.svg#{name}"/></svg>'


def glyph(net):
    # Name-row and list glyphs are the outline mark in ink, not brand colour.
    return icon(net, "g")


def page(title, body, composer=None, v08=True, agent="none", cls="", badge=4):
    """A whole app window at v0.8.0 (App.tsx): the logo lockup with its beta
    badge (common/MimaLogo.tsx, ui/BetaBadge.tsx), News and Conversations with
    the unread count (ui/CountBadge.tsx), ConnectAgentButton, the theme toggle,
    and the composer (composer_08()) under the page.

    agent: ConnectAgentButton's state, "none" or "connected".
    cls: extra body classes. "wide" draws the page as a 1104px window scaled
    into the 960px picture (app.css), so the Board has three columns.
    badge: how many conversations are unread.
    """
    agent_btn = (f'<span class="agent-btn ok">{icon("check")}Mima is connected to your agent</span>' if agent == "connected"
                 else f'<span class="agent-btn">{icon("sparkling")}Connect Mima to your agent</span>')
    return f"""<!doctype html>
<html lang="en"{' class="wide"' if "wide" in cls.split() else ""}>
<head>
<meta charset="utf-8">
<title>{title} (Mima dummy view)</title>
<link rel="stylesheet" href="app.css">
</head>
<body class="{("v08 " + cls).strip()}">
<header class="titlebar">
  <div class="lights"><span></span><span></span><span></span></div>
  {LOGO_08}
  <nav class="nav">
    <a class="{'on' if title.startswith('News') else ''}">{icon('megaphone')}News</a>
    <a class="{'on' if title.startswith('Conv') else ''}">{icon('messages')}Conversations<span class="badge">{badge}</span></a>
  </nav>
  <div class="right">{agent_btn}<span class="tt">{icon("moon")}</span></div>
</header>
<main>
{body}
</main>
{composer or composer_08()}
</body>
</html>
"""


# The logo lockup (common/MimaLogo.tsx): the trimmed wordmark (94 of the 108
# artboard units), then the beta pill, centred on the letters' middle.
LOGO_08 = (f'<span class="logo8"><svg viewBox="0 0 94 52" fill="currentColor" aria-label="Mima"><path d="{WORDMARK}"/></svg>'
           '<span class="slot"><i></i><span class="beta">beta</span></span></span>')

# The demo persona's five networks in the app's order (utils/platform-order.ts:
# by display name). Bluesky, Mastodon and Substack post directly, so they start
# selected in the composer; X and LinkedIn post through their own composer and
# start unselected (Omnibox/activeSelection.ts defaultPlatformSelection).
NETS_08 = ("bluesky", "linkedin", "mastodon", "substack", "x")
DIRECT_08 = ("bluesky", "mastodon", "substack")
# Note length limits (utils/char-limit.ts), for the composer's fill ring.
CHAR_LIMITS = {"bluesky": 300, "mastodon": 500, "substack": 10000, "x": 280, "linkedin": 3000}


def composer_08(text="", media="", selected=DIRECT_08, nets=NETS_08, reply=None, blank=False):
    """The composer at v0.8.0 with five networks connected (Omnibox/Composer.tsx,
    PlatformSelector.tsx, EmojiPicker.tsx, MediaAttachmentStrip.tsx).

    Attached media sits above the text box. Row one: the text box, Insert
    emoji (a plain emoji), Attach media, Post (dimmed until there is something
    to post). Row two: the "Post to" label, one round button per network in
    the app's order, and the shortcut hint. No "+": every network that has a
    Connect tile is connected (common/AddAccountButton.tsx hides it then).
    A selected network: a white disc, the mark in its glyph colour, a thin
    grey ring that fills with the post's length (ui/ProgressRing.tsx with
    ringColor). Unselected: a grey mark on a grey disc.

    reply: (handle, snippet) when replying (Composer.tsx "reply-context"):
    who and what you are replying to sits above the text box, the button
    reads Reply and the hint "to reply". Replying to your own cross-post, the
    network buttons are that post's networks, all selected.
    blank: an empty text box with no placeholder and Post at full strength,
    for the picture the site types into.
    """
    def ring(net):
        frac = min(1, len(text) / CHAR_LIMITS[net]) if text else 0
        arc = (f'<circle class="arc" cx="12" cy="12" r="10" stroke-width="3" stroke-linecap="round" pathLength="100" '
               f'stroke-dasharray="100" stroke-dashoffset="{100 * (1 - frac):.1f}"/>') if frac else ""
        return (f'<svg class="ring" viewBox="0 0 24 24" fill="none" aria-hidden="true">'
                f'<circle class="track" cx="12" cy="12" r="10" stroke-width="1.5"/>{arc}</svg>')
    toggles = "".join(
        f'<span class="tg8{" on " + n + "-c" if n in selected else ""}">{ring(n) if n in selected else ""}{icon("s-" + n)}</span>'
        for n in nets
    )
    ready = bool(text or media or blank)
    ctx = ""
    if reply:
        handle, snippet = reply
        ctx = f"""<div class="reply-ctx"><div class="tx"><div class="rc1">{icon('reply-arrow')}<span>Replying to</span><b>@{handle}</b></div>
    <p class="rc2">{snippet}</p></div><span class="xb">{icon('close')}</span></div>
  """
    verb = "Reply" if reply else "Post"
    return f"""<footer class="composer c08">
  {ctx}{media}<div class="in">
    <div class="ta{' filled' if text else ''}">{text or ("&nbsp;" if blank else "What's on your mind?")}</div>
    <span class="emo">\U0001F642</span><span class="img">{icon('image')}</span>
    <span class="btn-acc post-btn{' ready' if ready else ''}">{verb}</span>
  </div>
  <div class="net">
    <div class="toggles"><span class="pt">Post to</span>{toggles}</div>
    <span class="hint"><kbd>⌘</kbd> + <kbd>Enter</kbd> to {verb.lower()}</span>
  </div>
</footer>"""


# ---------------------------------------------------------------- content
P_INES = dict(av=AV.format(0), name="Ines Okafor", nets=["bluesky"], handle="ines.okafor.example", time="12m ago",
              body="Finished the zine! 40 copies, risograph, two colours.\nSwapping them at the Saturday market if anyone wants one.",
              counts=(8, 14, 96), liked=True, photo=PH.format("zine"))
P_DEV = dict(av=AV.format(2), name="Dev Raman", nets=["mastodon"], handle="dev@social.example", time="26m ago",
             reshare="mira@art.example 9m ago",
             body="Wrote up how we cut our app's cold start in half. Mostly by deleting things.",
             link=("devraman.example", "Half the cold start, none of the magic",
                   "What we removed, what we measured, and the one cache we kept.", THUMB),
             counts=(3, 21, 140))
P_MARISOL = dict(av=AV.format(6), name="Marisol Vega", nets=["linkedin"], handle="marisol-vega-studio", time="41m ago",
                 body="Twelve years in, I finally took a sabbatical. Week one: I didn't open a single dashboard. Week two: I learned to make tortillas.",
                 counts=(12, 4, 230), photo=PH.format("tortillas"))
P_BOT = dict(av=AV.format(5), name="Pixel Bot", nets=["x"], handle="pixelbot_demo", time="1h ago",
             body="Today's tiny robot waters the plants. Tomorrow: he repots them.", counts=(2, 9, 61), photo=PH.format("robot"))
P_BEA = dict(av=AV.format(4), name="Bea Lindqvist", nets=["bluesky"], handle="bea.lindqvist.example", time="1h ago",
             body="New mix is up. Two hours of rainy-day jazz for anyone else working through the weekend.",
             counts=(5, 11, 88), photo=PH.format("vinyl"))
P_CAM = dict(av=AV.format(7), name="camerawork", nets=["mastodon"], handle="camerawork@photo.example", time="2h ago",
             body="Shot a whole roll at the harbour this morning. Developing tonight, fingers crossed.",
             counts=(4, 2, 57), photo=PH.format("harbour"))
P_MOCHI = dict(av=AV.format(1), name="Mochi the cat", nets=["x"], handle="mochi_naps_demo", time="3h ago",
               body="Day 412 of sitting on the keyboard. Productivity in this household remains at zero.",
               counts=(19, 40, 512), liked=True, photo=PH.format("cat"))
P_JUNO = dict(av=AV.format(4), name="Juno Park", nets=["x"], handle="junopark_demo", time="2h ago",
              body="Hot take: the best feature of any app is the off switch.", counts=(31, 12, 402))
P_TOMAS = dict(av=AV.format(2), name="Tomás Ruiz", nets=["bluesky"], handle="tomas.ruiz.example", time="2h ago",
               body="Thursday launch party is ON. Doors at 7, bring friends, bring zines.", counts=(9, 6, 74))
P_LEE = dict(av=AV.format(3), name="leafy", nets=["mastodon"], handle="leafy@plants.example", time="3h ago",
             body="Monstera put out a new leaf overnight. I am unreasonably proud.", counts=(6, 3, 120), liked=True)
P_PRIYA = dict(av=AV.format(6), name="Marisol Vega", nets=["linkedin"], handle="marisol-vega-studio", time="4h ago",
               body="Hiring a part-time illustrator for a community garden map. Small budget, big heart. DMs open.",
               counts=(14, 22, 96))
P_ME = dict(av=ME, name="Rosa Lin", nets=list(NETS_08), handle="", time="just now",
            body="Launch day! Mima is out for Mac: one feed for everyone I follow, one inbox for every conversation, no algorithm.",
            counts=(0, 0, 0))

# ---------------------------------------------------------------- Mima 0.8.0 views
# Matched to the v0.8.0 tag of mima-social/desktop, each piece against the tag
# itself (README, "Which release a picture matches").

def news_head_08(view="Timeline", saved=False, lists=True):
    """The News Wall's header (common/PageHeader.tsx, NewsWall.tsx): the title,
    then the controls in the app's order. They wrap under the title when the
    row does not fit, as in the app.

    - Account chips (Conversations/PlatformFilterToggles.tsx): All, then one
      per connected account in the app's order. An unselected chip's glyph is
      the solid mark in its platform glyph colour. No "+" chip: nothing is
      left to connect.
    - Timeline / Board (NewsWall/ViewToggle.tsx) and All / Saved
      (SavedFilterToggle.tsx): an icon and a label each; the current one sits
      on a lifted --card thumb (--shadow-chip).
    - Sort (FeedSortDropdown.tsx) and Lists (ListsPicker.tsx): the Button
      primitive's outline pill, 36px tall, with a chevron. Lists shows on the
      Timeline below 1280px, where the Lists rail has no room: lists=False
      for the wide window that has the rail.
    """
    views = "".join(f'<span class="{"on" if v == view else ""}">{icon(i)}{v}</span>'
                    for v, i in (("Timeline", "document"), ("Board", "grid")))
    show = f'<span class="{"" if saved else "on"}">All</span><span class="{"on" if saved else ""}">{icon("bookmark")}Saved</span>'
    picker = f'<span class="select">Lists{icon("chevron-down")}</span>' if lists and view == "Timeline" else ""
    return f"""<div class="head v08">
  <div class="ttl"><h2 class="type-h2">News Wall</h2></div>
  <div class="ctrls">
    <div class="pills">{chips_08()}</div>
    <div class="radio8">{views}</div>
    <span class="select">Newest{icon('chevron-down')}</span>
    <div class="radio8">{show}</div>
    {picker}
  </div>
</div>"""


def chips_08():
    return '<span class="pill on">All</span>' + "".join(
        f'<span class="pill"><span class="{n}">{icon("s-" + n)}</span></span>' for n in NETS_08)


# Which actions a post shows follows its account's connector (PostCard.tsx,
# the capabilities in electron/main/connectors): Reply on every network;
# Repost and Like only where the connector can boost and like (Bluesky,
# Mastodon, Substack; not the X and LinkedIn web connectors); Save and Share
# on every post.
BOOST_AND_LIKE = ("bluesky", "mastodon", "substack")
# Networks whose posts Mima can delete at v0.8.1 (connector canDelete; X and
# LinkedIn web connectors are false). A cross-post shows Delete only when every
# posted copy is on one of these (PostCard.tsx, useCopiesCanDelete.ts,
# electron/main/ipc/posts.ts checkEveryCopyDeletable, #2698).
DELETABLE = ("bluesky", "mastodon", "substack")


def glyph_08(net):
    # The name row's platform mark (common/Badge.tsx PlatformBadge iconOnly):
    # the line mark, its ink one cap-height tall. Substack's mark is full-bleed
    # on its grid, so its box is smaller than the outline marks'.
    return icon(net, "g sub" if net == "substack" else "g")


def post_08(av, name, nets, handle, time, body="", link=None, counts=(0, 0, 0), liked=False, reshare=None,
            photo=None, saved=False, video=None, progress=None, state=None, error=None, own=False, board=None, **_):
    """A post at v0.8.0 (NewsWall.tsx .timeline-card, PostCard.tsx, globals.css
    "TIMELINE CARDS"): one lifted card per post; under the header everything
    starts at the author's name; people's text keeps a 30.75rem measure;
    embeds are borderless --muted insets.

    link: (domain, title, description, image, compact). compact is the small
    cover layout LinkCardComponent picks for an image under 400px wide.
    video: a poster image for the post's own video (MediaVideo: the browser's
    video element with its controls).
    progress: your own post while the queue sends it. None, or
    (text, percent) for media/MediaUploadStatus.tsx; the card is dimmed and
    has no actions (PostCard.tsx isPending).
    state: "pending" is your own post while it sends with no media ("Posting…"
    in place of the actions, the card dimmed); "failed" is one a network
    refused: "Not sent", the reason, then Retry, Edit and Discard
    (NewsWall/UnsentPostActions.tsx).
    own: your own sent post, which adds Delete when every network it went to
    can delete (DELETABLE; at v0.8.1 none of its copies may be on X or LinkedIn).
    board: the Board's tile (NewsWall/BentoGrid.tsx): its label, "View post"
    or "View thread". The tile is a .board-card with that ghost button over a
    PostCard with compactHeader: the time sits beside the platform mark, the
    handle row is dropped, there is no gutter or measure, and the picture
    keeps its own shape (mediaLayout "masonry").
    """
    glyphs = "".join(glyph_08(n) for n in nets)
    meta = [] if len(nets) > 1 else [f"<span>@{handle}</span>", "<span>·</span>"]
    meta.append(f"<span>{time}</span>")
    rs = ""
    if reshare:
        who, when = reshare.split(" ", 1)
        rs = f'<div class="rsline">{icon("repeat")}<span>@{who}</span>{when}</div>'
    media = ""
    if photo:
        media = f'<div class="media"><img src="{photo}" alt=""></div>'
    if video:
        media = f'<div class="media"><video controls playsinline poster="{video}"></video></div>'
    card = ""
    if link:
        dom, ttl, desc, img, compact = link
        cover = f'<div class="cover"><img src="{img}" alt=""></div>' if img else ""
        card = (f'<div class="embed{" compact" if compact else ""}">{cover}<div class="tx"><p class="dom">{dom}</p>'
                f'<h4 class="ttl">{ttl}</h4><p class="desc">{desc}</p></div></div>')
    if progress:
        text, pct = progress
        bar = f'<span class="prog"><i style="width:{pct}%"></i></span>' if pct is not None else ""
        actions = f'<div class="actions"><span class="pend"><span class="up">{text}{bar}</span></span></div>'
    elif state == "pending":
        actions = '<div class="actions"><span class="pend">Posting…</span></div>'
    elif state == "failed":
        actions = f"""<div class="unsent">
    <div class="st">{icon('danger')}<b>Not sent</b><span class="err">· {error}</span></div>
    <div class="btns"><span class="btn-out">{icon('reload-right')}Retry</span><span class="btn-out">{icon('edit')}Edit</span><span class="btn-out">{icon('delete')}Discard</span></div>
  </div>"""
    else:
        c, r, l = counts
        acts = [f"<span>{icon('comments')}<b>{c}</b></span>"]
        if nets[0] in BOOST_AND_LIKE:
            acts.append(f"<span>{icon('repeat')}<b>{r}</b></span>")
            acts.append(f"<span class=\"{'liked' if liked else ''}\">{icon('heart-filled' if liked else 'heart')}<b>{l}</b></span>")
        acts.append(f"<span class=\"saved\">{icon('bookmark-filled')}</span>" if saved else f"<span>{icon('bookmark')}</span>")
        acts.append(f"<span>{icon('share')}</span>")
        if own and all(n in DELETABLE for n in nets):
            acts.append(f"<span>{icon('delete')}</span>")
        actions = f'<div class="actions">{"".join(acts)}</div>'
    dim = " pending" if progress or state == "pending" else ""
    if board:
        head = (f'<div class="who"><div class="name-row"><span>{name}</span><span class="glyphs">{glyphs}</span>'
                f'<span class="when">{time}</span></div>{rs}</div>')
    else:
        head = (f'<div class="who"><div class="name-row"><span>{name}</span><span class="glyphs">{glyphs}</span></div>'
                f'<div class="meta">{"".join(meta)}</div>{rs}</div>')
    article = f"""<article class="post{dim}">
  <div class="hd"><img class="av" src="{av}" alt="">
    {head}
  </div>
  <p class="body">{body}</p>{media}{card}
  {actions}
</article>"""
    if board:
        return f'<div class="bcard"><div class="vt"><span class="btn-ghost">{icon("comments")}{board}</span></div>{article}</div>'
    return f'<div class="tcard">{article}</div>'


def feed_08(posts, **kw):
    return '<div class="feed">' + "".join(post_08(**p, **kw) for p in posts) + "</div>"


# P_DEV's link card has a 264px cover, so the app draws it compact.
P_DEV_08 = dict(P_DEV, link=(*P_DEV["link"], True))

# The header's way into Settings > Connectors (common/ConnectAgentButton.tsx, state none).
agent_button = page("News Wall", news_head_08("Timeline") + "\n" + feed_08([P_INES]), v08=True)

# The News Wall's sort menu, open (FeedSortDropdown.tsx, ui/Select.tsx): the
# four FEED_SORT_OPTIONS of utils/feed-sort.ts, in the app's order.
SORT_MENU = f"""<div class="menu">
  <div class="it on">{icon('check')}Newest</div>
  <div class="it hl">Most active</div>
  <div class="it">Least active</div>
  <div class="it">Recent interaction</div>
</div>"""
sort_head = news_head_08("Timeline").replace(f'<span class="select">Newest{icon("chevron-down")}</span>',
                                             f'<span class="sel-wrap"><span class="select">Newest{icon("chevron-down")}</span>{SORT_MENU}</span>')
assert SORT_MENU in sort_head
sort_menu = page("News Wall", sort_head + "\n" + feed_08([P_INES, P_DEV_08]), v08=True)


# Settings > Connectors (Settings/McpPanel.tsx; prompts from mcp-snippets.ts
# with the stories' stdio command).
STDIO = "/Applications/Mima.app/Contents/MacOS/Mima"
CLAUDE_CODE_PROMPT = f"""Add Mima as an MCP server for all my projects by running this command:

claude mcp add --scope user mima -- '{STDIO}' '--mcp-stdio'

Mima is a read-only server for my social media posts and messages."""
GENERIC_PROMPT = f"""Add this local MCP server (stdio transport) to your settings:

Name: mima
Command: {STDIO}
Arguments: ["--mcp-stdio"]

Mima is a read-only server for my social media posts and messages."""


def app_card(logo, title, desc, footer, prompt=None, connected=False, feedback=None):
    ok = f'<span class="ok">{icon("check")}</span>' if connected else ""
    body = f'<div class="well"><pre>{prompt}</pre></div>' if prompt else ""
    if feedback:
        body = f'<p class="fb">{feedback}</p>'  # OneClickCard's feedback line (type-ui, success text)
    return f"""<div class="app-card">
  <div class="ah"><span class="logo">{icon(logo)}{ok}</span>
    <div><h4>{title}</h4><p>{desc}</p></div></div>
  <div class="ab">{body}</div>
  <div class="af">{footer}</div>
</div>"""


# Settings/SettingsModal.tsx TABS at v0.8.0. The row is wider than the dialog,
# so it runs off the right edge, as in the app (it scrolls there).
SETTINGS_TABS_08 = ("General", "Notifications", "Accounts", "AI", "Your Data", "Filters", "Connectors", "Advanced")


def settings_tabs(on):
    return '<div class="tabs">' + "".join(f'<span class="{"on" if t == on else ""}">{t}</span>' for t in SETTINGS_TABS_08) + "</div>"


def connectors_dialog(claude="connected"):
    """Settings > Connectors. claude is the Claude Desktop card's state:
    "off" (server off, not set up), "connecting", "done" (just connected, with
    the panel's feedback line) or "connected"."""
    on = claude in ("done", "connected")
    status = "Running on port 47821" if on else "Off"
    if claude == "off":
        footer, feedback = '<span class="btn-lg b-acc" data-anim="connect-claude">Connect to Claude Desktop</span>', None
    elif claude == "connecting":
        footer, feedback = '<span class="btn-lg b-acc disabled">Connecting...</span>', None
    else:
        footer = '<span class="btn-lg b-destr">Disconnect</span>'
        feedback = "Done. Quit and reopen Claude Desktop to finish." if claude == "done" else None
    # A prompt only works while the server is on (McpPanel promptLabel).
    copy = "Copy prompt" if on else "Turn on and copy prompt"
    return f"""<div class="settings s08">
  <div class="sh"><h2 class="ttl">Settings</h2><span data-anim="close-settings">{icon('close', 'x')}</span></div>
  {settings_tabs("Connectors")}
  <div class="sbody mcp">
    <section>
      <h3 class="type-title">Connect AI apps</h3>
      <p class="lead">Let your AI apps search and read your messages, conversations and posts in Mima. They can only read: they can never post, send or change anything.</p>
      <div class="srv"><div class="tx"><div class="lb">Local MCP server</div><div class="st">{status}</div></div>
        <span class="switch{'' if on else ' off'}"><i></i></span></div>
      <div class="apps">
        {app_card("claude", "Claude Desktop", "Use Mima in the Claude desktop app.", footer, connected=on, feedback=feedback)}
        {app_card("openai", "ChatGPT (Codex)", "Use Mima in Codex in the ChatGPT app.",
                  '<span class="btn-lg b-acc">Connect to ChatGPT</span>')}
        {app_card("claude", "Claude Code", "Paste this prompt into Claude Code.",
                  f'<span class="btn-lg b-sec">{copy}</span>', prompt=CLAUDE_CODE_PROMPT)}
        {app_card("link", "Other AI apps", "Paste this into any app that supports MCP, or into its chat.",
                  f'<span class="btn-lg b-sec">{copy}</span>', prompt=GENERIC_PROMPT)}
      </div>
    </section>
    <section><span class="btn-lg b-ghost">Advanced setup{icon('chevron-down')}</span></section>
  </div>
</div>"""


def card_only(title, dialog):
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{title} (Mima dummy view)</title>'
            f'<link rel="stylesheet" href="app.css"></head>\n<body class="card-only v08">{dialog}</body></html>')


connectors_card = card_only("Settings: Connectors", connectors_dialog())


# The Timeline's Lists rail (NewsWall/ListsSidebar.tsx, lists-display.ts): shown
# at 1280px and wider, where the header has no Lists dropdown. Lists are
# single-platform, so the selected Bluesky list shows only Bluesky posts.
# Groups follow the app's platform order.
def list_row(name, people=None, on=False, new=False):
    count = f'<span class="ct">{people} people</span>' if people else ""
    dot = '<span class="dot"></span>' if new and not on else ""
    return f'<li class="{"on" if on else ""}"><span class="nm">{name}</span>{count}{dot}</li>'


def list_group(net, label, rows):
    return f"""<section><h4><span class="{net}-c">{icon("s-" + net, "g")}</span><span>{label}</span></h4>
    <ul>{''.join(rows)}</ul></section>"""


LISTS_RAIL = f"""<nav class="lists">
  <h3>Lists</h3>
  <ul>{list_row("All posts")}</ul>
  {list_group("bluesky", "Bluesky", [list_row("Zine makers", 12, on=True), list_row("Local friends", 8), list_row("Design folks", 23)])}
  {list_group("mastodon", "Mastodon", [list_row("Photographers", 9, new=True), list_row("Plant people", 15)])}
</nav>"""
LIST_POSTS = (dict(P_TOMAS, time="8m ago"), dict(P_INES, photo=None), P_BEA)
lists_rail = page("News Wall", news_head_08("Timeline", lists=False) + '\n<div class="tl-grid"><div></div>' +
                  feed_08(LIST_POSTS) + LISTS_RAIL + "</div>", v08=True)


# ---------------------------------------------------------------- AI agent chat (site: MCP feature)
# Not a Mima view: a made-up, unbranded chat window standing in for whichever
# AI app the person connected to Mima's MCP server. It must not look like, or
# name, any real assistant (no Claude, ChatGPT or other product mark), and the
# assistant only reads: Mima's server cannot post or reply.
#
# The assistant answers in plain Markdown text (a sentence, a table, bullets),
# the way agents do: no avatars, icons, chips or cards. Mima does not ship MCP
# Apps (rich answers drawn by the server) at v0.7.0, so never draw one here.
# The question is one the v0.7.0 tools can answer (list_accounts, then
# get_author_posts with since: "7d", which returns likes, reposts and replies).
#
# Styles are in agent-chat.css. The page shows the finished answer;
# window.mimaFrame(ms) redraws it for any moment of the `agent-chat` scene
# (scenes.py). Keep AGENT_END_MS in step with that scene's length.
AGENT_QUESTION = "Over the last week, which of my posts have done the best on each network?"
AGENT_STATUS = "Checking your accounts"
AGENT_PLAN = "I’ll get your accounts and last week’s posts from Mima, then rank them for each network."
AGENT_INTRO = "Your best post on each network in the last seven days, by likes + reposts + replies:"
# Rosa Lin's (P_ME) invented posts: (network, top post, day, likes, reposts, replies).
# The phone render drops the day and the plan sentence so the answer fits.
# Five networks since Mima 0.8.0, in the app's alphabetical order.
AGENT_TOP = [
    ("Bluesky", "The garden map is live", "Tue", 48, 11, 6),
    ("LinkedIn", "A year of mapping: what I learned", "Fri", 27, 3, 8),
    ("Mastodon", "Compost bin photos", "Sat", 19, 14, 5),
    ("Substack", "Seed library notes", "Thu", 24, 6, 7),
    ("X", "Seed swap this Sunday", "Wed", 31, 9, 4),
]
# The title bar says "Example: made-up posts" on every render, so the picture
# always says its content is illustrative, wherever the site puts it. The phone
# render keeps only the first word, for room.
# (bold lead, the rest)
# One note, so the five-row table and the note still fit the 780 x 600 window.
AGENT_NOTES = [
    ("Pattern:", "posts with photos did best on three of the five networks."),
]


def top_row(net, title, day, likes, reposts, replies):
    cell = "<td><span data-stream>{}</span></td>".format
    post = f'<td><span data-stream>{title}</span><span class="day" data-stream> ({day})</span></td>'
    return f"<tr data-row>{cell(net)}{post}{cell(likes)}{cell(reposts)}{cell(replies)}</tr>"


def chat_page(question, status, plan, answer, label):
    """The chat window: one question, the status, plan and "Used Mima" lines, and the answer's HTML."""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>AI agent chat (generic dummy view, not a real product)</title>
<link rel="stylesheet" href="agent-chat.css">
</head>
<body>
<header class="bar"><div class="dots"><span></span><span></span><span></span></div><span class="name">AI assistant</span><span class="example">Example<span class="more">: {label}</span></span></header>
<main>
  <div class="col">
    <p class="ask" id="ask">{question}</p>
    <p class="status" id="status">{status}<span id="dotdot">…</span></p>
    <p class="plan" id="plan"><span data-stream>{plan}</span></p>
    <p class="used" id="used">Used Mima <span class="chev">›</span></p>
    <div class="answer" id="answer">
      {answer}
    </div>
  </div>
</main>
<footer class="composer"><div class="box"><span class="field"><span id="typed"></span><span class="caret" id="caret" hidden></span><span class="ph" id="ph">Type a message</span></span><span class="send">Send</span></div></footer>
<script>
// The frame at `ms` into the agent-chat scene, as a pure function of ms: the
// question types into the box and is sent, a status line shows, the assistant
// says what it will do, "Used Mima" appears, then the answer streams.
// Streamed text keeps its place: the part not yet shown is there but hidden, so
// the layout never moves and the last frame is the still.
(function () {{
  var Q = {question!r};
  var TYPE_AT = 600, PER_CHAR = 38, SENT_AT = TYPE_AT + Q.length * PER_CHAR + 400;
  var STATUS_AT = SENT_AT + 300, PLAN_AT = STATUS_AT + 900, PER_STREAM = 9, GAP = 110;
  var $ = function (id) {{ return document.getElementById(id); }};
  var show = function (el, on) {{ el.style.visibility = on ? "visible" : "hidden"; }};
  var streams = Array.prototype.map.call(document.querySelectorAll("[data-stream]"), function (el) {{
    var rest = document.createElement("span"), text = el.textContent;
    rest.style.visibility = "hidden";
    el.textContent = "";
    var shown = el.appendChild(document.createTextNode(text));
    el.appendChild(rest);
    return {{ shown: shown, rest: rest, text: text, row: el.closest("[data-row]"), plan: !!el.closest("#plan") }};
  }});
  var planLen = streams[0].text.length;
  var USED_AT = PLAN_AT + planLen * PER_STREAM + 800, ANSWER_AT = USED_AT + 600;
  // When each stream starts. A table row or bullet shows when its first text does.
  var at = ANSWER_AT, rowAt = [];
  streams.forEach(function (s, i) {{
    if (s.plan) {{ s.at = PLAN_AT; return; }}
    var first = !s.row || s.row !== (streams[i - 1] || {{}}).row;
    if (first && i > 1) at += GAP;
    s.at = at;
    if (first && s.row) rowAt.push([s.row, at]);
    at += s.text.length * PER_STREAM;
  }});
  window.mimaEnd = at; // when the last character lands; the scene should hold after it
  window.mimaFrame = function (ms) {{
    var n = Math.max(0, Math.min(Q.length, Math.floor((ms - TYPE_AT) / PER_CHAR)));
    var sent = ms >= SENT_AT;
    $("typed").textContent = sent ? "" : Q.slice(0, n);
    $("ph").hidden = !sent && n > 0;
    $("caret").hidden = sent || ms < TYPE_AT - 300 || Math.floor(ms / 500) % 2 === 1 && n >= Q.length;
    show($("ask"), sent);
    show($("status"), ms >= STATUS_AT);
    // The dots count up while the assistant works, then rest as an ellipsis.
    $("dotdot").textContent = ms >= USED_AT ? "…" : "...".slice(0, 1 + Math.floor(Math.max(0, ms - STATUS_AT) / 320) % 3);
    show($("used"), ms >= USED_AT);
    rowAt.forEach(function (r) {{ show(r[0], ms >= r[1]); }});
    streams.forEach(function (s) {{
      var k = Math.max(0, Math.min(s.text.length, Math.floor((ms - s.at) / PER_STREAM)));
      s.shown.data = s.text.slice(0, k);
      s.rest.textContent = s.text.slice(k);
    }});
  }};
}})();
</script>
</body>
</html>
"""


def bullets(notes):
    return "<ul>" + "".join(f"<li data-row><b data-stream>{lead}</b> <span data-stream>{rest}</span></li>"
                            for lead, rest in notes) + "</ul>"


AGENT_ANSWER = f"""<p><span data-stream>{AGENT_INTRO}</span></p>
      <table>
        <colgroup><col class="c-net"><col><col class="c-n"><col class="c-n c-r"><col class="c-n"></colgroup>
        <thead><tr data-row>{"".join(f"<th><span data-stream>{h}</span></th>" for h in ("Network", "Top post", "Likes", "Reposts", "Replies"))}</tr></thead>
        <tbody>
          {"".join(top_row(*r) for r in AGENT_TOP)}
        </tbody>
      </table>
      {bullets(AGENT_NOTES)}"""
agent_chat = chat_page(AGENT_QUESTION, AGENT_STATUS, AGENT_PLAN, AGENT_ANSWER, "made-up posts")

# The hero tour's fourth tab, "Connect to your AI Assistant": the same window
# with a question about people. v0.7.0 can answer it with list_conversations,
# which returns each conversation's network, people, unread count, reminder and
# last message, and says whether that message is yours.
# The answer agrees with the Conversations picture (ROWS above): only Tomás
# Ruiz, Ines Okafor and camerawork have the last word there, and Marisol Vega has a reminder.
PEOPLE_QUESTION = "Who’s waiting on a reply from me?"
PEOPLE_STATUS = "Checking your conversations"
PEOPLE_PLAN = "I’ll look in Mima for conversations where the last message isn’t yours."
PEOPLE_INTRO = "Three people are waiting on a reply from you:"
PEOPLE_WAITING = [
    ("Tomás Ruiz", "on Bluesky, 7 minutes ago: asked if you’re coming Thursday and saved you a seat. "
                   "Two messages are unread."),
    ("Ines Okafor", "on Substack, 1 hour ago: saved you a zine and hopes to see you at the market."),
    ("camerawork", "on Mastodon, 4 hours ago: is sending you the scans tonight."),
]
PEOPLE_OUTRO = ("In your other conversations, the last message is yours. You set a reminder on your chat with "
                "Marisol Vega on LinkedIn.")
agent_people = chat_page(
    PEOPLE_QUESTION, PEOPLE_STATUS, PEOPLE_PLAN,
    f"""<p><span data-stream>{PEOPLE_INTRO}</span></p>
      {bullets(PEOPLE_WAITING)}
      <p class="outro"><span data-stream>{PEOPLE_OUTRO}</span></p>""",
    "made-up people")


# Views for app-shots/animate.py scenes (see scenes.py): the News Wall with the
# header button in each state, and Settings > Connectors over it.
NEWS_08_BODY = news_head_08("Timeline") + "\n" + feed_08(LIST_POSTS)
ANIM_VIEWS = {
    "anim-news": page("News Wall", NEWS_08_BODY, v08=True),
    "anim-news-connected": page("News Wall", NEWS_08_BODY, v08=True, agent="connected"),
    **{f"anim-connectors-{s}": page("News Wall", NEWS_08_BODY + f'<div class="scrim">{connectors_dialog(s)}</div>',
                                    v08=True, agent="connected" if s == "done" else "none")
       for s in ("off", "connecting", "done")},
}

# ---------------------------------------------------------------- Guides views
# Onboarding step 1, "connect a network", as a new person first sees it at
# v0.8.0: Onboarding/GettingStartedModal.tsx (heading, intro, footer, four
# progress dots) around Accounts/ConnectAccountForm.tsx in 'full' mode. The
# tiles follow the app's platform order (utils/connectable-platforms.ts
# CONNECT_TILE_PLATFORMS); the "Coming soon" X (OAuth) tile follows X's own.
# Substack has a tile from this release (electron/shared/platform-release.ts:
# SUBSTACK_RELEASED is true). Each mark is the line mark, 20px, on a 40px
# circle in the platform's fill (PlatformIcon size="1.25rem", platform-*-bg).
# The trimmed wordmark artboard is 94 of the full 108 units wide.

def net_tile(net, name, sub, beta=False, soon=False):
    badge = '<span class="wbeta">Beta</span>' if beta else ""
    return (f'<div class="net{" soon" if soon else ""}"><span class="mark {net}">{icon(net)}</span>'
            f'<div><b>{name}{badge}</b><small>{sub}</small></div></div>')


ONBOARD_NETWORKS = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Onboarding: connect a network (Mima dummy view)</title><link rel="stylesheet" href="app.css"></head>
<body class="card-only v08"><div class="onb">
  <h2>Welcome to <span class="wm"><svg viewBox="0 0 94 52" fill="currentColor" aria-label="Mima"><path d="{WORDMARK}"/></svg><span class="slot"><i></i><span class="beta">beta</span></span></span></h2>
  <p class="desc">Mima collects all your social feeds and friends in one calm place where you can read, reply, message, and share. The more accounts you connect, the better Mima gets. Connect a few below to get started.</p>
  <div class="region"><div class="nets">
    {net_tile("bluesky", "Bluesky", "Sign in with your browser")}
    {net_tile("linkedin", "LinkedIn (Web Connector)", "Log in with your browser", beta=True)}
    {net_tile("mastodon", "Mastodon", "Connect with your instance")}
    {net_tile("substack", "Substack (Web Connector)", "Log in with your browser", beta=True)}
    {net_tile("x", "X (Web Connector)", "Log in to X in Mima", beta=True)}
    {net_tile("x", "X (OAuth)", "Coming soon", soon=True)}
  </div></div>
  <div class="foot">
    <div class="navslot">
      <p class="req">Don't see your network?<span>{icon("plus")}Request a platform</span></p>
      <p class="hint">Connect at least one account to continue</p>
      <div class="cont">Continue</div>
    </div>
    <div class="dots"><span class="on"></span><span></span><span></span><span></span></div>
  </div>
</div></body></html>"""

# The News Wall Timeline for Guides: the `anim-news` page under its own name.
NEWS_WALL = ANIM_VIEWS["anim-news"]

# The News Wall with Saved on (SavedFilterToggle.tsx): the Saved segment
# checked (--card, --foreground, --shadow-chip), and only saved posts, each
# with its bookmark filled (PostCard.tsx: Bookmark Filled,
# action-btn-bookmark-active). Saved lists by date saved, newest save first
# (ipc/posts.ts), so the posts' own ages need not run in order.
# Three people with three different avatars: Dev Raman shares a2 with Tomás.
NEWS_WALL_SAVED = page("News Wall", news_head_08("Timeline", saved=True) + "\n" + feed_08((P_TOMAS, P_LEE, P_BEA), saved=True), v08=True)


# ---------------------------------------------------------------- Guides views: Conversations and Settings
# Conversations (Conversations/ConversationsView.tsx): the shared PageHeader
# with the account chips (PlatformFilterToggles.tsx; no "+", nothing is left
# to connect), then All / Public / Private (VisibilityFilter.tsx) and
# All / Unread (ReadStatusToggle.tsx). The list is one lifted card. A row
# (ConversationListItem.tsx) ends with Pin conversation and Set reminder, then
# the unread count (ui/CountBadge.tsx). Pin stays on a pinned row; otherwise
# both buttons show only while the pointer is on the row, so one row is drawn
# hovered. The avatar shows the other people, never you (AvatarCluster.tsx).
# Mima's own conversation (SystemConversationListItem.tsx, MimaAvatar.tsx) has
# no network or visibility badge; its preview is the bundled welcome's title.
# The view keeps its name, conversations-07: guides link to the picture.
MIMA_MARK = ('<svg viewBox="0 0 262 189" fill="none" aria-hidden="true"><path d="M3.01758 36.5533C113.893 61.0258 139.836 162.633 '
             '108.399 174.083C67.8228 188.862 20.4979 20.4917 96.0396 14.1447C150.822 9.54191 175.95 117.698 175.95 117.698C175.95 '
             '117.698 181.943 27.9814 222.897 37.1569C263.851 46.3324 240.253 149.073 240.253 149.073" stroke="#fff" stroke-width="28"/></svg>')


def conv_head_08():
    return f"""<div class="head v08">
  <div class="ttl"><h1 class="type-h2">Conversations</h1></div>
  <div class="ctrls">
    <div class="pills">{chips_08()}</div>
    <div class="seg slim"><span class="on">All</span><span>Public</span><span>Private</span></div>
    <div class="seg slim"><span class="on">All</span><span>Unread</span></div>
  </div>
</div>"""


SPARKLE = '<svg class="sparkle" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M9.3005 9.3005L12 3.5538L14.6995 9.3005L20.4462 12L14.6995 14.6996L12 20.4463L9.3005 14.6996L3.5537 12Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def cluster(avs):
    # common/AvatarCluster.tsx, md: one person is a 40px avatar; two are 28px
    # avatars side by side, the second tucked 30% under the first.
    if len(avs) == 1:
        return f'<img class="av" src="{avs[0]}" alt="">'
    return '<span class="clu">' + "".join(f'<img src="{a}" alt="">' for a in avs) + "</span>"


def row_08(name, time, preview, av=None, net=None, vis=None, you=False, pinned=False, unread=0, reminder=False, hover=False, mima=False, ai=False):
    """A Conversations row (ConversationListItem.tsx). av: one avatar, or a
    list for a conversation with two other people. ai: the preview is the AI
    summary, which the row shows in place of the latest message for a busy
    conversation: the sparkle (ui/AiSparkle.tsx AiTextMarker), then the text
    in the AI face, in the row's --muted-foreground."""
    who = f'<span class="mima-av">{MIMA_MARK}</span>' if mima else cluster(av if isinstance(av, (list, tuple)) else [av])
    rem = icon("reminder", "rem") if reminder else ""
    badges = "" if mima else f'{glyph_08(net)}<span class="vis">({vis})</span>'
    pv = f'{SPARKLE}<span class="sys">{preview}</span>' if ai else (f"<b>You: </b>{preview}" if you else preview)
    cls = " ".join(c for c, on in (("pinned", pinned), ("unread", unread and not pinned), ("hover", hover)) if on)
    count = f'<span class="count">{unread}</span>' if unread else ""
    return f"""<li class="row {cls}">{who}
  <div class="tx"><div class="l1">{rem}<span class="nm">{name}</span><span class="grp07">{badges}<span class="t">{time}</span></span></div>
  <div class="l2">{pv}</div></div>
  <div class="end"><span class="acts"><span class="act pin-b">{icon("pin")}</span><span class="act rem-b">{icon("reminder")}</span></span>{count}</div>
</li>"""


# Order as the app sorts it: pinned first, then by last activity. Ines's row is
# a public reply to your Substack Note (substack-web-connector: replies and
# mentions come into Conversations).
def rows_08(hover=True, tomas=1):
    return [
        row_08("Juno Park", "23h ago", "Ship it!", AV.format(4), "x", "private", you=True, pinned=True),
        row_08("Tomás Ruiz", "7m ago", "Are you coming Thursday? I saved you a seat", AV.format(2), "bluesky", "private", unread=tomas),
        row_08("Marisol Vega", "29m ago", "Let's pick this up after my sabbatical!", AV.format(6), "linkedin", "private", you=True, reminder=True),
        row_08("Ines Okafor", "1h ago", "Saved you a zine. Come find me at the market!", AV.format(0), "substack", "public", unread=1),
        row_08("Mochi the cat", "3h ago", "I'm stealing your avatar idea", AV.format(1), "x", "private", you=True, hover=hover),
        row_08("camerawork", "4h ago", "Sending you the scans tonight", AV.format(7), "mastodon", "private"),
        row_08("Pixel Bot", "5h ago", "more robots please", AV.format(5), "bluesky", "public", you=True),
        row_08("Mima", "2d ago", "Hello from Mima!", mima=True),
    ]


def conv_list(rows):
    return '<ul class="rows lifted">' + "".join(rows) + "</ul>"


ROWS_08 = rows_08()
# The composer is on Conversations too (App.tsx). The title bar's badge counts
# unread conversations: two here.
conversations_07 = page("Conversations", conv_head_08() + "\n" + conv_list(ROWS_08), badge=2)

# Settings as Mima > Settings… opens it: the General tab
# (Settings/SettingsModal.tsx, Settings/PreferencesPanel.tsx). Appearance
# follows the system until you choose (contexts/ThemeContext.tsx), and the
# accent is Ube. Each swatch is that theme's --a-500 (styles/globals.css).
ACCENTS = (("Ube", "Purple (brand default)", "#9b6fc4"), ("Matcha", "Green", "#72A880"),
           ("Soda", "Blue", "#3d7eb8"), ("Persimmon", "Orange", "#fd5a35"))


def accent_card(name, desc, colour, on=False):
    tick = f'<span class="tick">{icon("check")}</span>' if on else ""
    return (f'<div class="accent{" on" if on else ""}"><span class="sw" style="background:{colour}"></span>'
            f'<div class="tx"><b>{name}</b><small>{desc}</small></div>{tick}</div>')


settings_general = card_only("Settings: General", f"""<div class="settings gen s08">
  <div class="sh"><h2 class="ttl">Settings</h2>{icon('close', 'x')}</div>
  {settings_tabs("General")}
  <div class="sbody">
    <section><h3>Appearance</h3>
      <div class="modes"><span>Light</span><span>Dark</span><span class="on">System</span></div></section>
    <section><h3>Accent color</h3>
      <div class="accents">{''.join(accent_card(*a, on=(a[0] == "Ube")) for a in ACCENTS)}</div></section>
    <section><h3>Version</h3>
      <div class="ver"><p>Your version: Mima v0.8.1</p><span class="btn-sm">Check for updates</span></div></section>
  </div>
</div>""")


# ---------------------------------------------------------------- Learn views new in Mima 0.8.0
# Substack on the News Wall (electron/main/connectors/web/substack-parsers.ts,
# PostCard.tsx LinkCardComponent). A Note is a post like any other. An article
# has no text of its own: its link card is the post, with the cover as a
# banner, the publication's domain, the title, and one description line pair:
# the article's opening text when Substack sends it, else its subtitle. The
# app draws no separate subtitle line. Substack's connector can reply, restack
# (Mima's Repost button) and like, so both posts show all five actions.
# "Fewer Moving Parts" is an invented publication on a reserved domain.
P_NOTE = dict(av=AV.format(4), name="Bea Lindqvist", nets=["substack"], handle="bealindqvist_demo", time="18m ago",
              body="Three crates into the record fair and I found the pressing I have hunted for six years. Full story in Sunday's letter.",
              counts=(4, 7, 52))
P_ARTICLE = dict(av=AV.format(2), name="Dev Raman", nets=["substack"], handle="devraman_demo", time="2h ago",
                 link=("fewermovingparts.example", "Half the cold start, none of the magic",
                       "Last spring our app took four seconds to open. This is the story of the eleven things we deleted "
                       "to get it under two, the two we measured wrong, and the one cache we put back.",
                       PH.format("harbour"), False),
                 counts=(12, 9, 87), liked=True)
substack_wall = page("News Wall", news_head_08("Timeline") + "\n" + feed_08((P_NOTE, P_ARTICLE)), v08=True)


# Settings > Notifications (Settings/NotificationsPanel.tsx, new in 0.8.0;
# ui/Toggle.tsx, ui/Checkbox.tsx, ui/RadioGroup.tsx). "Show unread
# conversations count" is on by default; "Alert me about new activity" is
# drawn on, which enables the grid and the options under it. A network is on
# for both kinds until you change it, so every box is ticked. Sound and Dock
# bounce are off and "Who it's from" is chosen: the defaults
# (electron/shared/notification-prefs.ts). The app lists the grid's networks
# in the order the accounts were stored, not sorted; they are drawn here in
# the order every other row of networks uses.
def toggle_row(label, desc="", on=False):
    d = f'<div class="d">{desc}</div>' if desc else ""
    return (f'<div class="trow"><div class="tx"><div class="lb">{label}</div>{d}</div>'
            f'<span class="switch{"" if on else " off"}"><i></i></span></div>')


CHECK_ON = f'<span class="cbx on">{icon("check")}</span>'
NET_NAMES = {"bluesky": "Bluesky", "linkedin": "LinkedIn", "mastodon": "Mastodon", "substack": "Substack", "x": "X"}
MATRIX = f"""<table class="matrix">
        <caption>Alert me about</caption>
        <thead><tr><th scope="col" class="nw">Network</th>
          <th scope="col"><div><span>Direct messages</span>{CHECK_ON}</div></th>
          <th scope="col"><div><span>Mentions and replies</span>{CHECK_ON}</div></th></tr></thead>
        <tbody>{''.join(f'<tr><th scope="row"><span>{CHECK_ON}<span>{NET_NAMES[n]}</span></span></th><td>{CHECK_ON}</td><td>{CHECK_ON}</td></tr>' for n in NETS_08)}</tbody>
      </table>"""


def radio(label, on=False):
    return f'<div class="radio{" on" if on else ""}"><span class="rb"><i></i></span><span>{label}</span></div>'


notifications_card = card_only("Settings: Notifications", f"""<div class="settings s08 notif">
  <div class="sh"><h2 class="ttl">Settings</h2>{icon('close', 'x')}</div>
  {settings_tabs("Notifications")}
  <div class="sbody">
    <section><h3 class="type-title">App icon</h3>
      {toggle_row("Show unread conversations count", "A number on the app icon for conversations you haven't read yet.", on=True)}</section>
    <section><h3 class="type-title">Alerts</h3>
      {toggle_row("Alert me about new activity", "A banner when a new message or reply arrives while Mima is running. Never for older messages Mima catches up on.", on=True)}
      <div class="opts">
      {MATRIX}
      {toggle_row("Play a sound")}
      {toggle_row("Bounce the Dock icon", "Once per alert.")}
      </div>
      <div class="rgroup"><div class="lg">What alerts show</div>
        {radio("Who it's from and the message")}{radio("Who it's from", on=True)}{radio('Only "New message", "New reply" or "New mention"')}
      </div></section>
  </div>
</div>""")


# Video (new in 0.8.0). In the composer an attached video is a tile above the
# text box (Omnibox/MediaAttachmentStrip.tsx, media/VideoTile.tsx): the clip's
# early frame, a play glyph, its length and size once read ("0:42 · 12 MB",
# utils/media-limits.ts describeVideoTile), the file name, and Remove.
VIDEO_TEXT = "The watering robot finished its first full lap of the garden."
VIDEO_TILE = f"""<div class="strip"><div class="mtile"><img src="{PH.format('robot')}" alt="">
    <span class="play">{icon('play-circle')}</span><span class="cap">0:42 · 12 MB</span>
    <span class="rm">{icon('close')}</span><span class="nm">robot-lap.mp4</span></div></div>
  """
video_compose = page("News Wall", NEWS_08_BODY, v08=True, composer=composer_08(VIDEO_TEXT, media=VIDEO_TILE))

# Your own post while the queue sends its video (PostCard.tsx isPending,
# media/MediaUploadStatus.tsx, electron/shared/media-progress.ts): the card is
# dimmed and, in place of the actions, reads "Processing video… 40%" beside a
# progress bar (ui/Progress.tsx). The percentage is Bluesky's: it reports how
# far its processing is. One card carries a mark per network it goes to.
P_VIDEO = dict(av=ME, name="Rosa Lin", nets=["bluesky", "mastodon", "substack"], handle="", time="just now",
               body=VIDEO_TEXT, video=PH.format("robot"), progress=("Processing video… 40%", 40))
video_post = page("News Wall", news_head_08("Timeline") + "\n" + feed_08((P_VIDEO, dict(P_INES, photo=None))), v08=True)


# ---------------------------------------------------------------- Landing page views at 0.8.0
# The hero tour (board, compose, conversations), the "Catch up" scroller (feed,
# timeline-strip) and the AI section (summary-card), then thread and summary.
# All use the shell above. README, "How the site uses the images", says what
# on the page depends on each picture's layout.

# The Board (NewsWall/BentoGrid.tsx): equal columns at least 20rem wide, 16px
# apart, each tile a lifted card. A 960px window has room for two; the hero
# pictures are drawn as a 1104px window (the "wide" class), which has three,
# each wide enough for a post's five action buttons.
# Every network is in view: Bluesky, Substack, LinkedIn, Mastodon, X.
P_NOTE_BOARD = dict(av=AV.format(4), name="Bea Lindqvist", nets=["substack"], handle="bealindqvist_demo", time="18m ago",
                    body="Three crates into the record fair and I found the pressing I have hunted for six years. Full story in Sunday's letter.",
                    counts=(4, 7, 52))


def tile_08(p, label="View post"):
    return post_08(**p, board=label)


BOARD_08 = news_head_08("Board") + f"""
<div class="board8">
  <div class="col">{tile_08(P_INES, "View thread")}{tile_08(P_TOMAS)}</div>
  <div class="col">{tile_08(P_NOTE_BOARD)}{tile_08(P_MARISOL)}</div>
  <div class="col">{tile_08(P_LEE)}{tile_08(P_MOCHI)}{tile_08(P_BOT)}</div>
</div>"""
board = page("News Wall", BOARD_08, cls="wide")
# The site types the words into this empty text box (launch.js), so it has no
# placeholder. All five networks are switched on: X and LinkedIn start off
# (activeSelection.ts) and the persona has turned them on.
compose = page("News Wall", BOARD_08, cls="wide", composer=composer_08(blank=True, selected=NETS_08))
# The same with the words typed in: the phone frame, where nothing is typed
# over the picture, and the Learn guide's composer close-up.
COMPOSE_TEXT = "Big news: our garden map is live!"
# It is drawn at the true scale (a 960px window, two columns).
compose_typed = page("News Wall", BOARD_08, composer=composer_08(COMPOSE_TEXT, selected=NETS_08))

# The Timeline, as the frame of the "Catch up" scroller, and the tall strip of
# posts that scrolls behind a window cut over the frame's feed. The strip's
# cards sit where the frame's do (the same 768px column in a 960px page), and
# its 12px of space above and below make the 24px between cards where it
# repeats.
# Newest first, as the Timeline sorts them.
TL = (P_INES, P_NOTE, P_DEV_08, P_MARISOL, P_BOT, P_TOMAS, P_ARTICLE, P_LEE, P_MOCHI, P_PRIYA, dict(P_JUNO, time="5h ago"))
feed = page("News Wall", news_head_08("Timeline") + "\n" + feed_08(TL[:3]))
timeline_strip = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Timeline strip (Mima dummy view)</title><link rel="stylesheet" href="app.css"></head>
<body class="strip v08">{feed_08(TL)}</body></html>"""

# Conversations for the hero tour: no row is hovered. Two conversations are unread.
conversations = page("Conversations", conv_head_08() + "\n" + conv_list(rows_08(hover=False, tomas=2)), cls="wide", badge=2)


# An open conversation (Conversations/ConversationModal.tsx, ui/Dialog.tsx):
# a dialog up to 672px wide and 80% of the window tall, over a scrim that
# covers the whole window. Header: the other people's avatars, the title, the
# network's badge (common/Badge.tsx PlatformBadge) and the visibility. A
# private conversation is chat bubbles (ChatBubbleFrame.tsx): theirs on
# --background, yours on --card and on the right, each headed by name, time
# and View original. Footer (ConversationOmnibox.tsx): "Type a reply...",
# Attach media where the network's DMs take attachments (not Bluesky), Send.
def bubble(av, who, text, time, self=False):
    return f"""<div class="msg{' self' if self else ''}"><img class="av sm" src="{av}" alt="">
  <div class="bubble"><div class="mm"><b>{who}</b><span>·</span><span>{time}</span>{icon('link')}</div><div class="mt">{text}</div></div></div>"""


def conv_dialog(avs, title, net, vis, messages, attach=True, catchup=""):
    img = f'<span class="img">{icon("image")}</span>' if attach else ""
    return f"""<div class="dialog d8">
  <header class="dh"><div class="who">{cluster(avs)}
    <div><h2 class="ttl">{title}</h2><div class="bd"><span class="plat p-{net}">{NET_NAMES[net]}</span><span class="vis">({vis})</span></div></div></div>
    <span class="xb">{icon('close')}</span>
  </header>{catchup}
  <div class="msgs">
    {''.join(messages)}
  </div>
  <footer class="df"><div class="reply">Type a reply...</div>{img}<span class="btn-acc send">Send</span></footer>
</div>"""


TOMAS = (AV.format(2), "Tomás Ruiz")
ROSA = (ME, "Rosa Lin")
THREAD_DIALOG = conv_dialog([AV.format(2)], "Tomás Ruiz", "bluesky", "private", [
    bubble(*TOMAS, "The launch party is on for Thursday. Doors at 7!", "1d ago"),
    bubble(*ROSA, "Wouldn't miss it. I'll bring the zines.", "1d ago", self=True),
    bubble(*TOMAS, "Are you coming Thursday? I saved you a seat", "7m ago"),
], attach=False)
thread = page("Conversations", conv_head_08() + "\n" + conv_list(rows_08(hover=False)) +
              f'\n<div class="scrim">{THREAD_DIALOG}</div>', badge=2)

# The AI summary (ConversationSummaryOverlay.tsx, SummaryWithReferences.tsx):
# in the list, a busy conversation's row shows the summary in place of the
# latest message; opened, the summary is a tinted panel under the header, set
# in the AI face and led by a sparkle, with an arrow to each message it cites.
# The conversation is a private Mastodon thread with two other people, so its
# title is their names (no network sends a group name).
CREW = [AV.format(0), AV.format(2)]
CREW_ROW = row_08("Ines Okafor &amp; Tomás Ruiz", "4m ago",
                  "Thursday is on: doors at 7, Ines brings zines, and someone still has to take the door.",
                  CREW, "mastodon", "private", unread=26, ai=True)
SUM_ROWS = [CREW_ROW] + rows_08(hover=False)[1:]
CATCHUP = f"""
  <div class="catchup">
    <div class="ch"><h3><span class="tri">▼</span>Catch up on this conversation</h3><span class="dismiss">Dismiss</span></div>
    <p class="type-system">{SPARKLE}The launch party is Thursday, doors at 7, and Ines is bringing zines <span class="ref">→</span>.</p>
    <p class="type-system">Tomás has snacks covered and needs someone on the door <span class="ref">→</span>.</p>
  </div>"""
SUMMARY_DIALOG = conv_dialog(CREW, "Ines Okafor &amp; Tomás Ruiz", "mastodon", "private", [
    bubble(AV.format(0), "Ines Okafor", "Zines are printed! I'm bringing a stack on Thursday.", "9m ago"),
    bubble(AV.format(2), "Tomás Ruiz", "Snacks are mine. Also: we need someone on the door.", "6m ago"),
    bubble(AV.format(0), "Ines Okafor", "I can do the first hour if someone takes over after!", "4m ago"),
], catchup=CATCHUP)
summary = page("Conversations", conv_head_08() + "\n" + conv_list(SUM_ROWS) + f'\n<div class="scrim">{SUMMARY_DIALOG}</div>', badge=3)
# Close-up of the same dialog on its own, for the site's AI section.
summary_card = card_only("Conversation with an AI summary", SUMMARY_DIALOG)
# The inbox with the summary row first (no pinned conversation in this one).
inbox_summary = page("Conversations", conv_head_08() + "\n" + conv_list(SUM_ROWS), badge=3)


# ---------------------------------------------------------------- Learn guide views at 0.8.0 (cross-posting)
# Settings > Accounts (Settings/SettingsModal.tsx, Settings/AccountsPanel.tsx):
# one card per connected account in the app's order (utils/platform-order.ts),
# each with the network's filled pill (common/Badge colours, .platform-*-bg),
# an "Experimental" pill on the web-connector accounts (LinkedIn, Substack, X),
# the handle, the last sync and Disconnect. "Connect a new account" follows;
# with every network connected it has no tiles.
def account(net, handle, sync="Just now", web=False):
    exp = '<span class="exp">Experimental</span>' if web else ""
    return f"""<div class="acct"><img class="av lg" src="{ME}" alt="">
  <div class="tx"><div class="l1"><b>Rosa Lin</b><span class="plat p-{net}">{NET_NAMES[net]}</span>{exp}</div>
    <div class="h">@{handle}</div><div class="ls">Last sync: {sync}</div></div>
  <span class="btn-destr">Disconnect</span>
</div>"""


ACCOUNTS_DIALOG = f"""<div class="settings s08 acc">
  <div class="sh"><h2 class="ttl">Settings</h2>{icon('close', 'x')}</div>
  {settings_tabs("Accounts")}
  <div class="sbody"><div class="panel">
    <div class="sb-head"><h3 class="type-h2">Accounts</h3><span class="ib">{icon('reload-right')}</span></div>
    <h4 class="type-title">Connected Accounts</h4>
    <div class="accts">
    {account("bluesky", "rosalin.example")}
    {account("linkedin", "rosa-lin-studio", "12m ago", web=True)}
    {account("mastodon", "rosa@social.example")}
    {account("substack", "rosalin_demo", "12m ago", web=True)}
    {account("x", "rosalin_demo", web=True)}
    </div>
    <h3 class="type-title new">Connect a new account</h3>
    <p class="intro">Mima collects all your social feeds and friends in one calm place where you can read, reply, message, and share. The more accounts you connect, the better Mima gets. Connect a few below to get started.</p>
  </div></div>
</div>"""
# The dialog over Conversations, as it opens in the app. Spare: no picture is made from it.
accounts = page("Conversations", conv_head_08() + "\n" + conv_list(rows_08(hover=False)) + f'\n<div class="scrim">{ACCOUNTS_DIALOG}</div>', badge=2)
# The dialog alone, so all five accounts are in view.
accounts_card = card_only("Settings: Accounts", ACCOUNTS_DIALOG)

# Your own posts on the News Wall (PostCard.tsx): one still sending ("Posting…",
# dimmed), one a network refused ("Not sent" with the queue's reason,
# electron/main/utils/friendly-error-messages.ts, then Retry, Edit and Discard:
# NewsWall/UnsentPostActions.tsx), and one sent to all five networks, a mark
# for each (CrosspostBadges). Since v0.8.1 it has no Delete: its X and LinkedIn
# copies can't be deleted from Mima, so neither can the card (#2698).
MAP_TEXT = "Our community garden map is live! Every plot, every compost bin, and who to ask about the tomatoes."
DOORS_TEXT = "Doors at 7 on Thursday for the map launch. Bring a friend!"
P_SENT = dict(P_ME, time="1h ago", counts=(6, 11, 48), body=MAP_TEXT, own=True)
P_SENDING = dict(P_ME, nets=["bluesky", "substack"], time="just now", body=DOORS_TEXT, state="pending")
P_FAILED = dict(P_ME, nets=["mastodon"], handle="rosa@social.example", time="2m ago", body=DOORS_TEXT, state="failed",
                error="Connection issue. Check your internet and try again.")
post_status = page("News Wall", news_head_08("Timeline") + "\n" + feed_08((P_SENDING, P_FAILED, P_SENT)))

# Deleting a cross-post (new in 0.8.1, #2698): two of your own posts. The newer
# went to Bluesky, Mastodon and Substack, so Delete ends its actions and removes
# every copy. The older also went to X, which Mima can't delete from, so it has
# no Delete.
GARDEN_TEXT = "Seed swap moved to Saturday morning. Same spot by the shed, coffee on us."
P_DELETABLE = dict(P_ME, nets=["bluesky", "mastodon", "substack"], time="20m ago", counts=(2, 5, 19), body=GARDEN_TEXT,
                   own=True)
P_NOT_DELETABLE = dict(P_ME, nets=["bluesky", "x"], time="1h ago", counts=(4, 3, 27), body=MAP_TEXT, own=True)
delete_crosspost = page("News Wall", news_head_08("Timeline") + "\n" + feed_08((P_DELETABLE, P_NOT_DELETABLE)))

# Replying to your own cross-post: one reply, sent to each network's copy. The
# network buttons are the cross-post's own networks, all selected.
omni_reply = page("News Wall", news_head_08("Timeline") + "\n" + feed_08((P_SENT, P_INES)),
                  composer=composer_08("Find your plot here: map.garden.example", selected=NETS_08,
                                       reply=("rosalin.example", MAP_TEXT)))


VIEWS = {
    # Mima 0.8.0 (see provenance.py)
    **ANIM_VIEWS, "news-wall": NEWS_WALL, "news-wall-saved": NEWS_WALL_SAVED, "onboard-networks": ONBOARD_NETWORKS,
    "connectors-card": connectors_card, "agent-button": agent_button, "lists-rail": lists_rail, "sort-menu": sort_menu,
    "conversations-07": conversations_07, "settings-general": settings_general,
    "substack-wall": substack_wall, "notifications-card": notifications_card,
    "video-post": video_post, "video-compose": video_compose,
    # Not Mima views: the generic AI chat window for the site's MCP feature
    "agent-chat": agent_chat, "agent-people": agent_people,
    # The landing page's pictures and the cross-posting and inbox guides'
    "inbox-summary": inbox_summary, "accounts": accounts, "accounts-card": accounts_card, "post-status": post_status,
    "omni-reply": omni_reply, "delete-crosspost": delete_crosspost, "summary-card": summary_card, "summary": summary, "timeline-strip": timeline_strip,
    "feed": feed, "board": board, "compose": compose, "compose-typed": compose_typed,
    "conversations": conversations, "thread": thread,
}
for name, html in VIEWS.items():
    (HERE / f"{name}.html").write_text(html)
    print("wrote", f"app-shots/{name}.html")
