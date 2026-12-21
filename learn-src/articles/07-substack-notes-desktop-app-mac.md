---
title: Is There a Desktop App for Substack Notes?
slug: substack-notes-desktop-app-mac
summary: Yes. Mima is a free Mac app that shows Substack Notes and new articles from the writers you follow beside Bluesky, LinkedIn, Mastodon and X, and lets you post Notes, reply, restack and answer DMs without opening Substack.
topic: Reading
order: 2
updated: 2026-12-16
published: 2026-12-07
related: post-video-bluesky-mastodon-x-linkedin-substack, delete-cross-post-every-network, notifications-dms-mentions-all-networks-mac, cross-post-bluesky-x-linkedin-mastodon-mac
mima: Substack Notes, replies and DMs in the same calm feed and inbox as your other networks.
---

## TL;DR

- [Mima](https://www.mima.social) is a free app for Apple Silicon Macs. Since version 0.8.0 (7 December 2026) it connects to Substack as well as Bluesky, LinkedIn, Mastodon and X.
- You read Notes and new articles from your subscriptions in one feed, in time order, next to your other networks.
- You can post a Note with images or a video, reply, like, restack, and answer Substack DMs from Mima.
- Substack connects through a Beta connector. Mima tells you the risks before you sign in, and this guide lists them too.

## What Substack looks like in Mima

Substack shows up in both of Mima's places.

**The News Wall** is where you read. Notes from the people you follow, and new articles from the publications you subscribe to, arrive in the same feed as your other networks. An article appears as a card with its cover, its title and its opening lines. The full text stays on Substack. Your own Notes appear too, including ones you posted outside Mima.

![Mima's News Wall with two Substack posts, each on its own card: a short Note from one writer, and an article from another shown as a cover picture, the publication's address, a title and its opening lines. The row of network buttons above includes Substack](/site-assets/app/substack-wall.webp "Substack Notes and articles in the News Wall, beside your other networks. People and posts in these pictures are made up.")

**Conversations** is where you talk. Replies and mentions on your Notes, comments and articles arrive there, and so do your one-to-one Substack DMs. Reading a DM in Mima marks it as seen on Substack, so the two stay in step.

To see only Substack, select its button in the row of network buttons at the top of the News Wall or Conversations.

## Posting a Note, replying and restacking

Write in Mima's composer and switch on **Substack** under **Post to**. Mima publishes the Note directly, and you can send the same post to your other networks in one go.

- **Images:** up to four in a Note, as PNG, JPEG, GIF or WebP.
- **Video:** one video in a Note, as MP4 or WebM, up to 15 minutes. See [How do I post one video to Bluesky, Mastodon, X, LinkedIn and Substack?](/learn/post-video-bluesky-mastodon-x-linkedin-substack/)
- **Replies:** reply to a Note or a comment. A reply in a Note's thread can carry images or one video.
- **Likes and restacks:** like a Note or an article, and restack it with the **Repost** button, which is Mima's name for a restack.
- **DMs:** answer a one-to-one conversation, with up to four images.
- **Deleting:** delete your own Notes. A Note you cross-posted to Bluesky or Mastodon goes from every network with one **Delete**, including copies on other cards, when Mima can delete every copy. A post with a copy Mima can't delete, such as one on X or LinkedIn, has no **Delete**; see [Can I delete a cross-post from Bluesky, Mastodon and Substack at once?](/learn/delete-cross-post-every-network/)

## How to connect Substack

1. Open **Settings > Accounts** and select **Substack (Web Connector)**, which is marked **Beta**.
2. Read the warning, **Experimental Feature - Use with Caution**, and select **I Understand, Continue** if you accept it.
3. Sign in to Substack in the window Mima opens. Use your password. Passkeys and security keys do not work in that window, so if Substack asks how to verify, choose your authenticator app or a text message code.

Mima does not store your password. It keeps you signed in on your Mac.

The warning is worth reading closely. This connector works by keeping a signed-in Substack session open inside Mima. Mima says plainly that using it may go against Substack's terms, that your account could be suspended or banned, and that it may stop working without notice.

## If Substack is still connecting when you post

Mima sends nothing from your Substack account until it has confirmed who is signed in. If you post during that moment, Mima holds the post and sends it when Substack is ready. The composer tells you: "Substack is still connecting and will send your post when it's ready." A cross-post goes to your other networks right away.

## What Mima does not do with Substack

- **Publish articles.** Mima posts Notes. Writing and publishing a newsletter stays in Substack.
- **Start a new DM.** You can answer a conversation that exists. Message requests and publication group chats do not appear.
- **Restack with a note.** A restack from Mima is a plain restack.
- **Add pictures or video to an article's comments.** Replies in an article's thread are text only, so Mima shows no attach button when you reply there.
- **Send video in a DM.** Substack DMs from Mima take images only.
- **Lists.** Substack has no lists for Mima to import.

If you run a publication, keep Substack open for writing, subscribers and stats. Mima fits the other half of the job: keeping up with Notes and the people who reply to you, in the same place as the rest of your networks.

## FAQ

**Do I need a separate Mima account?** No. You sign in with your Substack account.

**Does Mima cost anything?** No. Mima is a free beta.

**Can I cross-post a Note to Bluesky, LinkedIn, Mastodon and X?** Yes. Switch on the networks you want under **Post to** before you post.

**Can I read full articles in Mima?** No. Mima shows a card with the cover, the title and the opening lines. The full article is on Substack.

**Can my AI agent read my Substack Notes through Mima?** Yes. Mima's local MCP server reads what Mima holds for every connected account, Substack included. See [What's an MCP Server for Bluesky, LinkedIn, Mastodon, Substack and X?](/learn/mcp-server-bluesky-x-linkedin-mastodon/)

**Is the Substack connection official?** No. It is a Beta connector, and Mima warns you about the risks before you sign in.

**Which version of Mima do I need?** Mima 0.8.0 or later, on an Apple Silicon Mac.
