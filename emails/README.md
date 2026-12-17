# Welcome emails

Source for the emails Mima sends from [Loops](https://loops.so) when someone
signs up (mima-social/site#86). Loops holds the live templates and the sender
name, and this repo cannot reach it. So this folder holds the source, and the
checklist below is the Loops work, written to be copied and pasted.

| File | What it is |
|---|---|
| `site-welcome/index.mjml` | Welcome for the **Newsletter** list: someone signed up on mima.social. The owner's own words, with a Download button at the top and after the pitch. |
| `app-welcome/index.mjml` | Welcome for the **Product updates** list, sent to app sign-ups only. No download link or pitch: three things to try first, each with its guide. Its copy holds whether or not they have installed Mima yet. |
| `dist/mima-site-welcome.zip`, `dist/mima-app-welcome.zip` | The same two templates, zipped the way Loops imports them: `index.mjml` and an `img/` folder with every picture. Upload these. |
| `drip-outline.md` | **Draft, for the owner to approve:** the emails that follow the app welcome, one feature each. |
| `previews/*.png` | Each template at 600px, at a phone's 390px, and at the narrowest phone's 320px. |
| `src/assets.html`, `src/marks/` | Source for the pictures: the page they are drawn from, and the five network marks as downloaded. |
| `../site-assets/email/` | The pictures, each with a `.json` sidecar with its origin and licence. The zips copy them into `img/`, and the previews read them from here. |
| `../site-assets/email-fonts.css` | The web fonts, linked with `<mj-font>`, because `@font-face` in the template is braces (see "Braces"). |
| `../tools/email_assets.py` | Draws the pictures, the zips and the previews. |
| `../tests/test_emails.py` | Holds the rules: no brace but `{unsubscribe_link}`, every picture in the zip's `img/`, no download pitch in the app welcome, pink only on Download, the owner's words, no dashes but her sign-off. |

Which list is which, and why there are two, is mima-social/site#84.

## Loops checklist

Do these in order. Steps 2 to 6 need the font stylesheet to be live, so
**merge this pull request first**.

### 1. Before you start

- [ ] This pull request is merged, and
      <https://www.mima.social/site-assets/email-fonts.css> opens in a browser.
      (The pictures no longer come from the site: Loops hosts the ones in
      each zip's `img/` folder.)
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
      set the frequency to **One time**, not **Every time**, so nobody gets the
      same welcome twice
      ([Triggering workflows](https://loops.so/docs/workflows/triggers)).
- [ ] **Required:** add an **Audience filter** node before the email:
      **Source** *is not* `onboarding`. App sign-ups are on this list too, and
      they get the app welcome instead of a download pitch. Loops cannot
      filter on membership of another list, but it can filter on the
      **Source** contact property.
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
  | Preview | `One app for your social networks, running on your Mac. Here is where to start.` |

### 4. App welcome (Product updates)

- [ ] Create a second workflow. Trigger: **Contact added to list**, list
      **Product updates**, frequency **One time** (not **Every time**).
- [ ] **Required:** add an **Audience filter** node before the email:
      **Source** *is* `onboarding` (the app's sign-up source), so only
      app sign-ups get it. Phone-sheet and `/download` sign-ups get no app welcome. See "Who
      gets the app welcome" below.
- [ ] Add an email node, choose **Code**, upload `dist/mima-app-welcome.zip`.
- [ ] Fill in the fields above the editor:

  | Field | Text |
  |---|---|
  | Name | `Mima Team` |
  | Subject | `Three things to try first in Mima` |
  | Preview | `Connect another network, try the Board, and bring in your AI assistant.` |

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
  - [ ] every picture loads: the banner (purple and lime clouds around the
        wordmark), RL's signature, and the app pictures; in the app welcome
        also the five network logos (Bluesky, LinkedIn, Mastodon, Substack, X)
  - [ ] no "missing variables" warning in Loops when you save
  - [ ] site welcome: the picture moves through three views once, then stops
        on the News Wall
  - [ ] site welcome: two pink **Download Mima for macOS** buttons, and they
        download Mima
  - [ ] app welcome: no download link anywhere; its three guide links open
        the right guides
  - [ ] **put some time on my calendar** opens RL's Reclaim booking page
  - [ ] in a mail app's dark mode (Apple Mail, Outlook), RL's black signature
        is still readable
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
#86. The words are in the `.mjml` files and the pictures are in each zip's
`img/` folder, so the email can be rebuilt in Loops' editor from the previews.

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

The Newsletter welcome has the opposite filter (**Source** is not
`onboarding`, step 3), so an app sign-up who also joins the Newsletter gets
one welcome, not a download pitch for an app they have.

The copy still never says Mima is open ("Here is where to start when you open
Mima"), so it stays true if the filter is ever missed. A test holds that.

## Decisions in these templates

- **Braces.** Loops reads every `{...}` in `index.mjml` as a merge tag, and it
  does not send an email whose tag has no value. The first import (2026-12-17)
  reported missing variables: the CSS rules in `<mj-style>`. So the only
  braces are `{unsubscribe_link}`, in comments too. There is no style block:
  styles are attributes, and the fonts come from `site-assets/email-fonts.css`
  through `<mj-font>`. A test holds this.
- **Pictures in the zip.** Loops hosts the pictures in the zip's `img/`
  folder and rewrites each `img/...` path to its own URL
  ([Uploading a custom email](https://loops.so/docs/creating-emails/uploading-custom-email)).
  It does not document absolute picture URLs, and in the first import they
  showed broken. The templates load `img/header.jpg` and so on.
- **Words.** The site welcome is the owner's own welcome, word for word (two
  full stops added), plus one sentence: Mima news and updates, including
  when Mima supports more platforms. A test holds her text. The app welcome
  is in RL's voice to match. Both end with RL's signature and the sign-off
  `RL Nabors & the Mima team` after an em dash (the owner's choice, and the
  only dash in the emails), and a link to book time
  with RL: the app's **Book a call** link (mima-social/desktop v0.8.1,
  `src/components/Feedback/feedbackActions.ts`), tagged `?from=`; Reclaim
  shows the same page with it.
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
  element, never in a style block. Pink is the Download buttons and nothing
  else, so the app welcome has no pink. The emails ask mail apps for the light
  theme only.
- **Motion.** The tour GIF plays once, then stops on the News Wall, as
  `DESIGN.md` asks ("Animations play once"); a mail app gives no way to pause
  a GIF. It has no loop block, which readers take as one play. Look in the
  test send (step 5).
- **Phones.** No media query (that is CSS, so braces). The network row is
  five 44px tiles with 3px each side, 250px, which fits the 256px column of a
  320px phone at every width; their names are a line of their own under it.
  The display heading is 34px everywhere.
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
- **Claims.** `PRODUCT.md`. The site welcome is marketing, so "Write once,
  post everywhere" stands under the landing page's copy decision (posting to
  X and LinkedIn is assisted). The app welcome makes no posting claim.

## The pictures

All in `site-assets/email/`. The people and posts in them are made up
(`app-shots/build.py`), and each email says so in a caption.

| File | Shows | Size |
|---|---|---|
| `header.jpg` | The banner the owner chose (variant A): the Mima wordmark on a pale lilac middle, sprayed clouds of Ube and lime bleeding in from the edges like the site's painted plate, and four of the landing page's squiggles in the clouds | 1200 × 352 |
| `header-a.jpg` | The same picture as `header.jpg`, under the name it was chosen by | 1200 × 352 |
| `net-bluesky.png`, `net-linkedin.png`, `net-mastodon.png`, `net-substack.png`, `net-x.png` | One network tile each: the mark from simple-icons (CC0-1.0) in the network's own colour. The sidecar gives the version and URL | 112 × 112 |
| `tour.gif` | Three views, each under a strip that names the feature: the News Wall, the composer, Conversations. 9.6 seconds; plays once, then stops on the News Wall. Under 1 MB | 600 × 449 |
| `news-wall-board.jpg` | The tour's first frame as a still: the News Wall in Board view | 1200 × 898 |
| `rln-signature.png` | RL Nabors's signature ('RLN', black on transparent), supplied by the owner on 2026-12-17 and used as supplied. Shown 120px wide | 592 × 516 |

The app pictures match Mima 0.8.0. When a release changes how the News Wall,
the composer or Conversations look, re-render them:

```sh
sh app-shots/render.sh           # the app pictures, if the app's look changed
python3 tools/email_assets.py    # the email pictures and the zips
```

## Changing a template

1. Edit `site-welcome/index.mjml` or `app-welcome/index.mjml`. The two share
   one `<mj-head>`: change both.
2. `python3 tools/email_assets.py zips` rebuilds the zips. A new picture goes
   in `site-assets/email/` with a sidecar; the template loads it as `img/<name>`.
3. `python3 tools/email_assets.py previews` redraws `previews/`. Look at them.
4. `python3 -m unittest discover -s tests` must pass.
5. Upload the new zip in Loops (step 3 or 4 above) and send yourself a preview.

The previews come from a small stand-in for the MJML compiler in
`tools/email_assets.py`, because this repo has no npm. They show the design
and the copy. Loops' own preview is the one that counts.
