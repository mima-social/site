# App sign-ups: the emails after the welcome

**Status: draft for the owner to approve. Nothing here is in Loops, and none
of it is final copy.** (mima-social/site#86: "then drip content, what to try
first, one feature per email".)

## Shape

- **Who:** people on the **Product updates** list who signed up inside the
  app (Source = `onboarding`), so they have Mima installed. The same
  workflow as the app welcome (`app-welcome/`), after its Audience filter.
- **How many:** five emails after the welcome, one feature each.
- **How often:** every four or five days. In Loops, a **Timer** node between
  email nodes ([Workflows](https://loops.so/docs/workflows)).
- **Stops when:** the person leaves the list. Loops removes them from the
  workflow at the next node
  ([Triggering workflows](https://loops.so/docs/workflows/triggers)).
- **Each email:** the welcome's layout. One heading, two or three sentences,
  one picture with a caption, one ink button to a guide. No download link, no
  pink.
- **Release notes are separate.** A new release is a one-off campaign to the
  list, not a step in this sequence.

Questions for the owner are at the end.

## The emails

| # | Day | Feature | Subject (draft) |
|---|---|---|---|
| 0 | 0 | Welcome: three things to try first | Three things to try first in Mima |
| 1 | 3 | Conversations: pins and reminders | Nobody left on read |
| 2 | 7 | The News Wall: sort and Saved | Your feed, in your order |
| 3 | 12 | Lists from Bluesky and Mastodon | Bring your lists with you |
| 4 | 17 | Connect your AI assistant | Ask your AI who is waiting on you |
| 5 | 22 | Alerts and the Dock badge | Know when someone writes to you |

### 1. Conversations: pins and reminders

- **Preview:** Pin the people who matter and set a reminder to write back.
- **Heading:** Nobody left on read
- **Says:** Conversations holds mentions, replies and DMs from every network
  you connect. Pin a conversation to keep it at the top. Set a reminder and
  Mima brings it back when you asked.
- **Picture:** `site-assets/app/conversations-07.webp`, saved as JPEG (a row
  drawn hovered shows Pin conversation and Set reminder).
- **Button:** Find your way around (`/guides/find-your-way-around/`)
- **Facts:** `PRODUCT.md`, Conversations: "unread badge, pin, reminders to
  resurface".
- **Watch for 0.9.0:** desktop#2907 splits public and private into two tabs.
  Re-check the picture.

### 2. The News Wall: sort and Saved

- **Preview:** Newest first, or the busiest posts first. You choose.
- **Heading:** Your feed, in your order
- **Says:** Mima does not rank posts for you. The sort menu has four orders:
  Newest, Most active, Least active and Recent interaction. Save a post with
  the bookmark and find it again under Saved.
- **Picture:** `site-assets/app/sort-menu.webp`, saved as JPEG.
- **Button:** Find your way around (`/guides/find-your-way-around/`)
- **Facts:** `app-shots/README.md` (`sort-menu`, `news-wall-saved`), matched
  to `v0.8.0`.
- **Watch for 0.9.0:** desktop#2906 makes Saved its own tab. Reword "under
  Saved" if it ships.

### 3. Lists from Bluesky and Mastodon

- **Preview:** The lists you made on Bluesky and Mastodon work in Mima too.
- **Heading:** Bring your lists with you
- **Says:** Mima reads the lists you already have on Bluesky and Mastodon.
  Choose one and the Timeline shows only those people. You edit a list on its
  own network, and Mima follows.
- **Picture:** `site-assets/app/lists-rail.webp`, saved as JPEG.
- **Button:** How lists work in Mima (`/learn/bluesky-mastodon-lists-one-app/`)
- **Facts:** `PRODUCT.md`, Lists (0.7.0): read-only, Timeline only, no X
  lists. Do not say the Board is filtered.

### 4. Connect your AI assistant

- **Preview:** Connect Claude Desktop or Codex and ask instead of scrolling.
- **Heading:** Ask your AI who is waiting on you
- **Says:** Mima can answer questions from the AI app on your computer.
  Select "Connect Mima to your agent" at the top of the window. Then ask who
  is waiting on a reply, or what a long thread was about. Your assistant can
  read, and it cannot post.
- **Picture:** `site-assets/app/agent-people.webp`, saved as JPEG. Its title
  bar already says "Example: made-up people".
- **Button:** Connect your AI agent (`/guides/connect-your-agent/`)
- **Facts:** `PRODUCT.md`, Agent connection (0.7.0): local, read-only, off by
  default, Claude Desktop, Codex, Claude Code, Goose. Do not say nothing
  leaves the computer: what the assistant reads goes to its maker.

### 5. Alerts and the Dock badge

- **Preview:** A count on the Dock, and alerts for the networks you pick.
- **Heading:** Know when someone writes to you
- **Says:** Mima shows your unread conversations as a number on its Dock
  icon. Want more? In Settings, under Notifications, turn on "Alert me about
  new activity" and choose the networks. Alerts arrive while Mima is running.
- **Picture:** `site-assets/app/notifications-card.webp`, saved as JPEG.
- **Button:** How alerts work
  (`/learn/notifications-dms-mentions-all-networks-mac/`)
- **Facts:** `PRODUCT.md`, Notifications (0.8.0): badge on by default, alerts
  off by default and per network, only while Mima runs. Do not promise speed:
  new X DMs can take one to two minutes.
- **Watch for 0.9.0:** desktop#2891 and desktop#2892 change this screen and
  offer alerts in onboarding. Re-check the words and the picture.

## Not in the sequence, and why

- **Thread summaries.** desktop#2300 replaces the setup with one switch in
  0.9.0. Add an email once that ships, written against the new screen.
- **Video and Substack.** Good material for the 0.8.0 release note, less so
  for a first month.
- **Posting to several networks.** Already step 3 of the welcome.

## Questions for the owner

1. Five emails over three weeks: right length, or shorter?
2. Is the order right? It runs from what most people need (conversations) to
   what fewer do (alerts).
3. Should the sequence stop early for someone who has done the thing already?
   Loops can only know that if the app sends it an event, and the app does not
   today.
4. May the welcome's closing band say more emails are coming? It does not
   promise any now, because this sequence is not approved.
