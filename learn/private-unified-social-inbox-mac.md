# Private Unified Social Inbox for Mac: Manage Messages and Mentions with Mima

> Mima brings mentions and DMs from Bluesky, LinkedIn, Mastodon, Substack, and X into one private inbox on your Mac, where you can filter, reply, pin conversations, set reminders, and catch up with optional Thread Summaries.

Topic: Conversations · Updated: 2026-12-07 · Source: https://www.mima.social/learn/private-unified-social-inbox-mac/

## TL;DR

- Mima brings mentions and DMs from Bluesky, LinkedIn, Mastodon, Substack, and X into one local unified inbox. You can read them and reply to them across all five networks.
- Filter by network or public versus private conversation, spot unread items, and follow up with pins and reminders. Optional Thread Summaries help you catch up when a conversation has too many unreads.
- Mima runs on your Mac, and all your content goes directly to the app without passing through Mima servers.

## What makes an inbox "unified" and why you need one

A unified inbox brings messages and mentions from separate social accounts into one view. [Mima](https://www.mima.social) gives Apple Silicon Mac users a place to keep up with conversations across networks, then reply or return to a thread later. For a developer advocate answering a technical question, an influencer manager staying close to creator relationships, or a professional expanding a network, the value is the connection built through follow-up, not a larger pile of posts to scan.

![Mima Conversations: DMs and mentions from Bluesky, LinkedIn, Mastodon, Substack and X in one list, with a pinned conversation, an unread count and a reminder](https://www.mima.social/site-assets/app/conversations.webp "Conversations: mentions and DMs from every network in one list, with a pinned conversation at the top and a reminder on another. People and messages in these pictures are made up.")

## A day in Mima's unified inbox: read, reply, pin, remind

Open Mima’s unified inbox and see what is unread across Bluesky, LinkedIn, Mastodon, Substack, and X. Filter by network or switch between public conversations, such as mentions and quotes, and private DMs to decide where to engage first. A developer advocate might answer a LinkedIn question from someone evaluating a product, then reply to a Bluesky DM from a developer they met at a conference. Pin an X thread that needs a thoughtful response, and set a reminder to return to a Mastodon discussion. Reading, replying, and following up helps people recognize a responsive voice over time, whether you represent a brand or build your own professional network.

![An open DM conversation in Mima, with the messages in order and a reply box at the bottom](https://www.mima.social/site-assets/app/thread.webp "Open a conversation to read the whole thread and reply without leaving Mima.")

When a conversation has too many unread messages, enable Thread Summaries to catch up before replying. Mima uses a small language model (SLM) on your Mac to offer a summary in the inbox and at the top of the conversation itself, so you can see the context before you respond.

![The Conversations list. Its first row, a conversation with 26 unread messages, shows a one-sentence AI summary in italic serif type in place of its latest message](https://www.mima.social/site-assets/app/inbox-summary.webp "In the inbox, a busy conversation shows its summary in place of the latest message. AI-written text is set in its own style.")

![A conversation between two people open in a dialog, with a “Catch up on this conversation” summary at the top, above the messages](https://www.mima.social/site-assets/app/summary-card.webp "Open the conversation and the summary is waiting at the top.")

Since Mima 0.8.0, replies, mentions and one-to-one DMs from [Substack](https://www.mima.social/learn/substack-notes-desktop-app-mac/) arrive in the same inbox. Mima's Dock icon shows how many conversations are unread, and you can turn on [alerts for new DMs and mentions](https://www.mima.social/learn/notifications-dms-mentions-all-networks-mac/).

## How Mima keeps your conversations private

Mima's account content travels directly between your social accounts and the app on your Mac, without passing through Mima servers. Mima has no servers that store your private or public messages. What you say stays between you and your social network provider.

Mima does not store your account passwords. You sign in through each network’s own login, and Mima keeps you signed in on your Mac.

AI features are off by default. If you enable Mima’s downloadable local model, it runs on your Mac, including when you are offline. If you instead add your own OpenAI, Anthropic, or Google API key, content you use with that provider goes to its servers.

You can also let an AI agent you already use, such as Claude Desktop or Codex, read your conversations through Mima's local MCP server. It is off until you turn it on. See [What's an MCP Server for Bluesky, LinkedIn, Mastodon, Substack and X?](https://www.mima.social/learn/mcp-server-bluesky-x-linkedin-mastodon/)

Every Mima release is code-signed and checked by Apple before it reaches your Mac. Those checks provide a way to verify the app’s developer and screen the software.

## Getting started with Mima on an Apple Silicon Mac

Mima is available for Apple Silicon Macs and is free. Visit [Mima’s homepage](https://www.mima.social) on your Mac and select Download for Mac. If you’re on your phone, Mima can email you the download link instead, so you can install it when you’re at your computer. After installation, connect your accounts using each network’s own sign-in.

## Mima for professional engagement vs. enterprise support

Mima fits a person who needs to keep conversations moving across accounts, whether the goal is a stronger professional network, creator relationships, or trust in a brand. An enterprise customer-service inbox serves a different job: routing incoming requests among agents and tracking support work through team systems. If your work depends on team assignment or CRM integration, choose a dedicated enterprise tool; if it depends on showing up and following up yourself, Mima keeps those conversations together on your Mac.

## Where Mima fits next to open-source and self-hosted alternatives

[Mima](https://www.mima.social) runs locally on an Apple Silicon Mac and brings conversations into a social media inbox for people who manage relationships across networks, including professionals who represent a brand. Account content goes directly to the app without passing through Mima servers. Mima is neither open source nor self-hosted.

Flare takes a different approach as an open-source multi-network client. Its code may interest you if you want to inspect the software you use, but check the release you plan to install for its current network and inbox support.

Mixpost serves a different job again. Its self-hosted option lets you run a social publishing and scheduling tool on your own server. If your main task is keeping up with conversations on your Mac, Mima fits that use case more directly. For a closer comparison, see [Private Social Account Managers: Local Desktop vs Self-Hosted Tools](https://www.mima.social/learn/private-social-account-managers/).

## FAQs

**Which networks does Mima support?** Mima connects Bluesky, LinkedIn, Mastodon, Substack, and X accounts. Its social media inbox brings their mentions and DMs into one place.

**Can I connect Instagram, Facebook, or TikTok?** No. Mima does not support those networks.

**Can I read and reply to DMs on all five supported networks?** Yes. You can read and reply to mentions and DMs from Bluesky, LinkedIn, Mastodon, Substack, and X in Mima.

**Does my account content leave my Mac?** Account content comes directly to the desktop app and never passes through Mima servers. Crash reports and anonymous usage data, which you choose whether to share, never include what you read or write. Using a third-party AI provider sends the content you use with it to that provider.

**Is Mima free, and which Macs can run it?** Mima is free and available for Apple Silicon Macs.

**Is Mima open source or self-hosted?** No. Mima is a local desktop app, not an open-source or self-hosted service.

**Who is Mima for, and is it an enterprise customer-service inbox?** Mima suits individuals managing conversations for themselves or a brand, including developer advocates, influencer managers, and professionals building an online network. For team routing or CRM-led support, choose a dedicated enterprise inbox.

## Try Mima's unified inbox on your Mac

Mima helps Apple Silicon Mac users stay present in conversations that build professional relationships and brand trust. Whether you manage creator relationships or engage with a developer community, [download Mima](https://www.mima.social) to keep those conversations in one private inbox.

## Related guides

- [Private Social Account Managers: Local Desktop vs Self-Hosted Tools](https://www.mima.social/learn/private-social-account-managers.md): Mima is a local Mac app for following people and replying across Bluesky, LinkedIn, Mastodon, Substack, and X; Mixpost is a self-hosted or cloud scheduler; Flare is an open-source client with more networks.
- [How to Cross-Post to Bluesky, LinkedIn, Mastodon, Substack, and X from a Mac](https://www.mima.social/learn/cross-post-bluesky-x-linkedin-mastodon-mac.md): On an Apple Silicon Mac, Mima lets you write one post for Bluesky, LinkedIn, Mastodon, Substack, and X. It publishes to Bluesky, Mastodon and Substack directly, and for X and LinkedIn it opens each network’s own composer with your post filled in, and you click Post there.

---

About Mima: One private inbox for your mentions and DMs from Bluesky, LinkedIn, Mastodon, Substack and X. Mima is a free desktop app (beta, Apple Silicon Macs) with one feed of the people you follow on Bluesky, X, LinkedIn and Mastodon, one composer for posting to several networks, and one inbox for conversations. Download: https://www.mima.social/download. More guides: https://www.mima.social/learn/. Overview for AI assistants: https://www.mima.social/llms.txt
