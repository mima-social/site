#!/usr/bin/env python3
"""Pictures and import files for the welcome emails (emails/README.md, #86).

    python3 tools/email_assets.py            # pictures, then the Loops zips
    python3 tools/email_assets.py zips       # only the zips (no Chrome needed)
    python3 tools/email_assets.py previews   # emails/previews/*.png, to look at a template
    python3 tools/email_assets.py headers    # only the banner (header.jpg and header-a.jpg)

Pictures go to site-assets/email/, each with a `.json` sidecar that says where
it came from. They are drawn from emails/src/assets.html in headless Chrome,
so a re-run gives the same pictures. Needs Google Chrome, ffmpeg and sips
(macOS). The tour's app pictures are the ones in site-assets/app/, so run
`sh app-shots/render.sh` first when the app's look has changed.

The zips go to emails/dist/: one per template, holding its `index.mjml` and,
in `img/`, every picture it uses, the shape Loops imports
(https://loops.so/docs/creating-emails/uploading-custom-email). Loops hosts
those pictures itself and rewrites each `img/...` path to its own URL.

The previews are drawn by `preview_html` below, a small stand-in for the MJML
compiler that knows only the tags these templates use. This repo has no npm,
so they show the design and the copy, not Loops' exact HTML: the check that
counts is Loops' own preview and a test send (emails/README.md).
"""

import argparse
import datetime
import functools
import http.server
import importlib.util
import json
import math
import pathlib
import re
import subprocess
import sys
import tempfile
import threading
import xml.etree.ElementTree as ET
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
EMAILS = ROOT / "emails"
OUT = ROOT / "site-assets" / "email"
DIST = EMAILS / "dist"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

TEMPLATES = ("site-welcome", "app-welcome")

# The banner is the variant the owner chose on #87 (2026-12-16), "A": it is
# drawn once and saved as header.jpg, which the templates load, and as
# header-a.jpg, the name it was chosen under.
HEADER_NAMES = ("header.jpg", "header-a.jpg")

# name -> (simple-icons version, brand, colour of the tile)
MARKS = {
    "bluesky": ("16.40.0", "Bluesky", "#1185fe"),
    "linkedin": ("13.21.0", "LinkedIn", "#0a66c2"),
    "mastodon": ("16.40.0", "Mastodon", "#6364ff"),
    "substack": ("16.40.0", "Substack", "#ff6719"),
    "x": ("16.40.0", "X", "#0f0f0f"),
}

# The tour, in order: an app picture and the Mima release it was matched
# against (app-shots/provenance.py). The labels are in emails/src/assets.html.
TOUR = ("board", "compose", "conversations")
HOLD, FADE, FPS = 3.0, 0.4, 8
# How many times the tour repeats after its first play. 0: it plays once and
# stops on the News Wall, as DESIGN.md asks ("Animations play once"), and a
# mail app gives no way to pause it. ffmpeg then writes no NETSCAPE2.0 block,
# which every reader takes as one play.
REPEATS = 0
GIF_WIDTH = 600
GIF_LIMIT = 1_000_000

ALT = {
    "tour.gif": "Three views of Mima, one after another. The News Wall as a board of posts from five networks. "
                "The composer with a post typed in and five networks selected. Conversations: a list of messages, "
                "mentions and replies. The people and posts are made up.",
    "news-wall-board.jpg": "Mima's News Wall in Board view: three columns of posts from Bluesky, LinkedIn, Mastodon, "
                           "Substack and X, with the composer under them. The people and posts are made up.",
    "header.jpg": "Mima",
    "rln-signature.png": "RL Nabors",
}


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def sidecar(name, data):
    (OUT / (name + ".json")).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def tour_labels():
    """The feature name burned into each tour frame, read from the source page."""
    src = (EMAILS / "src" / "assets.html").read_text()
    block = re.search(r"const TOUR = \{(.*?)\};", src, re.S).group(1)
    return dict(re.findall(r'(\w+): "([^"]+)"', block))


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    handler = functools.partial(Quiet, directory=str(ROOT))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def shoot(base, query, width, height, png, scale=2):
    """Screenshot emails/src/assets.html?<query> at width x height CSS px."""
    for attempt in range(3):
        subprocess.run([
            CHROME, "--headless=new", "--hide-scrollbars", f"--force-device-scale-factor={scale}",
            "--default-background-color=00000000", f"--window-size={width},{height}",
            "--virtual-time-budget=5000", f"--screenshot={png}",
            f"{base}/emails/src/assets.html?{query}",
        ], check=True, capture_output=True)
        if pathlib.Path(png).exists():
            return
    raise SystemExit(f"Chrome made no picture for {query}")


def jpeg(png, out, quality=84):
    subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", str(quality), str(png), "--out", str(out)],
                   check=True, capture_output=True)


def app_version():
    """The release every tour view was matched against, or None."""
    spec = importlib.util.spec_from_file_location("provenance", ROOT / "app-shots" / "provenance.py")
    provenance = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(provenance)
    versions = {provenance.view_version("compose-typed" if v == "compose" else v) for v in TOUR}
    return versions.pop() if len(versions) == 1 else None


def headers(base=None):
    """The banner, at 2x: header.jpg, and the same bytes as header-a.jpg."""
    OUT.mkdir(parents=True, exist_ok=True)
    server = None if base else serve()
    base = base or f"http://127.0.0.1:{server.server_address[1]}"
    with tempfile.TemporaryDirectory() as tmp:
        png = pathlib.Path(tmp) / "header.png"
        shoot(base, "a=header", 600, 176, png)
        jpeg(png, OUT / "header.jpg", 88)
    (OUT / "header-a.jpg").write_bytes((OUT / "header.jpg").read_bytes())
    for name in HEADER_NAMES:
        sidecar(name, {
            "prompt": "Origin: drawn by tools/email_assets.py from emails/src/assets.html?a=header. The banner the "
                      "owner chose on #87 (variant A, 2026-12-16; header.jpg and header-a.jpg are the same picture). "
                      "The Mima wordmark (site-assets/icons/sprites.svg#logo) in ink on a pale lilac middle, with "
                      "sprayed clouds of Ube (a-300 to a-700) and lime bleeding in from the edges, in the manner of "
                      "the site's painted plate (assets/plates/background.webp), drawn with SVG noise filters. Four "
                      "of the landing page's doodle squiggles (MLoop, SimpleHoop, DoubleLoop, Repeat; the sq-* "
                      "symbols in index.html) sit in the clouds, crossing the edges.",
            "alt": ALT["header.jpg"],
            "createdAt": now(),
        })
        print(f"site-assets/email/{name}")
    if server:
        server.shutdown()


def pictures():
    OUT.mkdir(parents=True, exist_ok=True)
    server = serve()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    version = app_version()
    matched = f"matched to mima-social/desktop@v{version}" if version else "not matched to a release"
    labels = tour_labels()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)

        for name, (icons, brand, colour) in MARKS.items():
            shoot(base, f"a=tile&n={name}", 56, 56, OUT / f"net-{name}.png")
            sidecar(f"net-{name}.png", {
                "prompt": f"Origin: the {brand} mark from the simple-icons npm package, version {icons}, "
                          f"icons/{name}.svg (https://cdn.jsdelivr.net/npm/simple-icons@{icons}/icons/{name}.svg), "
                          f"kept unchanged in emails/src/marks/{name}.svg. Drawn by tools/email_assets.py from "
                          f"emails/src/assets.html?a=tile&n={name} as a 56px tile at 2x: "
                          + ("the whole mark in LinkedIn blue on white, filling the tile."
                             if name == "linkedin" else f"the mark in white on {brand}'s colour, {colour}."),
                "license": f"CC0-1.0 (simple-icons {icons}). The licence covers the SVG file, not the {brand} "
                           "trademark, which belongs to its owner."
                           + (" simple-icons 14.0.0 removed this icon (its release notes list LinkedIn under "
                              "'removed icons', #11380), so the file comes from 13.21.0. Whether to keep showing "
                              "the mark is the site owner's decision." if name == "linkedin" else ""),
                "retrievedAt": "2026-12-13",
            })

        headers(base)

        frames = []
        for view in TOUR:
            png = tmp / f"{view}.png"
            shoot(base, f"a=frame&v={view}", 600, 449, png)
            frames.append(png)

        jpeg(frames[0], OUT / "news-wall-board.jpg")
        sidecar("news-wall-board.jpg", {
            "prompt": f"Origin: drawn by tools/email_assets.py from emails/src/assets.html?a=frame&v=board: "
                      f"site-assets/app/board.webp (app-shots/board.html, {matched}) under a strip that names the "
                      "feature. Fictional people and posts from app-shots/build.py.",
            "appVersion": version,
            "alt": ALT["news-wall-board.jpg"],
            "caption": labels["board"],
            "createdAt": now(),
        })

        # Each frame holds, then fades into the next; the last fades back into
        # the first, so the tour ends where it began. The GIF ends on
        # one clean frame of the first view after that fade, which is where it
        # rests once it has played. The first frame stands alone: Outlook on
        # Windows shows only that one.
        # Every input lasts HOLD + FADE and each fade starts HOLD after the
        # one before, so a view is on screen for HOLD seconds, fades included.
        inputs, chain = [], []
        for png in frames + frames[:1]:
            inputs += ["-loop", "1", "-t", str(HOLD + FADE), "-i", str(png)]
        last = "0:v"
        for i in range(1, len(frames) + 1):
            chain.append(f"[{last}][{i}:v]xfade=transition=fade:duration={FADE}:offset={HOLD * i:.2f}[x{i}]")
            last = f"x{i}"
        # The last fade ends at HOLD * len(frames) + FADE. Keep one frame past
        # the first frame at or after that, so the GIF stops on the first view
        # whole and not on a blend (tests/test_emails.py compares them).
        count = math.ceil((HOLD * len(frames) + FADE) * FPS) + 1
        seconds = count / FPS
        chain.append(f"[{last}]fps={FPS},trim=end_frame={count},scale={GIF_WIDTH}:-1:flags=lanczos,split[a][b]")
        chain.append("[a]palettegen=max_colors=128:stats_mode=diff[p]")
        chain.append("[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle")
        gif = OUT / "tour.gif"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(chain),
                        "-loop", str(REPEATS or -1), str(gif)], check=True)
        size = gif.stat().st_size
        if size > GIF_LIMIT:
            raise SystemExit(f"tour.gif is {size:,} bytes, over the {GIF_LIMIT:,} limit: lower GIF_WIDTH or FPS")
        sidecar("tour.gif", {
            "prompt": "Origin: made by tools/email_assets.py with ffmpeg from three frames drawn from "
                      "emails/src/assets.html?a=frame: site-assets/app/board.webp, app-shots/compose-typed.html and "
                      f"site-assets/app/conversations.webp ({matched}), each under a strip that names the feature. "
                      "Fictional people and posts from app-shots/build.py. No screen recording.",
            "appVersion": version,
            "alt": ALT["tour.gif"],
            "captions": [labels[v] for v in TOUR],
            "width": GIF_WIDTH,
            "seconds": round(seconds, 1),
            "plays": REPEATS + 1,
            "bytes": size,
            "createdAt": now(),
        })
        print(f"tour.gif: {size:,} bytes, {seconds:.1f} s, plays {REPEATS + 1} time(s)")
    server.shutdown()


def pictures_in(mjml):
    """The pictures a template loads, as their paths in the zip (img/...)."""
    return list(dict.fromkeys(re.findall(r'src="(img/[^"]+)"', mjml)))


def zips():
    """One zip per template, the shape Loops imports: index.mjml, and in img/
    each picture the template loads, copied from site-assets/email/. Fixed
    dates, so a re-run with the same files gives the same bytes."""
    DIST.mkdir(exist_ok=True)

    def entry(path, data, z):
        info = zipfile.ZipInfo(path, date_time=(2026, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o644 << 16
        z.writestr(info, data)

    for name in TEMPLATES:
        mjml = (EMAILS / name / "index.mjml").read_text()
        with zipfile.ZipFile(DIST / f"mima-{name}.zip", "w") as z:
            entry("index.mjml", mjml.encode(), z)
            for path in pictures_in(mjml):
                picture = OUT / path[len("img/"):]
                if not picture.exists():
                    raise SystemExit(f"{name} loads {path}, but site-assets/email/{picture.name} is missing")
                entry(path, picture.read_bytes(), z)
        print(f"emails/dist/mima-{name}.zip")


SITE = "https://www.mima.social/"
PREVIEWS = EMAILS / "previews"
WIDTHS = (600, 390, 320)


def _inner(el):
    """An element's content as HTML: its text and children, as written."""
    return (el.text or "") + "".join(ET.tostring(c, encoding="unicode", method="html") for c in el)


def _css(pairs):
    return ";".join(f"{k}:{v}" for k, v in pairs if v)


def preview_html(mjml, base=""):
    """The template as plain HTML, close to what MJML makes of it. Pictures
    (img/..., which Loops hosts) and anything on www.mima.social are read from
    this checkout (under `base`) instead, so a preview needs no network."""
    root = ET.fromstring(mjml)
    head, body = root.find("mj-head"), root.find("mj-body")
    defaults, classes = {}, {}
    for el in head.find("mj-attributes"):
        (classes.setdefault(el.get("name"), {}) if el.tag == "mj-class" else defaults.setdefault(el.tag, {})).update(el.attrib)

    def attrs(el):
        got = dict(defaults.get("mj-all", {}))
        got.update(defaults.get(el.tag, {}))
        got.update(classes.get(el.get("mj-class"), {}))
        got.update(el.attrib)
        return got

    def block(el):
        a = attrs(el)
        pad, align = a.get("padding", "0"), a.get("align", "center")
        if el.tag == "mj-text":
            style = _css([("padding", pad), ("text-align", align), ("color", a.get("color")),
                          ("font-family", a.get("font-family")), ("font-size", a.get("font-size")),
                          ("font-weight", a.get("font-weight")), ("line-height", a.get("line-height")),
                          ("letter-spacing", a.get("letter-spacing"))])
            return f'<div class="{a.get("css-class", "")}"><div style="{style}">{_inner(el)}</div></div>'
        if el.tag == "mj-image":
            img = (f'<img src="{a["src"]}" alt="{a.get("alt", "")}" style="display:block;margin:0 auto;height:auto;'
                   f'width:{a["width"]};max-width:100%;box-sizing:border-box;border:{a.get("border", "0")};'
                   f'border-radius:{a.get("border-radius", "0")}">')
            if a.get("href"):
                img = f'<a href="{a["href"]}">{img}</a>'
            return f'<div class="{a.get("css-class", "")}" style="padding:{pad}">{img}</div>'
        if el.tag == "mj-button":
            style = _css([("display", "inline-block"), ("text-decoration", "none"), ("background", a["background-color"]),
                          ("color", a["color"]), ("font-family", a.get("font-family")), ("font-size", a.get("font-size")),
                          ("font-weight", a.get("font-weight")), ("line-height", a.get("line-height")),
                          ("padding", a.get("inner-padding", "10px 25px")), ("border-radius", a.get("border-radius"))])
            return f'<div style="padding:{pad};text-align:{align}"><a href="{a["href"]}" style="{style}">{_inner(el)}</a></div>'
        if el.tag == "mj-divider":
            return f'<div style="padding:{pad}"><p style="margin:0;border-top:{a["border-width"]} solid {a["border-color"]}"></p></div>'
        if el.tag == "mj-spacer":
            return f'<div style="height:{a.get("height", "20px")}"></div>'
        raise SystemExit(f"preview_html does not know <{el.tag}>: add it, or use a tag it knows")

    sections = []
    for section in body:
        a = attrs(section)
        style = _css([("background", a.get("background-color")), ("padding", a.get("padding")),
                      ("border-radius", a.get("border-radius")), ("overflow", "hidden")])
        sections.append(f'<div style="{style}">' + "".join(block(el) for col in section for el in col) + "</div>")

    # <mj-font> links a stylesheet on www.mima.social; read this checkout's copy.
    fonts = "".join((ROOT / el.get("href")[len(SITE):]).read_text() for el in head.iter("mj-font")
                    if el.get("href", "").startswith(SITE))
    width = defaults["mj-body"]["width"]
    page = (f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            f'<title>{head.findtext("mj-title")}</title><style>body{{margin:0;background:{defaults["mj-body"]["background-color"]}}}'
            f'{fonts}{head.findtext("mj-style") or ""}</style><body><div style="max-width:{width};margin:0 auto">{"".join(sections)}</div></body></html>')
    page = page.replace('src="img/', f'src="{SITE}site-assets/email/')
    return page.replace(SITE, base + "/")


def previews():
    """Each template at 600px, at a phone's 390px and at 320px, as PNGs for the pull request."""
    PREVIEWS.mkdir(exist_ok=True)
    server = serve()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    with tempfile.TemporaryDirectory(dir=EMAILS) as tmp:
        tmp = pathlib.Path(tmp)
        rel = tmp.relative_to(ROOT)

        def shot(name, width, png):
            # Headless Chrome will not make a window as narrow as a phone, so
            # the email sits in an iframe of that width (as app-shots/phone.html
            # does). The frame page reports the email's height in its title.
            (tmp / "frame.html").write_text(
                f'<!doctype html><body style="margin:0;background:#f8f4fa"><iframe src="{name}.html" '
                f'style="display:block;margin:0 auto;border:0;width:{width}px;height:100px"></iframe><script>const f=document.querySelector("iframe");'
                'f.onload=()=>{const h=f.contentDocument.documentElement.scrollHeight;f.style.height=h+"px";document.title="h="+h}</script>')
            dom = subprocess.run([CHROME, "--headless=new", "--virtual-time-budget=8000", "--dump-dom",
                                  f"{base}/{rel}/frame.html"], check=True, capture_output=True, text=True).stdout
            height = int(re.search(r"<title>h=(\d+)", dom).group(1))
            subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", "--force-device-scale-factor=1",
                            f"--window-size={max(width, 500)},{height}", "--virtual-time-budget=8000",
                            f"--screenshot={png}", f"{base}/{rel}/frame.html"], check=True, capture_output=True)
            if width < 500:
                # sips crops about the centre, where the frame sits.
                subprocess.run(["sips", "--cropToHeightWidth", str(height), str(width), str(png)],
                               check=True, capture_output=True)
            print(f"emails/previews/{png.name}: {width} x {height}")

        for name in TEMPLATES:
            mjml = (EMAILS / name / "index.mjml").read_text()
            (tmp / f"{name}.html").write_text(preview_html(mjml, base))
            for width in WIDTHS:
                shot(name, width, PREVIEWS / f"{name}-{width}.png")
    server.shutdown()


def main(argv=None):
    """Reads the command line before anything is drawn: `--help` and a word
    this tool doesn't know print and exit, and leave every file as it was."""
    parser = argparse.ArgumentParser(
        description="Pictures and import files for the welcome emails (emails/README.md).")
    parser.add_argument("what", nargs="?", choices=("zips", "previews", "headers"),
                        help="zips: only the Loops zips. previews: only emails/previews/*.png. "
                             "headers: only the banner. "
                             "Neither: the pictures, then the zips.")
    what = parser.parse_args(argv).what
    if what == "previews":
        return previews()
    if what == "headers":
        return headers()
    if what is None:
        pictures()
    zips()


if __name__ == "__main__":
    sys.exit(main())
