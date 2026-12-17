"""Tests for the welcome emails (emails/, site-assets/email/, #86).

The templates are sent from Loops, which has no copy in this repo to compare
with, so these tests hold the rules the issue set: who gets a download pitch,
which pictures a template may load, and the standing copy rules.
"""

import contextlib
import io
import json
import re
import shutil
import subprocess
import unittest
import xml.etree.ElementTree as ET
import zipfile

import _paths

EMAILS = _paths.ROOT / "emails"
ASSETS = _paths.ROOT / "site-assets" / "email"
SITE = "https://www.mima.social/"
PINK = "#e0004a"

import email_assets  # noqa: E402  (tools/ is on sys.path through _paths)


def source(name):
    return (EMAILS / name / "index.mjml").read_text()


def body(name):
    """The template without its comments, which hold notes for the owner."""
    return re.sub(r"<!--.*?-->", "", source(name), flags=re.S)


class Templates(unittest.TestCase):
    def test_each_template_is_one_600px_column_the_preview_can_draw(self):
        for name in email_assets.TEMPLATES:
            with self.subTest(name):
                root = ET.fromstring(source(name))
                self.assertEqual(root.find("mj-head/mj-attributes/mj-body").get("width"), "600px")
                for section in root.find("mj-body"):
                    self.assertEqual([c.tag for c in section], ["mj-column"], "one column per section")
                self.assertIn("<title>", email_assets.preview_html(source(name)))

    def test_text_is_centred_everywhere(self):
        for name in email_assets.TEMPLATES:
            with self.subTest(name):
                root = ET.fromstring(source(name))
                self.assertEqual(root.find("mj-head/mj-attributes/mj-text").get("align"), "center")
                self.assertEqual([el.tag for el in root.iter() if el.get("align") not in (None, "center")], [])

    def test_the_site_fonts_come_first_with_safe_fonts_after(self):
        for name in email_assets.TEMPLATES:
            with self.subTest(name):
                attrs = ET.fromstring(source(name)).find("mj-head/mj-attributes")
                self.assertEqual(attrs.find("mj-all").get("font-family"),
                                 "MimaUI, 'Helvetica Neue', Helvetica, Arial, sans-serif")
                display = attrs.find("mj-class[@name='display']").get("font-family")
                self.assertTrue(display.startswith("MimaDisplay, "))
                self.assertTrue(display.endswith("Helvetica, Arial, sans-serif"))

    def test_both_templates_share_one_head(self):
        heads = [re.sub(r"<mj-title>.*?</mj-title>", "", re.search(r"<mj-head>.*</mj-head>", source(n), re.S).group(0))
                 for n in email_assets.TEMPLATES]
        self.assertEqual(heads[0], heads[1])

    def test_the_app_welcome_has_no_download_link_or_pitch(self):
        text = body("app-welcome").lower()
        self.assertNotIn("download", text)
        self.assertNotIn("for mac", text)
        self.assertNotIn(PINK, text, "pink marks the download action only (DESIGN.md, the One Pink Rule)")

    def test_the_site_welcome_has_exactly_one_pink_download_button(self):
        root = ET.fromstring(source("site-welcome"))
        pink = [el for el in root.iter() if PINK in el.attrib.values()]
        self.assertEqual([el.tag for el in pink], ["mj-button"])
        # Tagged like the site's own Download links (#83), so the download
        # page can say this click came from the welcome email. Not
        # `from=email`: that is the emailed download link, which a phone is
        # told to open on its Mac.
        self.assertEqual(pink[0].get("href"), SITE + "download?from=email_welcome")
        self.assertEqual(body("site-welcome").count(PINK), 1)

    def test_the_only_merge_tag_is_the_unsubscribe_link(self):
        # Loops does not send an email whose tag has no value, and a fallback
        # cannot be written in MJML, so a name tag would stop sends to people
        # who gave only an address.
        for name in email_assets.TEMPLATES:
            with self.subTest(name):
                tags = re.findall(r"\{[A-Za-z_:.\[\]]+\}", re.sub(r"<mj-style>.*?</mj-style>", "", body(name), flags=re.S))
                self.assertEqual(tags, ["{unsubscribe_link}"])

    def test_the_network_row_is_the_five_shipped_networks_in_the_apps_order(self):
        for name in email_assets.TEMPLATES:
            with self.subTest(name):
                self.assertEqual(re.findall(r"email/net-(\w+)\.png", source(name)),
                                 ["bluesky", "linkedin", "mastodon", "substack", "x"])

    def test_the_network_row_fits_a_320px_phone(self):
        # Review round 2: at 320px the row of five tiles was 290px wide in a
        # 256px column, so both emails scrolled sideways by 34px (measured on
        # MJML 4.16.1's output in Chrome). On phones the names hide, so the
        # row is five tiles, each its width plus its cell's side padding.
        for name in email_assets.TEMPLATES:
            with self.subTest(name):
                src = source(name)
                phone = re.search(r"@media only screen and \(max-width: 480px\) \{(.*?)\n      \}", src, re.S).group(1)
                pad = re.search(r"\.nets td \{ padding: 0 (\d+)px !important; \}", phone)
                img = re.search(r"\.nets img \{ width: (\d+)px !important; height: (\d+)px !important; \}", phone)
                section = next(s for s in ET.fromstring(src).find("mj-body") if "net-bluesky.png" in ET.tostring(s, encoding="unicode"))
                gutter = int(re.findall(r"(\d+)px", section.get("padding"))[1])
                tiles = len(re.findall(r"email/net-\w+\.png", src))
                tile = int(img.group(1)) if img else 48
                cell = int(pad.group(1)) if pad else 7
                self.assertEqual(tiles, 5)
                if img:
                    self.assertEqual(img.group(1), img.group(2), "square tiles")
                self.assertLessEqual(tiles * (tile + 2 * cell), 320 - 2 * gutter)

    def test_the_app_welcome_is_true_before_mima_is_installed(self):
        # Review round 2: Product updates also gets the phone sheet's and the
        # /download page's sign-ups (#84), who may not have Mima yet. So the
        # app welcome must not say the reader has it open.
        text = re.sub(r"\s+", " ", body("app-welcome")).lower()
        for claim in ("open already", "you have mima", "already open", "you've installed", "you have installed"):
            with self.subTest(claim):
                self.assertFalse(claim in text, f"the app welcome says {claim!r}")

    def test_every_link_goes_somewhere_known(self):
        allowed = {SITE, SITE + "download?from=email_welcome", SITE + "guides/?from=email_app_welcome",
                   "https://discord.gg/KE3utP26kG", "{unsubscribe_link}"}
        for name in email_assets.TEMPLATES:
            with self.subTest(name):
                self.assertLessEqual(set(re.findall(r'href="([^"]+)"', body(name))), allowed)
        self.assertTrue((_paths.ROOT / "guides" / "index.html").exists())

    def test_download_and_guide_links_say_which_email_they_are_in(self):
        tags = {"site-welcome": "email_welcome", "app-welcome": "email_app_welcome"}
        seen = 0
        for name, tag in tags.items():
            for href in re.findall(r'href="([^"]+)"', body(name)):
                if re.match(re.escape(SITE) + r"(download|guides)\b", href):
                    seen += 1
                    with self.subTest(name, href=href):
                        self.assertTrue(href.endswith("?from=" + tag), href)
        self.assertEqual(seen, 2)

    def test_every_picture_is_in_site_assets_email_with_a_sidecar(self):
        for name in email_assets.TEMPLATES:
            for url in re.findall(r'src="([^"]+)"', source(name)):
                with self.subTest(name=name, url=url):
                    self.assertTrue(url.startswith(SITE + "site-assets/email/"), "absolute, on www.mima.social")
                    self.assertNotRegex(url, r"\.(svg|webp)$", "Gmail and Outlook do not show these")
                    path = _paths.ROOT / url[len(SITE):]
                    self.assertTrue(path.exists(), f"{path} is missing")
                    self.assertTrue(json.loads((path.parent / (path.name + ".json")).read_text())["prompt"])

    def test_every_picture_says_what_it_shows_or_is_decoration(self):
        for name in email_assets.TEMPLATES:
            root = ET.fromstring(source(name))
            for image in root.find("mj-body").iter("mj-image"):
                with self.subTest(name=name, src=image.get("src")):
                    self.assertTrue(image.get("alt"))
                    if "/header." not in image.get("src"):
                        self.assertIn("made up", image.get("alt"))
            self.assertIn("The people and posts are made up.", body(name))


class Loops(unittest.TestCase):
    """What Loops does to an uploaded zip (#86, the owner's import on 2026-12-17)."""

    # Loops reads every {...} in index.mjml as a merge tag and does not send an
    # email whose tag has no value. A CSS rule in <mj-style> (`.x { ... }`) is
    # read as a tag too, so the import reported "missing variables". Only real
    # Loops tags may hold braces, anywhere in the file, comments included.
    LOOPS_TAGS = ("{unsubscribe_link}",)

    def test_the_only_braces_are_loops_tags(self):
        for name in email_assets.TEMPLATES:
            with self.subTest(name):
                text = source(name)
                for tag in self.LOOPS_TAGS:
                    text = text.replace(tag, "")
                stray = [m.start() for m in re.finditer(r"[{}]", text)]
                self.assertEqual(stray, [], "a brace that is not a Loops tag: Loops reads it as a missing variable")

    def test_pictures_are_in_the_zip_under_img_and_linked_relatively(self):
        # Loops hosts the pictures in the zip's img/ folder and rewrites each
        # path to its own URL. It does not document absolute picture URLs, and
        # the owner's import showed them broken.
        for name in email_assets.TEMPLATES:
            srcs = re.findall(r'src="([^"]+)"', body(name))
            self.assertTrue(srcs)
            with zipfile.ZipFile(EMAILS / "dist" / f"mima-{name}.zip") as z:
                for src in srcs:
                    with self.subTest(name=name, src=src):
                        self.assertRegex(src, r"^img/[\w.-]+\.(png|jpg|gif)$")
                        self.assertEqual(z.read(src), (ASSETS / src[4:]).read_bytes())
                self.assertEqual(sorted(n for n in z.namelist() if n.startswith("img/")), sorted(set(srcs)),
                                 "the zip holds exactly the pictures the template uses")


class Copy(unittest.TestCase):
    FILES = [EMAILS / "site-welcome" / "index.mjml", EMAILS / "app-welcome" / "index.mjml",
             EMAILS / "drip-outline.md", EMAILS / "README.md"]

    def test_no_em_or_en_dashes(self):
        for path in self.FILES:
            with self.subTest(path.name):
                self.assertNotRegex(path.read_text(), "[\u2014\u2013]")

    def test_no_ai_reassurance_and_no_unshipped_claims(self):
        banned = ("no ai", "without ai", "turn it on", "what's human", "own key", "api key", "windows", "linux",
                  "telegram", "mute", "instant", "open source", "nothing leaves")
        for name in email_assets.TEMPLATES:
            text = body(name).lower()
            for phrase in banned:
                with self.subTest(name=name, phrase=phrase):
                    self.assertNotIn(phrase, text)

    def test_x_and_linkedin_posting_is_described_as_assisted(self):
        # PRODUCT.md: only index.html may say "post to every network".
        for name in email_assets.TEMPLATES:
            with self.subTest(name):
                self.assertIn("For X and LinkedIn, it opens their composer with your post filled in", body(name))
                self.assertNotIn("every network", body(name))

    def test_the_sender_is_mima_team(self):
        for name in email_assets.TEMPLATES:
            with self.subTest(name):
                self.assertIn("Sender name: Mima Team", source(name))
                self.assertRegex(body(name), r">Mima Team</span>")


class Assets(unittest.TestCase):
    def test_the_gif_is_a_gif_under_a_megabyte(self):
        data = (ASSETS / "tour.gif").read_bytes()
        self.assertEqual(data[:6], b"GIF89a")
        self.assertLess(len(data), 1_000_000)
        self.assertEqual(json.loads((ASSETS / "tour.gif.json").read_text())["bytes"], len(data))

    def test_the_gif_plays_once_then_stops(self):
        # Review round 2, owner's decision (2026-12-16): DESIGN.md says
        # animations play once, and a mail app gives no pause button. A GIF
        # with no NETSCAPE2.0 block plays once; with one, a count of 0 is
        # forever and N repeats N more times.
        data = (ASSETS / "tour.gif").read_bytes()
        self.assertFalse(b"NETSCAPE2.0" in data, "a NETSCAPE2.0 block makes it repeat")
        self.assertFalse(b"ANIMEXTS1.0" in data, "a ANIMEXTS1.0 block makes it repeat")
        self.assertEqual(email_assets.REPEATS, 0)
        self.assertEqual(json.loads((ASSETS / "tour.gif.json").read_text())["plays"], 1)

    @unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
    def test_the_gif_stops_on_a_clean_news_wall(self):
        # A finite GIF rests on its last frame, so that frame must be the
        # first view, whole, and not part of a fade.
        def frame(select):
            return subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(ASSETS / "tour.gif"), "-vf", select,
                                   "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                  check=True, capture_output=True).stdout
        first = frame("select=eq(n\\,0)")
        last = frame("reverse")
        self.assertEqual(len(first), len(last))
        mean = sum(abs(a - b) for a, b in zip(first, last)) / len(first)
        self.assertLess(mean, 1.0, f"last frame differs from the first by {mean:.1f} a channel")

    def test_logo_sidecars_name_their_source_and_licence(self):
        for name, (version, brand, _) in email_assets.MARKS.items():
            with self.subTest(name):
                self.assertTrue((EMAILS / "src" / "marks" / f"{name}.svg").exists())
                side = json.loads((ASSETS / f"net-{name}.png.json").read_text())
                self.assertIn(f"simple-icons@{version}/icons/{name}.svg", side["prompt"])
                self.assertIn("CC0-1.0", side["license"])
                self.assertIn(brand, side["license"])

    def test_nothing_in_the_folder_lacks_a_sidecar(self):
        for path in ASSETS.iterdir():
            if path.suffix != ".json":
                with self.subTest(path.name):
                    self.assertTrue((ASSETS / (path.name + ".json")).exists())

    def test_the_owners_banner_a_is_the_live_header(self):
        # The owner chose variant A (2026-12-16): header-a.jpg is the live
        # header.jpg, and B and its previews are gone.
        self.assertEqual((ASSETS / "header-a.jpg").read_bytes(), (ASSETS / "header.jpg").read_bytes())
        for side in ("header.jpg.json", "header-a.jpg.json"):
            with self.subTest(side):
                data = json.loads((ASSETS / side).read_text())
                self.assertIn("a=header", data["prompt"])
                self.assertIn("squiggles", data["prompt"])
                self.assertEqual(data["alt"], "Mima")
        self.assertFalse((ASSETS / "header-b.jpg").exists())
        self.assertEqual(sorted(p.name for p in (EMAILS / "previews").glob("*-b.png")), [])
        for name in email_assets.TEMPLATES:
            with self.subTest(name):
                self.assertEqual(re.findall(r'src="[^"]*/(header[^"/]*)"', source(name)), ["header.jpg"])

    def test_the_banner_is_sprayed_clouds_in_ube_and_lime(self):
        # The owner: "the gradient is very mechanical ... make it more
        # organic". Like the site's plate (assets/plates/background.webp):
        # irregular sprayed clouds from the edges, not a straight sweep, and
        # purple and lime only, no hot pink.
        page = (EMAILS / "src" / "assets.html").read_text().lower()
        css = re.search(r"/\* banner.*?\*/(.*?)/\* tour frame", page, re.S).group(1)
        self.assertNotIn("linear-gradient", css)
        for pink in ("#ff0054", "#e0004a", "#ff7ab0", "#c4003f"):
            self.assertNotIn(pink, page)
        banner = re.search(r'<div class="header">(.*?)</div>', page, re.S).group(1)
        for part in ("fedisplacementmap", "feturbulence", "fegaussianblur"):
            self.assertIn(part, page)
        self.assertIn("filter=\"url(#spray", banner)
        self.assertNotIn("class=\"spark\"", banner, "the lone tick is gone")

    def test_variant_a_uses_the_sites_own_squiggles(self):
        page = (EMAILS / "src" / "assets.html").read_text()
        site = (_paths.ROOT / "index.html").read_text()
        used = re.findall(r'<symbol id="(sq-\w+)"[^>]*>(.*?)</symbol>', page, re.S)
        self.assertGreaterEqual(len(used), 3)
        for sid, body_ in used:
            with self.subTest(sid):
                self.assertIn(f'<symbol id="{sid}"', site)
                self.assertIn(body_.strip(), site, "the same path as index.html")

    def test_the_tour_names_each_feature_it_shows(self):
        self.assertEqual(list(email_assets.tour_labels()), list(email_assets.TOUR))
        self.assertEqual(json.loads((ASSETS / "tour.gif.json").read_text())["captions"],
                         list(email_assets.tour_labels().values()))


class CommandLine(unittest.TestCase):
    """`--help` and a mistyped word must not redraw anything: the pictures
    are not the same bytes on every run."""

    def run_main(self, argv):
        calls = []
        names = ("pictures", "zips", "previews", "headers")
        saved = {n: getattr(email_assets, n) for n in names}
        for n in names:
            setattr(email_assets, n, lambda n=n: calls.append(n))
        try:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                try:
                    email_assets.main(argv)
                    code = 0
                except SystemExit as e:
                    code = e.code
        finally:
            for n, f in saved.items():
                setattr(email_assets, n, f)
        return code, calls

    def test_help_prints_and_draws_nothing(self):
        for flag in ("--help", "-h"):
            with self.subTest(flag):
                self.assertEqual(self.run_main([flag]), (0, []))

    def test_an_unknown_argument_is_an_error_and_draws_nothing(self):
        for argv in (["zip"], ["--nope"], ["zips", "previews"]):
            with self.subTest(argv):
                code, calls = self.run_main(argv)
                self.assertEqual((code, calls), (2, []))

    def test_each_command_runs_only_its_own_steps(self):
        self.assertEqual(self.run_main([]), (0, ["pictures", "zips"]))
        self.assertEqual(self.run_main(["zips"]), (0, ["zips"]))
        self.assertEqual(self.run_main(["previews"]), (0, ["previews"]))
        self.assertEqual(self.run_main(["headers"]), (0, ["headers"]))


class Zips(unittest.TestCase):
    def test_each_zip_holds_exactly_the_template_as_index_mjml(self):
        # Loops imports a zip whose MJML file is named index.mjml.
        for name in email_assets.TEMPLATES:
            with self.subTest(name):
                with zipfile.ZipFile(EMAILS / "dist" / f"mima-{name}.zip") as z:
                    self.assertEqual(z.namelist(), ["index.mjml"])
                    self.assertEqual(z.read("index.mjml"), (EMAILS / name / "index.mjml").read_bytes(),
                                     "run python3 tools/email_assets.py zips")


if __name__ == "__main__":
    unittest.main()
