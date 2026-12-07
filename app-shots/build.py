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


def page(title, body, composer=None, v07=False, agent="none"):
    # v07: the v0.7.0 shell (App.tsx): the composer of composer_07(), the unread
    # badge in the CountBadge colours (body class v07c), and this title bar. No version label, no "Settings" on
    # macOS; the right side is ConnectAgentButton (state none), then the theme toggle.
    version = "" if v07 else '<span class="version">v0.2.0</span>'
    # agent: ConnectAgentButton's state, "none" or "connected" (AGENT_CONNECTION_UI).
    agent_btn = (f'<span class="agent-btn ok">{icon("check")}Mima is connected to your agent</span>' if agent == "connected"
                 else f'<span class="agent-btn">{icon("sparkling")}Connect Mima to your agent</span>')
    right = (f'{agent_btn}{icon("moon")}'
             if v07 else f'{icon("moon")}<span>Settings</span>')
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title} (Mima dummy view)</title>
<link rel="stylesheet" href="app.css">
</head>
<body{' class="v07c"' if v07 else ""}>
<header class="titlebar">
  <div class="lights"><span></span><span></span><span></span></div>
  <svg class="wordmark" viewBox="0 0 108 52" fill="currentColor" aria-label="Mima"><path d="{WORDMARK}"/></svg>
  {version}
  <nav class="nav">
    <a class="{'on' if title.startswith('News') else ''}">{icon('megaphone')}News</a>
    <a class="{'on' if title.startswith('Conv') else ''}">{icon('messages')}Conversations<span class="badge">4</span></a>
  </nav>
  <div class="right">{right}</div>
</header>
<main>
{body}
</main>
{composer or (composer_07() if v07 else composer_html())}
</body>
</html>
"""


def composer_07():
    """The composer as v0.7.0 first shows it with four networks connected
    (Omnibox/Composer.tsx, PlatformSelector.tsx, EmojiPicker.tsx).

    Row one: the text box, Insert emoji (a plain emoji), Attach media, Post
    (dimmed until there is something to post). Row two: the "Post to" label,
    one round button per network in the app's order, the "+" that opens
    Settings > Accounts (common/AddAccountButton.tsx: shown while a network is
    left to connect), and the shortcut hint. Bluesky and Mastodon start
    selected: a white disc, the mark in its network colour, a thin grey ring.
    X and LinkedIn post through their own composer, so they start unselected
    (activeSelection.ts defaultPlatformSelection): a grey mark on a grey disc.
    """
    ring = ('<svg class="ring" viewBox="0 0 24 24" fill="none" aria-hidden="true">'
            '<circle cx="12" cy="12" r="10" stroke-width="1.5"/></svg>')
    toggles = "".join(
        f'<span class="tg7{" on " + n + "-c" if n in ("bluesky", "mastodon") else ""}">'
        f'{ring if n in ("bluesky", "mastodon") else ""}{icon("s-" + n)}</span>'
        for n in ("bluesky", "x", "mastodon", "linkedin")
    )
    return f"""<footer class="composer c07">
  <div class="in">
    <div class="ta">What's on your mind?</div>
    <span class="emo">\U0001F642</span><span class="img">{icon('image')}</span>
    <span class="btn-acc post-btn">Post</span>
  </div>
  <div class="net">
    <div class="toggles"><span class="pt">Post to</span>{toggles}<span class="tg7 add">{icon('plus')}</span></div>
    <span class="hint"><kbd>⌘</kbd> + <kbd>Enter</kbd> to post</span>
  </div>
</footer>"""


def composer_html(text="", nets=(), reply=None):
    filled = bool(text)
    # Reply mode (Composer.tsx "reply-context"): who you're replying to, above the box.
    ctx = ""
    if reply:
        handle, snippet = reply
        ctx = f"""<div class="reply-ctx"><div class="tx"><div class="rc1">{icon('reply-arrow')}<span>Replying to</span><b>@{handle}</b></div>
    <div class="rc2">{snippet}</div></div>{icon('close', 'x')}</div>"""
    toggles = "".join(
        f'<span class="tg {"on " + n + "-c" if n in nets else ""}">{icon("s-" + n)}</span>'
        for n in ("bluesky", "x", "mastodon", "linkedin")
    )
    return f"""<footer class="composer">
  {ctx}<div class="in">
    <div class="ta {'filled' if filled else ''}">{text or "What's on your mind?"}</div>
    <span class="img">{icon('image')}</span>
    <span class="btn-acc post-btn {'ready' if filled else ''}">Post</span>
  </div>
  <div class="net">
    <div class="toggles">{toggles}</div>
    <span class="hint"><kbd>⌘</kbd> + <kbd>Enter</kbd> to post</span>
  </div>
</footer>"""


def news_head(view="Timeline"):
    pills = '<span class="pill on">All</span>' + "".join(
        f'<span class="pill"><span class="{n}">{icon("s-" + n)}</span></span>'
        for n in ("bluesky", "x", "linkedin", "mastodon")
    )
    seg = "".join(f'<span class="{"on" if v == view else ""}">{v}</span>' for v in ("Timeline", "Board"))
    return f"""<div class="head">
  <h1 class="type-h2">News Wall</h1>
  <div class="ctrls">
    <div class="pills">{pills}</div>
    <div class="seg">{seg}</div>
    <span class="select">Newest{icon('chevron-down')}</span>
    <span class="reload">{icon('reload')}</span>
  </div>
</div>"""


def post(av, name, nets, handle, time, body, link=None, counts=(0, 0, 0), liked=False, reshare=None, wrap=True, photo=None, state=None, error=None, save=False, saved=False):
    glyphs = "".join(glyph(n) for n in nets)
    meta = [] if len(nets) > 1 else [f"<span>@{handle}</span>", "<span>·</span>"]
    meta.append(f"<span>{time}</span>")
    if reshare:
        meta.append(f'<span>·</span><span class="rs">reshared by</span><span>@{reshare}</span>')
    card = ""
    if link:
        dom, ttl, desc, img = link
        thumb = f'<div class="thumb"><img src="{img}" alt=""></div>' if img else ""
        card = f'<div class="card-link">{thumb}<div class="tx"><div class="dom">{dom}</div><div class="ttl">{ttl}</div><div class="desc">{desc}</div></div></div>'
    c, r, l = counts
    # save: the Save (bookmark) button between Like and Share, on every post
    # at v0.7.0 (NewsWall/PostCard.tsx).
    # saved: the active state (action-btn-bookmark-active in globals.css):
    # the Bookmark Filled icon in --bookmark (the accent) on --surface-tint.
    bookmark = (f"<span class=\"saved\">{icon('bookmark-filled')}</span>" if saved else f"<span>{icon('bookmark')}</span>") if save else ""
    actions = f"""<div class="actions">
    <span>{icon('comments')}<b>{c}</b></span><span>{icon('repeat')}<b>{r}</b></span>
    <span class="{'liked' if liked else ''}">{icon('heart-filled' if liked else 'heart')}<b>{l}</b></span>{bookmark}<span>{icon('share')}</span>
  </div>"""
    # Sending states (PostCard.tsx): greyed "Posting…" while queued; "Not sent"
    # with Retry / Edit / Discard (UnsentPostActions.tsx) if a network refused it.
    if state == "pending":
        actions = '<div class="actions"><span class="status-pill">Posting…</span></div>'
    elif state == "failed":
        actions = f"""<div class="unsent">
    <div class="st">{icon('danger')}<b>Not sent</b><span class="err">· {error}</span></div>
    <div class="btns"><span class="btn-out">{icon('reload-right')}Retry</span><span class="btn-out">{icon('edit')}Edit</span><span class="btn-out">{icon('delete')}Discard</span></div>
  </div>"""
    return f"""<article class="post{' pending' if state == 'pending' else ''}">
  <div class="hd"><img class="av" src="{av}" alt="">
    <div><div class="name-row">{name}<span class="glyphs">{glyphs}</span></div><div class="meta">{''.join(meta)}</div></div>
  </div>
  <p class="body">{body}</p>{card}{f'<img class="photo" src="{photo}" alt="">' if photo else ""}
  {actions}
</article>"""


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
P_ME = dict(av=ME, name="Rosa Lin", nets=["bluesky", "x", "mastodon", "linkedin"], handle="", time="just now",
            body="Launch day! Mima is out for Mac: one feed for everyone I follow, one inbox for every conversation, no algorithm.",
            counts=(0, 0, 0))

feed = page("News Wall", news_head("Timeline") + '\n<div class="feed">' +
            "".join(post(**p) for p in (P_INES, P_DEV, P_MARISOL)) + "</div>")


def tile(p, label="View post"):
    return f'<div class="tile"><span class="vt">{icon("comments")}{label}</span>{post(**p)}</div>'


BOARD_BODY = news_head("Board") + f"""
<div class="board">
  <div class="col">{tile(P_INES, "View thread")}{tile(P_JUNO)}</div>
  <div class="col">{tile(P_MOCHI)}{tile(P_TOMAS)}</div>
  <div class="col">{tile(P_LEE)}{tile(P_MARISOL)}</div>
  <div class="col">{tile(P_BEA)}{tile(P_BOT)}</div>
</div>"""
board = page("News Wall", BOARD_BODY)

# A tall timeline strip; the site scrolls it inside a static window frame.
TL = (P_INES, P_DEV, P_JUNO, P_MARISOL, P_BOT, P_LEE, P_BEA, P_TOMAS, P_CAM, P_PRIYA, P_MOCHI)
timeline_strip = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><link rel="stylesheet" href="app.css"></head>
<body class="strip"><div class="feed">{''.join(post(**p) for p in TL)}</div></body></html>"""

ALL_NETS = ("bluesky", "x", "mastodon", "linkedin")
# The site types the words into this empty composer (see launch.js).
compose = page("News Wall", BOARD_BODY, composer=composer_html("&nbsp;", nets=ALL_NETS))
# Phone frame has the words baked in (no typing overlay at that size).
compose_typed = page("News Wall", BOARD_BODY, composer=composer_html("Big news: our garden map is live!", nets=ALL_NETS))


SPARKLE = '<svg class="sparkle" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M9.3005 9.3005L12 3.5538L14.6995 9.3005L20.4462 12L14.6995 14.6996L12 20.4463L9.3005 14.6996L3.5537 12Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def row(av, name, net, vis, time, preview, you=False, cls="", pin=False, count=None, reminder=False, group=None, ai=False):
    who = f'<div class="grp"><img src="{group[0]}" alt=""><img src="{group[1]}" alt=""></div>' if group else f'<img class="av" src="{av}" alt="">'
    rem = icon("reminder", "rem") if reminder else ""
    right = icon("pin", "pin") if pin else (f'<span class="count">{count}</span>' if count else "")
    pv = SPARKLE + preview if ai else (f"<b>You:</b> {preview}" if you else preview)
    return f"""<div class="row {cls}">{who}
  <div class="tx"><div class="l1">{rem}<span class="nm">{name}</span>{glyph(net)}<span class="vis">({vis})</span><span class="t">{time}</span></div>
  <div class="l2{' ai' if ai else ''}">{pv}</div></div>{right}
</div>"""


conv_head = f"""<div class="conv-head">
  <h1 class="type-h2">Conversations</h1>
  <div class="ctrls">
    <div class="pills"><span class="pill on">All</span>{''.join(f'<span class="pill"><span class="{n}">{icon("s-" + n)}</span></span>' for n in ("bluesky", "x", "linkedin", "mastodon"))}</div>
    <div class="seg slim"><span class="on">All</span><span>Public</span><span>Private</span></div>
    <div class="seg slim"><span class="on">All</span><span>Unread</span></div>
  </div>
</div>"""

ROWS = [
    row(AV.format(4), "Juno Park", "x", "private", "23h ago", "Ship it!", you=True, cls="pinned", pin=True),
    row(AV.format(2), "Tomás Ruiz", "bluesky", "private", "7m ago", "Are you coming Thursday? I saved you a seat", cls="unread", count=2),
    row(AV.format(6), "Marisol Vega", "linkedin", "private", "29m ago", "Let's pick this up after my sabbatical!", you=True, reminder=True),
    row(None, "You & Dev Raman", "mastodon", "public", "1h ago", "This is the best write-up I've read all week", you=True, group=(ME, AV.format(2))),
    row(AV.format(1), "Mochi the cat", "x", "private", "3h ago", "I'm stealing your avatar idea", you=True),
    row(AV.format(7), "camerawork", "mastodon", "private", "4h ago", "Sending you the scans tonight"),
    row(AV.format(5), "Pixel Bot", "bluesky", "public", "5h ago", "more robots please", you=True),
]
conversations = page("Conversations", conv_head + '\n<div class="rows">' + "".join(ROWS) + "</div>")


def msg(text, time, self=False):
    av, who = (ME, "rosalin") if self else (AV.format(2), "Tomás Ruiz")
    return f"""<div class="msg {'self' if self else ''}"><img class="av sm" src="{av}" alt="">
  <div class="bubble"><div class="mm"><b>{who}</b><span>· {time}</span>{icon('link')}</div><div class="mt">{text}</div></div></div>"""


thread = page("Conversations", conv_head + '\n<div class="rows">' + "".join(ROWS) + f"""</div>
<div class="scrim"><div class="dialog">
  <div class="dh"><img class="av" src="{AV.format(2)}" alt="">
    <div><div class="ttl">Tomás Ruiz</div><span class="tag">bluesky</span><span class="vis">(private)</span></div>
    {icon('close', 'x')}
  </div>
  <div class="msgs">
    {msg("Hey! Are you coming to the launch thing on Thursday?", "1d ago")}
    {msg("Wouldn't miss it. What time?", "1d ago", self=True)}
    {msg("Doors at 7. I saved you a seat near the front", "20m ago")}
    {msg("Bring a copy of Ines's zine if you have one!", "7m ago")}
  </div>
  <div class="df"><div class="reply">Type a reply...</div><span class="img">{icon('image')}</span><span class="btn-acc">Reply</span></div>
</div></div>""")

SUM_ROWS = [
    row(None, "Launch party crew", "bluesky", "private", "4m ago",
        "Ines and Tomás confirmed Thursday at 7; Juno still needs someone for the door.", cls="unread", count=26, ai=True,
        group=(AV.format(0), AV.format(2))),
] + ROWS[1:]


def gmsg(av, who, text, time):
    return f"""<div class="msg"><img class="av sm" src="{av}" alt="">
  <div class="bubble"><div class="mm"><b>{who}</b><span>· {time}</span>{icon('link')}</div><div class="mt">{text}</div></div></div>"""


summary = page("Conversations", conv_head.replace('class="conv-head"', 'class="conv-head"') + '\n<div class="rows">' + "".join(SUM_ROWS) + f"""</div>
<div class="scrim"><div class="dialog">
  <div class="dh"><div class="grp"><img src="{AV.format(0)}" alt=""><img src="{AV.format(2)}" alt=""></div>
    <div><div class="ttl">Launch party crew</div><span class="tag">bluesky</span><span class="vis">(private)</span></div>
    {icon('close', 'x')}
  </div>
  <div class="catchup">
    <div class="ch"><h3><span class="tri">▼</span>Catch up on this conversation</h3><span class="dismiss">Dismiss</span></div>
    <p class="type-system">{SPARKLE}The launch party is Thursday, doors at 7, and Ines is bringing zines <span class="ref">→</span>.</p>
    <p class="type-system">Juno has snacks covered and needs someone on the door <span class="ref">→</span>.</p>
  </div>
  <div class="msgs">
    {gmsg(AV.format(4), "Juno Park", "Snacks are mine. Also: we need someone on the door.", "6m ago")}
    {gmsg(AV.format(0), "Ines Okafor", "I can do the first hour if someone takes over after!", "4m ago")}
  </div>
  <div class="df"><div class="reply">Type a reply...</div><span class="img">{icon('image')}</span><span class="btn-acc">Reply</span></div>
</div></div>""")

# Close-up of the same dialog on its own, for the site's AI section.
dlg = summary[summary.index('<div class="dialog">'):summary.rindex('</div></div>')] + "</div>"
summary_card = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><link rel="stylesheet" href="app.css"></head>
<body class="card-only">{dlg}</body></html>"""


# ---------------------------------------------------------------- Learn guide views
# Cross-posting guide (learn/cross-post-bluesky-x-linkedin-mastodon-mac).

def account(net, label, handle, cls):
    return f"""<div class="acct"><img class="av lg" src="{ME}" alt="">
  <div class="tx"><div class="l1"><b>Rosa Lin</b><span class="plat {cls}">{label}</span></div>
    <div class="h">@{handle}</div><div class="ls">Last sync: just now</div></div>
  <span class="btn-destr">Disconnect</span>
</div>"""


ACCOUNTS_DIALOG = f"""<div class="scrim"><div class="settings">
  <div class="sh"><span class="ttl">Settings</span>{icon('close', 'x')}</div>
  <div class="tabs">{''.join(f'<span class="{"on" if t == "Accounts" else ""}">{t}</span>' for t in ("General", "Accounts", "AI", "Your Data", "Filters", "Advanced"))}</div>
  <div class="sbody">
    <div class="sb-head"><h3 class="type-h2">Accounts</h3>{icon('reload-right')}</div>
    <h4 class="type-title">Connected Accounts</h4>
    {account("bluesky", "Bluesky", "rosalin.example", "p-bluesky")}
    {account("x", "X", "rosalin_demo", "p-x")}
    {account("linkedin", "LinkedIn", "rosa-lin-studio", "p-linkedin")}
    {account("mastodon", "Mastodon", "rosa@social.example", "p-mastodon")}
  </div>
</div></div>"""
accounts = page("News Wall", BOARD_BODY + ACCOUNTS_DIALOG)
# Close-up of the Settings dialog alone, so all four accounts fit.
settings_dlg = ACCOUNTS_DIALOG[ACCOUNTS_DIALOG.index('<div class="settings">'):ACCOUNTS_DIALOG.rindex('</div></div>')] + "</div>"
accounts_card = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><link rel="stylesheet" href="app.css"></head>
<body class="card-only">{settings_dlg}</body></html>"""

# Your own posts on the News Wall: sent to four networks, sending, and refused.
P_SENT = dict(P_ME, time="1h ago", counts=(6, 11, 48),
              body="Our community garden map is live! Every plot, every compost bin, and who to ask about the tomatoes.",
              photo=PH.format("zine"))
P_SENT["photo"] = None
P_SENDING = dict(P_ME, nets=["bluesky", "mastodon"], time="just now",
                 body="Doors at 7 on Thursday for the map launch. Bring a friend!", state="pending")
P_FAILED = dict(P_ME, nets=["x"], handle="rosalin_demo", time="2m ago",
                body="Doors at 7 on Thursday for the map launch. Bring a friend!", state="failed",
                error="X couldn't be reached. Check your connection and try again.")
post_status = page("News Wall", news_head("Timeline") + '\n<div class="feed">' +
                   "".join(post(**p) for p in (P_SENDING, P_FAILED, P_SENT)) + "</div>")

# Replying to your own cross-post: one reply, sent to each network's copy.
omni_reply = page("News Wall", news_head("Timeline") + '\n<div class="feed">' + post(**P_SENT) + post(**P_INES) + "</div>",
                  composer=composer_html("Find your plot here: map.garden.example", nets=ALL_NETS,
                                         reply=("rosalin.example", P_SENT["body"])))

# The inbox with an AI summary standing in for a busy conversation's preview
# (ConversationListItem.tsx: shown when a conversation has >1 unread).
inbox_summary = page("Conversations", conv_head + '\n<div class="rows">' + "".join(SUM_ROWS) + "</div>")

# ---------------------------------------------------------------- Mima 0.7.0 views
# Matched to the v0.7.0 tag of mima-social/desktop.

def news_head_07(view="Timeline", saved=False):
    # PageHeader.tsx at v0.7.0: full width, title left, controls right; no
    # reload button, and All / Saved (SavedFilterToggle.tsx) after the sort.
    pills = '<span class="pill on">All</span>' + "".join(
        f'<span class="pill"><span class="{n}">{icon("s-" + n)}</span></span>'
        for n in ("bluesky", "x", "linkedin", "mastodon")
    )
    # "+" Add an account closes the chips while a network is left to connect
    # (Conversations/PlatformFilterToggles.tsx, common/AddAccountButton.tsx).
    pills += f'<span class="pill add">{icon("plus")}</span>'
    seg = "".join(f'<span class="{"on" if v == view else ""}">{v}</span>' for v in ("Timeline", "Board"))
    return f"""<div class="head v07">
  <div class="ttl"><h1 class="type-h2">News Wall</h1></div>
  <div class="ctrls">
    <div class="pills">{pills}</div>
    <div class="seg">{seg}</div>
    <span class="select">Newest{icon('chevron-down')}</span>
    <div class="savedtg">{'<span>All</span><span class="on">' if saved else '<span class="on">All</span><span>'}{icon('bookmark')}Saved</span></div>
  </div>
</div>"""


def post_07(**p):
    """A post as v0.7.0 draws it: with the Save (bookmark) button."""
    return post(**p, save=True)


# The header's way into Settings > Connectors (common/ConnectAgentButton.tsx, state none).
agent_button = page("News Wall", news_head_07("Timeline") + '\n<div class="feed">' + post_07(**P_INES) + "</div>", v07=True)

# The News Wall's sort menu, open, at v0.7.0 (FeedSortDropdown.tsx, ui/Select.tsx):
# the four FEED_SORT_OPTIONS of utils/feed-sort.ts, in the app's order.
SORT_MENU = f"""<div class="menu">
  <div class="it on">{icon('check')}Newest</div>
  <div class="it hl">Most active</div>
  <div class="it">Least active</div>
  <div class="it">Recent interaction</div>
</div>"""
sort_head = news_head_07("Timeline").replace(f'<span class="select">Newest{icon("chevron-down")}</span>',
                                             f'<span class="sel-wrap"><span class="select">Newest{icon("chevron-down")}</span>{SORT_MENU}</span>')
assert SORT_MENU in sort_head
sort_menu = page("News Wall", sort_head + '\n<div class="feed">' + "".join(post_07(**p) for p in (P_INES, P_DEV)) + "</div>", v07=True)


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


SETTINGS_TABS_07 = ("General", "Accounts", "AI", "Your Data", "Filters", "Connectors", "Advanced")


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
    return f"""<div class="settings">
  <div class="sh"><span class="ttl">Settings</span><span data-anim="close-settings">{icon('close', 'x')}</span></div>
  <div class="tabs">{''.join(f'<span class="{"on" if t == "Connectors" else ""}">{t}</span>' for t in SETTINGS_TABS_07)}</div>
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


connectors_card = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><link rel="stylesheet" href="app.css"></head>
<body class="card-only">{connectors_dialog()}</body></html>"""


# The Timeline's Lists rail (NewsWall/ListsSidebar.tsx, lists-display.ts): shown
# at 1280px and wider. Lists are single-platform, so the selected Bluesky list
# shows only Bluesky posts.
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
lists_rail = page("News Wall", news_head_07("Timeline") + '\n<div class="tl-grid"><div></div><div class="feed">' +
                  "".join(post_07(**p) for p in LIST_POSTS) + "</div>" + LISTS_RAIL + "</div>", v07=True)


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
# Each one must beat the runner-up named below on likes + reposts + replies.
AGENT_TOP = [
    ("Bluesky", "The garden map is live", "Tue", 48, 11, 6),
    ("X", "Seed swap this Sunday", "Wed", 31, 9, 4),
    ("LinkedIn", "A year of mapping: what I learned", "Fri", 27, 3, 8),
    ("Mastodon", "Compost bin photos", "Sat", 19, 14, 5),
]
# The title bar says "Example: made-up posts" on every render, so the picture
# always says its content is illustrative, wherever the site puts it. The phone
# render keeps only the first word, for room.
# (bold lead, the rest)
AGENT_NOTES = [
    ("Runner-up:", "your tomato question on Bluesky (22 likes, 9 replies)."),
    ("Pattern:", "posts with photos did best on three of the four networks."),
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
# Ruiz and camerawork have the last word there, and Marisol Vega has a reminder.
PEOPLE_QUESTION = "Who’s waiting on a reply from me?"
PEOPLE_STATUS = "Checking your conversations"
PEOPLE_PLAN = "I’ll look in Mima for conversations where the last message isn’t yours."
PEOPLE_INTRO = "Two people are waiting on a reply from you:"
PEOPLE_WAITING = [
    ("Tomás Ruiz", "on Bluesky, 7 minutes ago: asked if you’re coming Thursday and saved you a seat. "
                   "Two messages are unread."),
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


# Views for app-shots/animate.py scenes (see scenes.py): the News Wall at
# v0.7.0 with the header button in each state, and Settings > Connectors over it.
NEWS_07_BODY = news_head_07("Timeline") + '\n<div class="feed">' + "".join(post_07(**p) for p in LIST_POSTS) + "</div>"
ANIM_VIEWS = {
    "anim-news": page("News Wall", NEWS_07_BODY, v07=True),
    "anim-news-connected": page("News Wall", NEWS_07_BODY, v07=True, agent="connected"),
    **{f"anim-connectors-{s}": page("News Wall", NEWS_07_BODY + f'<div class="scrim">{connectors_dialog(s)}</div>',
                                    v07=True, agent="connected" if s == "done" else "none")
       for s in ("off", "connecting", "done")},
}

# ---------------------------------------------------------------- Guides views
# Onboarding step 1, "connect a network", as a new person first sees it at
# v0.7.0: Onboarding/GettingStartedModal.tsx (heading, intro, footer, four
# progress dots) around Accounts/ConnectAccountForm.tsx in 'full' mode (the
# tiles, in the app's order). Substack has no tile in a release build
# (electron/shared/platform-release.ts: SUBSTACK_RELEASED is false).
# The trimmed wordmark artboard is 94 of the full 108 units wide.

def net_tile(net, name, sub, beta=False, soon=False):
    badge = '<span class="wbeta">Beta</span>' if beta else ""
    return (f'<div class="net{" soon" if soon else ""}"><span class="mark {net}">{icon("s-" + net)}</span>'
            f'<div><b>{name}{badge}</b><small>{sub}</small></div></div>')


ONBOARD_NETWORKS = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Onboarding: connect a network (Mima dummy view)</title><link rel="stylesheet" href="app.css"></head>
<body class="card-only"><div class="onb">
  <h2>Welcome to <span class="wm"><svg viewBox="0 0 94 52" fill="currentColor" aria-label="Mima"><path d="{WORDMARK}"/></svg><span class="slot"><i></i><span class="beta">beta</span></span></span></h2>
  <p class="desc">Mima collects all your social feeds and friends in one calm place where you can read, reply, message, and share. The more accounts you connect, the better Mima gets. Connect a few below to get started.</p>
  <div class="region"><div class="nets">
    {net_tile("bluesky", "Bluesky", "Sign in with your browser")}
    {net_tile("x", "X (Web Connector)", "Log in to X in Mima", beta=True)}
    {net_tile("x", "X (OAuth)", "Coming soon", soon=True)}
    {net_tile("linkedin", "LinkedIn (Web Connector)", "Log in with your browser", beta=True)}
    {net_tile("mastodon", "Mastodon", "Connect with your instance")}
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
# Every v0.7.0 view carries each post's Save (bookmark) button
# (NewsWall/PostCard.tsx) and the composer's Insert emoji button
# (Omnibox/EmojiPicker.tsx, Composer.tsx).
NEWS_WALL = ANIM_VIEWS["anim-news"]

# The News Wall with Saved on (SavedFilterToggle.tsx at v0.7.0): the Saved
# segment checked (--card, --foreground, --shadow-chip), and only saved posts,
# each with its bookmark filled (PostCard.tsx: Bookmark Filled,
# action-btn-bookmark-active). Saved lists by date saved, newest save first
# (ipc/posts.ts), so the posts' own ages need not run in order.
# Three people with three different avatars: Dev Raman shares a2 with Tomás.
NEWS_WALL_SAVED = page("News Wall", news_head_07("Timeline", saved=True) + '\n<div class="feed">'
                       + "".join(post_07(**p, saved=True) for p in (P_TOMAS, P_LEE, P_BEA)) + "</div>", v07=True)

for name, html in {**ANIM_VIEWS, "agent-chat": agent_chat, "agent-people": agent_people, "news-wall": NEWS_WALL, "news-wall-saved": NEWS_WALL_SAVED, "onboard-networks": ONBOARD_NETWORKS, "connectors-card": connectors_card, "agent-button": agent_button, "lists-rail": lists_rail, "inbox-summary": inbox_summary, "accounts": accounts, "accounts-card": accounts_card, "post-status": post_status, "sort-menu": sort_menu, "omni-reply": omni_reply, "summary-card": summary_card, "summary": summary, "timeline-strip": timeline_strip, "feed": feed, "board": board, "compose": compose, "compose-typed": compose_typed, "conversations": conversations, "thread": thread}.items():
    (HERE / f"{name}.html").write_text(html)
    print("wrote", f"app-shots/{name}.html")


# ---------------------------------------------------------------- Guides views: Conversations and Settings at v0.7.0
# Matched to the v0.7.0 tag of mima-social/desktop. Kept apart from the views
# above so their pages stay as they are.

# Conversations (Conversations/ConversationsView.tsx): the shared PageHeader
# with the account chips (PlatformFilterToggles.tsx, closed by the "+" of
# common/AddAccountButton.tsx, which shows while a network is left to connect),
# then All / Public / Private (VisibilityFilter.tsx) and All / Unread
# (ReadStatusToggle.tsx). The list is one lifted card. A row
# (ConversationListItem.tsx) ends with Pin conversation and Set reminder, then
# the unread count (ui/CountBadge.tsx). Pin stays on a pinned row; otherwise
# both buttons show only while the pointer is on the row, so one row is drawn
# hovered. The avatar shows the other people, never you (AvatarCluster.tsx).
# Mima's own conversation (SystemConversationListItem.tsx, MimaAvatar.tsx) has
# no network or visibility badge; its preview is the bundled welcome's title.
MIMA_MARK = ('<svg viewBox="0 0 262 189" fill="none" aria-hidden="true"><path d="M3.01758 36.5533C113.893 61.0258 139.836 162.633 '
             '108.399 174.083C67.8228 188.862 20.4979 20.4917 96.0396 14.1447C150.822 9.54191 175.95 117.698 175.95 117.698C175.95 '
             '117.698 181.943 27.9814 222.897 37.1569C263.851 46.3324 240.253 149.073 240.253 149.073" stroke="#fff" stroke-width="28"/></svg>')


def conv_head_07():
    chips = '<span class="pill on">All</span>' + "".join(
        f'<span class="pill"><span class="{n}">{icon("s-" + n)}</span></span>'
        for n in ("bluesky", "x", "linkedin", "mastodon")
    ) + f'<span class="pill add">{icon("plus")}</span>'
    return f"""<div class="head v07">
  <div class="ttl"><h1 class="type-h2">Conversations</h1></div>
  <div class="ctrls">
    <div class="pills">{chips}</div>
    <div class="seg slim"><span class="on">All</span><span>Public</span><span>Private</span></div>
    <div class="seg slim"><span class="on">All</span><span>Unread</span></div>
  </div>
</div>"""


def row_07(name, time, preview, av=None, net=None, vis=None, you=False, pinned=False, unread=0, reminder=False, hover=False, mima=False):
    who = f'<span class="mima-av">{MIMA_MARK}</span>' if mima else f'<img class="av" src="{av}" alt="">'
    rem = icon("reminder", "rem") if reminder else ""
    badges = "" if mima else f'{glyph(net)}<span class="vis">({vis})</span>'
    pv = f"<b>You: </b>{preview}" if you else preview
    cls = " ".join(c for c, on in (("pinned", pinned), ("unread", unread and not pinned), ("hover", hover)) if on)
    count = f'<span class="count">{unread}</span>' if unread else ""
    return f"""<li class="row {cls}">{who}
  <div class="tx"><div class="l1">{rem}<span class="nm">{name}</span><span class="grp07">{badges}<span class="t">{time}</span></span></div>
  <div class="l2">{pv}</div></div>
  <div class="end"><span class="acts"><span class="act pin-b">{icon("pin")}</span><span class="act rem-b">{icon("reminder")}</span></span>{count}</div>
</li>"""


# Order as the app sorts it: pinned first, then by last activity.
ROWS_07 = [
    row_07("Juno Park", "23h ago", "Ship it!", AV.format(4), "x", "private", you=True, pinned=True),
    row_07("Tomás Ruiz", "7m ago", "Are you coming Thursday? I saved you a seat", AV.format(2), "bluesky", "private", unread=1),
    row_07("Marisol Vega", "29m ago", "Let's pick this up after my sabbatical!", AV.format(6), "linkedin", "private", you=True, reminder=True),
    row_07("Ines Okafor", "1h ago", "Saved you a zine. Come find me at the market!", AV.format(0), "bluesky", "public", unread=1),
    row_07("Mochi the cat", "3h ago", "I'm stealing your avatar idea", AV.format(1), "x", "private", you=True, hover=True),
    row_07("camerawork", "4h ago", "Sending you the scans tonight", AV.format(7), "mastodon", "private"),
    row_07("Pixel Bot", "5h ago", "more robots please", AV.format(5), "bluesky", "public", you=True),
    row_07("Mima", "2d ago", "Hello from Mima!", mima=True),
]
# The composer is on Conversations too (App.tsx). The title bar's badge counts
# unread conversations: two here.
conversations_07 = page("Conversations", conv_head_07() + '\n<ul class="rows lifted">' + "".join(ROWS_07) + "</ul>", v07=True)
assert '<span class="badge">4</span>' in conversations_07
conversations_07 = conversations_07.replace('<span class="badge">4</span>', '<span class="badge">2</span>')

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


settings_general = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Settings: General (Mima dummy view)</title><link rel="stylesheet" href="app.css"></head>
<body class="card-only"><div class="settings gen">
  <div class="sh"><span class="ttl">Settings</span>{icon('close', 'x')}</div>
  <div class="tabs">{''.join(f'<span class="{"on" if t == "General" else ""}">{t}</span>' for t in SETTINGS_TABS_07)}</div>
  <div class="sbody">
    <section><h3>Appearance</h3>
      <div class="modes"><span>Light</span><span>Dark</span><span class="on">System</span></div></section>
    <section><h3>Accent color</h3>
      <div class="accents">{''.join(accent_card(*a, on=(a[0] == "Ube")) for a in ACCENTS)}</div></section>
    <section><h3>Version</h3>
      <div class="ver"><p>Your version: Mima v0.7.0</p><span class="btn-sm">Check for updates</span></div></section>
  </div>
</div></body></html>"""

for name, html in {"conversations-07": conversations_07, "settings-general": settings_general}.items():
    (HERE / f"{name}.html").write_text(html)
    print("wrote", f"app-shots/{name}.html")
