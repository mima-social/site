"""Animation scenes for app-shots/animate.py.

A scene is a list of steps played in order over the dummy app pages that
build.py writes. Each step shows one view for `ms` milliseconds:

    view   the dummy page (app-shots/<view>.html)
    ms     how long the step lasts
    to     CSS selector in that view; the pointer glides to its centre
    click  True: the pointer clicks when it arrives, at the end of the step
    fade   crossfade from the previous view, in ms (default 200)
    clock  True: the view draws itself. The player calls the view's own
           window.mimaFrame(ms) with the time since the step began, so a view
           can type or stream text (it must be a pure function of ms)
    from   with clock: start the view's clock this many ms in, so the step
           opens on a later moment of the view (default 0)

`size` is the window in CSS px, like the stills in render.sh. `poster_ms` picks
the still shown before the video plays (default: the last frame, so the
poster shows the result). `alt` describes the whole animation in words, for
the sidecar and for whoever writes the guide's alt text. `pointer: False` hides
the pointer in a scene nobody clicks in. A scene that is not the
Mima UI says what it shows in provenance.py (NOT_MIMA).
"""

SCENES = {
    "connect-claude-desktop": {
        "size": (960, 800),
        "fps": 20,
        "start": (0.45, 0.62),  # where the pointer begins, as a fraction of the window
        "alt": "In Mima, the pointer clicks Connect Mima to your agent in the top right. Settings opens on "
               "Connectors with the Local MCP server off. A click on Connect to Claude Desktop turns the "
               "server on and marks Claude Desktop as connected. Back on the News Wall, the header button "
               "reads Mima is connected to your agent.",
        "steps": [
            {"view": "anim-news", "ms": 1900, "to": ".agent-btn", "click": True},
            {"view": "anim-connectors-off", "ms": 2400, "to": '[data-anim="connect-claude"]', "click": True},
            {"view": "anim-connectors-connecting", "ms": 800, "fade": 0},
            {"view": "anim-connectors-done", "ms": 2600, "fade": 150},
            {"view": "anim-connectors-done", "ms": 1500, "to": '[data-anim="close-settings"]', "click": True, "fade": 0},
            {"view": "anim-news-connected", "ms": 2800},
        ],
    },
    # The site's MCP section: a made-up, unbranded chat window (build.py,
    # "AI agent chat"). One view that draws itself from the clock.
    "agent-chat": {
        "size": (780, 600),
        "fps": 20,
        "start": (0.5, 0.5),
        "pointer": False,
        "alt": "In a chat with an AI assistant, the question has just been sent: Over the last week, which of my posts "
               "have done the best on each network? The assistant shows Checking your accounts, says it will get the "
               "accounts and last week's posts from Mima, and shows Used Mima. Its answer streams in as plain text: "
               "a table of the top post on Bluesky, LinkedIn, Mastodon, Substack and X with likes, reposts and replies, "
               "then one short note. The posts and numbers are made up.",
        "steps": [
            # Opens as the question is sent (3.8 s into the page's clock), so no
            # frame is an empty chat. The answer ends at 11.3 s on that clock
            # (window.mimaEnd in agent-chat.html), 7.5 s into the video; the
            # last 5.0 s hold the finished answer, which is also the poster.
            {"view": "agent-chat", "ms": 12500, "clock": True, "from": 3800},
        ],
    },
}
