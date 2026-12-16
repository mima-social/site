#!/usr/bin/env python3
"""Which Mima release each app picture was matched against, and its sidecar.

Every picture in site-assets/app/ has a `<file>.json` sidecar that says where
it came from. Its `appVersion` is the release of mima-social/desktop whose
tag the dummy page was compared with, or null when no release vouches for it.
`tools/guides_drift.py` reads it to find pictures a new release has left behind.

    python3 app-shots/provenance.py <file in site-assets/app> <view>

render.sh runs that after each still; animate.py calls `write_scene`.

The one place versions are set is VIEW_VERSIONS below. Add or change an entry
only after comparing the view's markup and styles with the app's source at
that tag, and looking at the render. Never copy a version forward because a
release shipped: an unlisted view is unverified, which is the honest default.
"""

import datetime
import json
import pathlib
import sys

OUT = pathlib.Path(__file__).resolve().parent.parent / "site-assets" / "app"
DESKTOP = "mima-social/desktop"

# view (app-shots/<view>.html) -> the release it was matched against.
# A view not listed here is unverified (null in its sidecar).
VIEW_VERSIONS = {
    "accounts": "0.8.0",
    "accounts-card": "0.8.0",
    "agent-button": "0.8.1",
    "anim-connectors-connecting": "0.8.1",
    "anim-connectors-done": "0.8.1",
    "anim-connectors-off": "0.8.1",
    "anim-news": "0.8.1",
    "anim-news-connected": "0.8.1",
    "board": "0.8.0",
    "compose": "0.8.0",
    "compose-typed": "0.8.0",
    "connectors-card": "0.8.1",
    "delete-crosspost": "0.8.1",
    "conversations": "0.8.0",
    "conversations-07": "0.8.1",
    "feed": "0.8.0",
    "inbox-summary": "0.8.0",
    "lists-rail": "0.8.1",
    "news-wall": "0.8.1",
    "news-wall-saved": "0.8.1",
    "notifications-card": "0.8.0",
    "omni-reply": "0.8.1",
    "onboard-networks": "0.8.1",
    "post-status": "0.8.1",
    "settings-general": "0.8.1",
    "sort-menu": "0.8.0",
    "substack-wall": "0.8.0",
    "summary": "0.8.0",
    "summary-card": "0.8.0",
    "thread": "0.8.0",
    "timeline-strip": "0.8.0",
    "video-compose": "0.8.0",
    "video-post": "0.8.0",
}


# Views that are not the Mima UI: what they show instead. No release vouches
# for them, so their appVersion is null.
NOT_MIMA = {
    "agent-chat": "a generic, unbranded AI chat window that answers in plain text, with invented posts and "
                  "numbers from app-shots/build.py; it is not the Mima UI and not any real assistant product",
    "agent-people": "a generic, unbranded AI chat window that answers in plain text, about fictional people from "
                    "app-shots/build.py; it is not the Mima UI and not any real assistant product",
}


def view_version(view):
    """The release `view` was matched against, or None (unverified)."""
    return VIEW_VERSIONS.get(view)


def scene_version(views):
    """An animation's release: the one all its views share, else None."""
    versions = {view_version(v) for v in views}
    return versions.pop() if len(versions) == 1 else None


def _shows(views, version):
    """What the pages show, for the sidecar's note."""
    other = [NOT_MIMA[v] for v in views if v in NOT_MIMA]
    return other[0] if other else f"fictional content from app-shots/build.py; {_styles(version)}"


def _styles(version):
    return (f"real Mima UI styles from {DESKTOP}@v{version}" if version
            else f"real Mima UI styles from {DESKTOP}, not matched to a release")


def _now(now=None):
    now = now or datetime.datetime.now(datetime.timezone.utc)
    return now.strftime("%Y-%m-%dT%H:%M:%S.000Z")


def still(view, now=None):
    """The sidecar for a still that render.sh made from app-shots/<view>.html."""
    version = view_version(view)
    return {
        "prompt": f"Origin: rendered by app-shots/render.sh from the dummy page app-shots/{view}.html "
                  f"({_shows([view], version)}).",
        "appVersion": version,
        "createdAt": _now(now),
    }


def scene(name, views, alt, width, height, seconds, now=None):
    """The sidecar for an animation that animate.py made from the scene `name`."""
    version = scene_version(views)
    return {
        "prompt": f"Origin: rendered by app-shots/animate.py from the scene `{name}` in app-shots/scenes.py, "
                  f"played over dummy pages from app-shots/build.py ({_shows(views, version)}).",
        "alt": alt,
        "width": width, "height": height, "seconds": seconds,
        "appVersion": version,
        "createdAt": _now(now),
    }


def write(file_name, sidecar, out=OUT):
    path = pathlib.Path(out) / f"{file_name}.json"
    path.write_text(json.dumps(sidecar, indent=2) + "\n")
    return path


def main(argv):
    if len(argv) != 2:
        sys.exit("usage: provenance.py <file in site-assets/app> <view>")
    file_name, view = argv
    write(file_name, still(view))


if __name__ == "__main__":
    main(sys.argv[1:])
