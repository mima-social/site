# Welcome emails

Source for the emails Mima sends from [Loops](https://loops.so) when someone
signs up (mima-social/site#86). Loops holds the live templates and the sender
name, and this repo cannot reach it. So this folder holds the source, and the
checklist below is the Loops work, written to be copied and pasted.

| File | What it is |
|---|---|
| `site-welcome/index.mjml` | Welcome for the **Newsletter** list: someone signed up on mima.social. One Download button. |
| `app-welcome/index.mjml` | Welcome for the **Product updates** list: someone signed up inside the app, on the phone download sheet or on `/download`. No download link or pitch, three things to try first. Its copy holds whether or not they have installed Mima yet. |
| `dist/mima-site-welcome.zip`, `dist/mima-app-welcome.zip` | The same two templates, zipped the way Loops imports them. Upload these. |
| `drip-outline.md` | **Draft, for the owner to approve:** the emails that follow the app welcome, one feature each. |
| `previews/*.png` | Each template at 600px, at a phone's 390px, and at the narrowest phone's 320px. |
| `src/assets.html`, `src/marks/` | Source for the pictures: the page they are drawn from, and the five network marks as downloaded. |
| `../site-assets/email/` | The pictures the emails load, served from `https://www.mima.social/site-assets/email/`. Each has a `.json` sidecar with its origin and licence. |
| `../tools/email_assets.py` | Draws the pictures, the zips and the previews. |
| `../tests/test_emails.py` | Holds the rules: no download pitch in the app welcome, one pink button in the site welcome, no dashes, pictures present. |

Which list is which, and why there are two, is mima-social/site#84.

## Loops checklist

Do these in order. Steps 2 to 6 need the pictures to be live, so **merge this
pull request first**.

### 1. Before you start

- [ ] This pull request is merged, and
      <https://www.mima.social/site-assets/email/tour.gif> opens in a browser.
- [ ] The **Newsletter** and **Product updates** lists exist in Loops and are
      Public (the owner steps in #84).

### 2. Set the sender name

Loops sets the sender on each email, not once for the account. The fields are
above the email editor: select `>` to show them all
([Sending settings](https://loops.so/docs/creating-emails/sending-settings)).

- [ ] In **Name**, enter `Mima Team` on every email that goes out:
  - [ ] the site welcome (step 3)
  - [ ] the app welcome (step 4)
  - [ ] "Your Mima download link" (Transactional)
  - [ ] the double opt-in confirmation (Transactional), if it is on
  - [ ] any other workflow email that is running
- [ ] Leave **From** as it is unless it is a person's name. `hello` or `team`
      reads well next to "Mima Team".

### 3. Site welcome (Newsletter)

- [ ] Open **Workflows**. Open the welcome workflow you have now, or create one.
- [ ] Set its trigger to **Contact added to list**, choose **Newsletter**, and
      choose **One time**
      ([Triggering workflows](https://loops.so/docs/workflows/triggers)).
- [ ] Select the email node, then **Edit email**. A running workflow must be
      paused first.
- [ ] In the editor panel choose the **Code** styling option. Upload
      `dist/mima-site-welcome.zip` and select **Upload**
      ([Uploading a custom email](https://loops.so/docs/creating-emails/uploading-custom-email)).
- [ ] Fill in the fields above the editor:

  | Field | Text |
  |---|---|
  | Name | `Mima Team` |
  | Subject | `Welcome to Mima` |
  | Preview | `All your socials in one calm place. Here is where to start.` |

### 4. App welcome (Product updates)

- [ ] Create a second workflow. Trigger: **Contact added to list**, list
      **Product updates**, **One time**.
- [ ] **Required:** add an **Audience filter** node before the email, so only
      contacts whose **Source** is `onboarding` (the app's sign-up source) get
      it. Phone-sheet and `/download` sign-ups get no app welcome. See "Who
      gets the app welcome" below.
- [ ] Add an email node, choose **Code**, upload `dist/mima-app-welcome.zip`.
- [ ] Fill in the fields above the editor:

  | Field | Text |
  |---|---|
  | Name | `Mima Team` |
  | Subject | `Three things to try first in Mima` |
  | Preview | `Add a second network, try the Board, and post to several networks at once.` |

- [ ] Check that the old welcome can no longer reach these people: its trigger
      must be the Newsletter list (step 3), not **Contact added**.

### 5. Check both emails

Loops' editor has no phone preview, so the check is a real send
([Preview your email](https://loops.so/docs/sending-first-email#preview-your-email)).

- [ ] In each email, select **Send a preview** (top right) and send it to
      yourself. Open it in Apple Mail, in Gmail on the web, and on a phone.
- [ ] In each one, look for:
  - [ ] the sender reads **Mima Team**
  - [ ] the copy sits in one centred column, about 600px wide on a computer
  - [ ] the banner, the five network logos (Bluesky, LinkedIn, Mastodon,
        Substack, X) and the app picture all load
  - [ ] site welcome: the picture moves through three views once, then stops
        on the News Wall
  - [ ] site welcome: one pink **Download for Mac** button, and it downloads Mima
  - [ ] app welcome: no download link anywhere
  - [ ] **Unsubscribe** at the bottom is a link
- [ ] Fonts: Apple Mail shows Mima's own fonts. Gmail and Outlook show
      Helvetica or Arial. That is expected (see "Fonts").
- [ ] Start both workflows.
- [ ] Sign up once from mima.social and once from inside the app with test
      addresses. Each address gets one welcome, the right one, after it
      confirms.
- [ ] Tick the box on the phone download sheet with a third test address. It
      gets the download-link email and no app welcome.

### 6. If Loops refuses the zip

Loops says custom MJML is supported but recommends its own editor. If the
upload fails, or the result looks wrong, copy the error or a screenshot to
#86. The words are in the `.mjml` files and the pictures are at the URLs
above, so the email can be rebuilt in Loops' editor from the previews.

### Who gets the app welcome

Decided by the owner on 2026-12-16: **app sign-ups only.**

#84 sends three sign-up points to **Product updates**: the app's consent
screen, the phone download sheet's tick, and the `/download` page's tick. The
app welcome goes only to the first. The workflow in step 4 must have an
**Audience filter** on **Source** = `onboarding`, the source the app sends at
Mima 0.8.0 (`src/lib/loops.ts`). mima-social/desktop#2318 rewrites that
screen, so check the value again when it ships.

Phone-sheet sign-ups (source `Mobile download sheet at mima.social 2026.q4`)
and `/download` sign-ups (source `Download page at mima.social 2026.q4`) get
no app welcome: they already have the download-link email.

The copy still never says Mima is open ("Here is where to start when you open
Mima"), so it stays true if the filter is ever missed. A test holds that.

## Decisions in these templates

- **Format: MJML in a zip.** It is the only custom format Loops imports, and
  the file must be named `index.mjml`
  ([Uploading a custom email](https://loops.so/docs/creating-emails/uploading-custom-email)).
  Loops does not take plain HTML.
- **No name in the greeting.** Loops does not send an email when a tag such as
  `{firstName}` has no value, and a fallback cannot be written inside MJML
  ([Personalizing emails](https://loops.so/docs/creating-emails/personalizing-emails#fallback-values)).
  Mima's sign-up forms collect only an address, so a name tag would stop the
  welcome. The only tag is `{unsubscribe_link}`, which Loops requires.
- **Fonts.** The templates ask for the site's fonts first (MimaDisplay for
  headings, MimaUI for text, loaded from www.mima.social), then Avenir Next
  for headings, then Helvetica Neue, Helvetica and Arial. Apple Mail and
  Samsung Mail load web fonts. Gmail, Outlook and Yahoo do not
  ([Font support](https://loops.so/docs/creating-emails/font-support)), so
  those readers see Helvetica or Arial. `_headers` lets other sites' pages
  load the font files, which mail apps need.
- **Layout.** One column, 600px wide, everything centred.
- **Colour.** The site's `DESIGN.md`: lilac ground, a white card, Ube
  hairlines, the lime band to close. Colours and sizes are written on each
  element, not in a style block, because some mail apps drop style blocks. Pink is the Download button and nothing
  else, so the app welcome has no pink. The emails ask mail apps for the light
  theme only.
- **Motion.** The tour GIF plays once, then stops on the News Wall, as
  `DESIGN.md` asks ("Animations play once"); a mail app gives no way to pause
  a GIF. It has no loop block, which readers take as one play. Look in the
  test send (step 5).
- **Phones.** On a screen 480px wide or less the network names hide and the
  tiles shrink to 40px, so the row fits a 320px phone. Mail apps that drop
  the style block keep the names and the 48px tiles.
- **Pictures.** PNG, JPEG and GIF only. Gmail and Outlook do not show SVG or
  WebP. The tour's first frame makes sense alone, because Outlook on Windows
  shows only that frame.
- **LinkedIn's mark, for the owner to confirm.** simple-icons dropped LinkedIn
  in version 14, so that tile's mark comes from 13.21.0 (CC0-1.0 for the file;
  the trademark is LinkedIn's). The landing page already shows LinkedIn's mark
  beside the others. Say on #86 if the email should not.
- **Networks.** Five, in the app's order. Substack shipped in Mima 0.8.0: the
  release notes and `PRODUCT.md` list it, and the connector is in
  mima-social/desktop at the `v0.8.0` tag.
- **Claims.** `PRODUCT.md`. Posting to X and LinkedIn is described as assisted,
  because only the landing page may shorten that. "Mac" appears only beside
  the Download button.

## The pictures

All in `site-assets/email/`. The people and posts in them are made up
(`app-shots/build.py`), and each email says so in a caption.

| File | Shows | Size |
|---|---|---|
| `header.jpg` | The Mima wordmark over the landing page's painted plate | 1200 × 352 |
| `header-a.jpg`, `header-b.jpg` | **For the owner to choose; no template uses them yet.** The wordmark on a pale seam in a diagonal sweep from Ube to lime: A with four of the landing page's squiggles crossing the edges, B with none. `previews/*-600-a.png` and `*-600-b.png` show each in a whole email. Once one is chosen it replaces `header.jpg` | 1200 × 352 |
| `net-bluesky.png`, `net-linkedin.png`, `net-mastodon.png`, `net-substack.png`, `net-x.png` | One network tile each: the mark from simple-icons (CC0-1.0) in the network's own colour. The sidecar gives the version and URL | 112 × 112 |
| `tour.gif` | Three views, each under a strip that names the feature: the News Wall, the composer, Conversations. 9.6 seconds; plays once, then stops on the News Wall. Under 1 MB | 600 × 449 |
| `news-wall-board.jpg` | The tour's first frame as a still: the News Wall in Board view | 1200 × 898 |

The app pictures match Mima 0.8.0. When a release changes how the News Wall,
the composer or Conversations look, re-render them:

```sh
sh app-shots/render.sh           # the app pictures, if the app's look changed
python3 tools/email_assets.py    # the email pictures and the zips
```

## Changing a template

1. Edit `site-welcome/index.mjml` or `app-welcome/index.mjml`. The two share
   one `<mj-head>`: change both.
2. `python3 tools/email_assets.py zips` rebuilds the zips.
3. `python3 tools/email_assets.py previews` redraws `previews/`. Look at them.
4. `python3 -m unittest discover -s tests` must pass.
5. Upload the new zip in Loops (step 3 or 4 above) and send yourself a preview.

The previews come from a small stand-in for the MJML compiler in
`tools/email_assets.py`, because this repo has no npm. They show the design
and the copy. Loops' own preview is the one that counts.
