#!/usr/bin/env python3
"""List the guides and pictures that are behind a Mima release.

    python3 tools/guides_drift.py            # against the Latest desktop release
    python3 tools/guides_drift.py v0.8.0     # against a tag
    python3 tools/guides_drift.py --json

Run it when Mima releases (the `/generate-learn-content` skill does). It lists:

1. each guide in guides-src/guides/ whose `app_version` is older than the tag;
2. each app picture a guide uses (its own or one in a partial it includes)
   whose sidecar `appVersion` is older than the tag, null, or missing;
3. each Learn article that includes a partial a guide also includes, when that
   guide is in list 1 or the partial holds a picture from list 2.

It is a to-do list, not a gate: it always exits 0. Versions are only ever
compared, never guessed. Without a tag (no `gh`, or no access to the private
desktop repo) it says the Latest release is unknown and lists only the
pictures no release vouches for.
"""

import argparse
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "learn-src"))
import includes  # noqa: E402
import md  # noqa: E402

DESKTOP = "mima-social/desktop"
_VERSION = re.compile(r"v?(\d+)\.(\d+)\.(\d+)")
_PICTURE = re.compile(r"\]\((/site-assets/app/[^\s)\"]+)")


def version(value):
    """`0.7.0` or `v0.7.0` as a tuple of numbers; None for anything else."""
    m = _VERSION.fullmatch(value.strip()) if isinstance(value, str) else None
    return tuple(int(n) for n in m.groups()) if m else None


def latest_tag(run=subprocess.run):
    """The Latest desktop release's tag, or None when `gh` cannot say."""
    try:
        done = run(["gh", "release", "view", "-R", DESKTOP, "--json", "tagName"],
                   capture_output=True, text=True, timeout=30)
        return json.loads(done.stdout)["tagName"] if done.returncode == 0 else None
    except (OSError, subprocess.SubprocessError, ValueError, KeyError):
        return None


def _pictures(markdown):
    """App pictures and animations in `markdown`, in order, once each."""
    return list(dict.fromkeys(_PICTURE.findall(markdown)))


def _included(body):
    return list(dict.fromkeys(name for _, name in includes._directives(body)))


def _picture_state(root, picture, tag):
    """Why `picture` needs a look at `tag`, with its recorded version; (None, version) when it is fine."""
    sidecar = root / (picture.lstrip("/") + ".json")
    try:
        recorded = json.loads(sidecar.read_text()).get("appVersion")
    except FileNotFoundError:
        return "no sidecar", None
    except (ValueError, AttributeError):
        return "unverified", None
    if version(recorded) is None:
        return "unverified", None
    if tag and version(recorded) < tag:
        return "older", recorded
    return None, recorded


def report(root, tag):
    """What is behind `tag` in the site tree at `root`. `tag` None (or not a
    version) means the release is unknown: nothing is compared with it."""
    root = pathlib.Path(root)
    partials = root / "content" / "partials"
    at = version(tag)
    out = {"tag": tag if at else None, "guides": [], "pictures": [], "learn": [], "stale": False,
           "checked": {"guides": 0, "pictures": 0}}

    def partial_text(name):
        path = partials / f"{name}.md"
        return path.read_text() if path.is_file() else ""

    guides = []
    for path in sorted((root / "guides-src" / "guides").glob("*.md")):
        meta, body = md.front_matter(path.read_text())
        names = _included(body)
        guides.append({"slug": meta.get("slug") or path.stem, "file": str(path.relative_to(root)),
                       "app_version": meta.get("app_version"), "partials": names,
                       "pictures": _pictures("\n".join([body] + [partial_text(n) for n in names]))})
    out["checked"]["guides"] = len(guides)

    old = set()
    for g in guides:
        if at and (version(g["app_version"]) or (0,)) < at:
            old.add(g["slug"])
            out["guides"].append({"slug": g["slug"], "file": g["file"], "app_version": g["app_version"]})

    behind = {}
    used = dict.fromkeys(p for g in guides for p in g["pictures"])
    out["checked"]["pictures"] = len(used)
    for picture in used:
        why, recorded = _picture_state(root, picture, at)
        if why:
            behind[picture] = why
            out["pictures"].append({"picture": picture, "appVersion": recorded, "why": why,
                                    "guides": sorted(g["slug"] for g in guides if picture in g["pictures"])})

    for path in sorted((root / "learn-src" / "articles").glob("*.md")):
        meta, body = md.front_matter(path.read_text())
        for name in _included(body):
            in_partial = any(p in behind for p in _pictures(partial_text(name)))
            stale = sorted(g["slug"] for g in guides if name in g["partials"] and (g["slug"] in old or in_partial))
            if stale:
                out["learn"].append({"slug": meta.get("slug") or path.stem, "file": str(path.relative_to(root)),
                                     "partial": name, "guides": stale})

    out["stale"] = bool(out["guides"] or out["pictures"] or out["learn"])
    return out


def _count(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"


def text(r):
    """The report in plain words."""
    tag, checked = r["tag"], r["checked"]
    lines = [f"Guides drift report: Mima {tag}" if tag else
             "Guides drift report: Latest release unknown (give a tag, e.g. `tools/guides_drift.py v0.7.0`). "
             "Only pictures with no recorded release are listed.", ""]
    if not r["stale"]:
        scope = f"{_count(checked['guides'], 'guide')} and {_count(checked['pictures'], 'picture')}"
        lines.append(f"Nothing stale: {scope} match {tag}." if tag else
                     f"No unverified pictures ({scope} checked).")
        return "\n".join(lines) + "\n"
    if r["guides"]:
        lines.append(f"Guides older than {tag} ({len(r['guides'])}):")
        lines += [f"  - {g['slug']}: app_version {g['app_version']} ({g['file']})" for g in r["guides"]]
    if r["pictures"]:
        lines.append(f"Pictures in guides that are older or unverified ({len(r['pictures'])}):")
        for p in r["pictures"]:
            state = {"older": f"appVersion {p['appVersion']}", "unverified": "unverified (appVersion is null)",
                     "no sidecar": "unverified (no sidecar)"}[p["why"]]
            lines.append(f"  - {p['picture']}: {state}; used by {', '.join(p['guides'])}")
    if r["learn"]:
        lines.append(f"Learn articles that share a stale guide's steps ({len(r['learn'])}):")
        lines += [f"  - {a['slug']}: includes `{a['partial']}`, shared with {', '.join(a['guides'])} ({a['file']})"
                  for a in r["learn"]]
    return "\n".join(lines) + "\n"


def main(argv=None, out=sys.stdout):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("tag", nargs="?", help="release tag, e.g. v0.7.0 (default: the Latest desktop release)")
    ap.add_argument("--json", action="store_true", help="print the report as JSON")
    ap.add_argument("--root", default=str(ROOT), help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    r = report(args.root, args.tag or latest_tag())
    out.write(json.dumps(r, indent=2) + "\n" if args.json else text(r))
    return 0


if __name__ == "__main__":
    sys.exit(main())
