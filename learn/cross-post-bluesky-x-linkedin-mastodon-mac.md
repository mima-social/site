# How to Cross-Post to Bluesky, LinkedIn, Mastodon, Substack, and X from a Mac

> On an Apple Silicon Mac, Mima lets you write one post for Bluesky, LinkedIn, Mastodon, Substack, and X. It publishes to Bluesky, Mastodon and Substack directly, and for X and LinkedIn it opens each network’s own composer with your post filled in, and you click Post there.

Topic: Posting · Updated: 2026-12-16 · Source: https://www.mima.social/learn/cross-post-bluesky-x-linkedin-mastodon-mac/

## TL;DR

- [Mima](https://www.mima.social) lets you write one post and send it to Bluesky, LinkedIn, Mastodon, Substack, and X from your Mac. It publishes to Bluesky, Mastodon and Substack directly. For X and LinkedIn it opens each network’s own composer with your post filled in, and you click Post there.
- On an Apple Silicon Mac, Mima lets you sign in to Bluesky, LinkedIn, Mastodon, Substack, and X with each network’s own login.
- Mima brings incoming posts from your social networks into a feed you can sort by newest, most active, least active or recent interaction. Meanwhile, mentions and DMs accumulate in a unified inbox.
- Choose Mima for cross-platform posting from a private desktop app, when you are at your Mac and want to post right away. Mima does not schedule posts, does not post while you are away, and has no client-approval step.

## Cross-platform posting across five separate accounts on one Mac, from one app

If you use Bluesky, LinkedIn, Mastodon, Substack, and X, posting the same update separately means switching between accounts and posting your draft five times. Mima's cross-platform posting lets you write an update once and send it to those networks from one composer. Bluesky, Mastodon and Substack get it directly. X and LinkedIn each open their own composer with your update filled in, and you click Post there. The composer has a searchable emoji picker.

Since Mima 0.8.0, the same update can also go out as a [Substack Note](https://www.mima.social/learn/substack-notes-desktop-app-mac/), and it can carry [a video](https://www.mima.social/learn/post-video-bluesky-mastodon-x-linkedin-substack/).

Mima is a private desktop app for Apple Silicon Macs, made for posting right away. It does not schedule posts or post while you are away, and it has no client-approval workflow.

![The Mima composer with a short message typed in and the round buttons for Bluesky, LinkedIn, Mastodon, Substack and X all switched on under Post to](https://www.mima.social/site-assets/app/compose-typed-desk.webp "Write once, with all five networks switched on. X and LinkedIn then open their own composers, where you click Post. People and posts in these pictures are made up.")

Mima also lets you reply to your own cross-posts from the same composer, which makes threads and "link in reply" type posting easier across the five networks. Replies to the Bluesky, Mastodon and Substack copies go out directly. Replies to the X and LinkedIn copies are assisted, like posts: Mima opens the post on that network, and you confirm the reply there. On X, your reply is filled in, and you click Reply. On LinkedIn, Mima opens the post; paste your reply, which stays in Mima's composer for you to copy, and confirm. Additionally, as people reply to your posts on different networks, you can start your reply to them from one place in Mima, in the same way.

![The composer replying to your own cross-post: a box shows “Replying to” with the original post, a reply is typed in, the button reads Reply, and all five networks are selected](https://www.mima.social/site-assets/app/omni-reply.webp "Replying to your own cross-post starts a reply to every copy you choose: handy for a link in reply. The X and LinkedIn replies finish in each network’s own window.")

On an Apple Silicon Mac, [Mima](https://www.mima.social) supports all five networks. You connect your existing accounts using each network’s own login, then compose once and send the post to them, confirming it in X's and LinkedIn's own composers. Mima also brings your chronological feeds and inbox into its desktop app, so you can read posts and handle replies without returning to four separate apps.

| Network | How Mima publishes | What you do | Verified limits (Mima 0.8.0) |
| --- | --- | --- | --- |
| Bluesky | Directly, through Bluesky's API | Nothing more | Up to 4 images, or 1 video (up to 3 minutes and 100 MB). |
| Mastodon | Directly, through Mastodon's API | Nothing more | Up to 4 images, or 1 video. |
| X | Opens X's own composer in a Mima window, with your post filled in | Click Post in X's composer | Text, links, and up to 4 images and videos (video up to 2 minutes 20 seconds). |
| LinkedIn | Opens LinkedIn's own composer in a Mima window, with your post filled in | Click Post in LinkedIn's composer | Text, links, and up to 20 images (JPEG, PNG, GIF) or 1 MP4 video. For a reply, you paste your text. |
| Substack | Directly, as a Note | Nothing more | Up to 4 images, or 1 video (MP4 or WebM, up to 15 minutes). |

## How Mima's compose-once workflow actually works

To cross-post to Bluesky, LinkedIn, Mastodon, Substack, and X, first connect each account in [Mima](https://www.mima.social).

- **You do not need a Mima account.** Mima is software that runs on your machine, so it doesn't require any additional accounts to use. (Once upon a time, software did not require accounts to run locally!)
- **Mima does not store your passwords** and keeps you signed in on your computer.
- **You sign in with each network's own login page.** For Bluesky and Mastodon, Mima opens the sign-in page in your usual web browser. For X and LinkedIn, the network's own login page opens in a Mima window.

![Mima Settings, Accounts tab, listing five connected accounts in order: Bluesky, LinkedIn, Mastodon, Substack and X. Each has a coloured network label and a Disconnect button, and LinkedIn, Substack and X are also labelled Experimental](https://www.mima.social/site-assets/app/accounts-card.webp "Settings, then Accounts: one account per network, all five connected.")

After connecting the accounts, you can begin to compose messages once and send them to any of your networks. Data travels directly between your social accounts and the app, without routing through any Mima servers.

1. **Connect your accounts**, as above.
2. **Write your post once** in Mima's composer, and switch on the networks you want. The tooltips on the X and LinkedIn toggles say "(opens a new page)".
3. **Select Post.** Mima publishes the Bluesky and Mastodon copies directly. You do nothing more for those two.
4. **Confirm on X and LinkedIn.** For each of the two that you switched on, Mima opens that network's own composer in a window, with your text filled in and your images added. Check the post, then click **Post** in that window. Mima does not click Post for you. If you close the window without posting, nothing is posted to that network, and you return to Mima's composer with the same contents and that network still switched on.
5. **Check the News Wall** for the status of each copy, as described below.

If your X or LinkedIn session has expired when the composer opens, Mima saves the post to **Drafts** with the reason, for example "X needs you to sign in again. Your post was not sent." Sign in in that window, and Mima opens your post there again.

## Checking your posts after publishing: feed and inbox

Your new post shows up in Mima's News Wall as one card, with a badge for each network it went to. While it is still sending, the card is greyed out and marked "Posting…". An X or LinkedIn copy is sent only when you click Post in that network's composer, and Mima closes the composer when the network accepts the post. If a copy that Mima sends itself, to Bluesky or Mastodon, cannot be sent, the card is marked "Not sent" with the reason, and you can retry it, edit it in the composer, or discard it. Retry is for Bluesky and Mastodon only. If the X or LinkedIn step fails, because you are offline or you need to sign in again, Mima saves the post to **Drafts** with the reason. Open Drafts and select the post to put it back in the composer, then select Post again.

![The News Wall showing three of your posts: one greyed out and marked Posting…, one marked Not sent with Retry, Edit and Discard buttons, and one sent to all five networks with replies and likes](https://www.mima.social/site-assets/app/post-status.webp "Sending, not sent, and sent to all five networks.")

To take a post down, select **Delete** on its card, and Mima deletes every copy you sent together at once, including copies on other cards (a copy whose text has since changed has a card of its own). That works when Mima can delete every copy: on Bluesky, Mastodon or Substack. Mima can't delete posts on X or LinkedIn, so, for example, a post with a copy there has no **Delete** button, as in the picture above. See [Can I delete a cross-post from Bluesky, Mastodon and Substack at once?](https://www.mima.social/learn/delete-cross-post-every-network/)

The News Wall shows the people you follow in time order, and you can sort it by newest, most active, least active or recent interaction, which puts the people you go back and forth with first. While you are scrolled down reading, new posts wait behind a small "new posts" button until you ask for them, so your place never moves. You can also narrow the Timeline to one of your [Bluesky or Mastodon lists](https://www.mima.social/learn/bluesky-mastodon-lists-one-app/). As replies come in, the unified inbox brings mentions and direct messages from your connected networks into one place, with pins and reminders for follow-up. To answer replies to a cross-post, write your reply once and choose which networks' copies to reply to. The X and LinkedIn replies finish in that network's own window.

![The News Wall sort menu open, with Newest, Most active, Least active and Recent interaction](https://www.mima.social/site-assets/app/sort-menu.webp "The sort menu on the News Wall.")

![Mima Conversations: a list of DMs and mentions from Bluesky, LinkedIn, Mastodon, Substack and X, with a pinned conversation, an unread count and a reminder](https://www.mima.social/site-assets/app/conversations.webp "Conversations: mentions and DMs from every network, with pins and reminders.")

## What Mima does not do: scheduling, analytics, and unsupported networks

Mima supports cross-posting to [Bluesky, LinkedIn, Mastodon, Substack, and X](https://www.mima.social). It does not support Instagram, Facebook, or TikTok. Tell us which networks you'd like to see next!

### When a scheduler or agency tool fits better than compose-and-publish

Mima’s compose-and-publish workflow fits when you want to write a post on your Mac and publish it yourself. If posts must go live while you are away, or clients must approve drafts before publication, look for a scheduler or agency tool built around those steps. A scheduler publishes at a time you set, without you at your Mac. An agency tool adds review and sign-off before a post goes out.

## FAQ

**Does Mima post to X and LinkedIn automatically?** No. Mima opens X's or LinkedIn's own composer with your post filled in, and you click Post there. Mima publishes to Bluesky and Mastodon directly.

**What happens if I close the X or LinkedIn composer without posting?** Nothing is posted to that network. You return to Mima's composer with the same contents and that network still switched on, so you can select Post again.

**Which Mac hardware do I need?** An Apple Silicon Mac.

**Do I need a new Mima account?** No. You only need logins for the networks you want to connect (Bluesky, LinkedIn, Mastodon, Substack, X).

**Does Mima store my passwords?** No. When you sign into your account, Mima preserves the connection's sessions, not your password.

**Can I schedule posts?** Not at this time.

**Can I delete a cross-post from every network at once?** Yes, when Mima can delete every copy on Bluesky, Mastodon or Substack: one **Delete** removes them all, including copies on other cards. A post with a copy Mima can't delete, such as one on X or LinkedIn, has no **Delete** button in Mima. See [Can I delete a cross-post from Bluesky, Mastodon and Substack at once?](https://www.mima.social/learn/delete-cross-post-every-network/)

## Related guides

- [Can I Delete a Cross-Post from Bluesky, Mastodon and Substack at Once?](https://www.mima.social/learn/delete-cross-post-every-network.md): Yes. In Mima, a free Mac app, one Delete removes a post from every network you sent it to, as long as Mima can delete all its copies on Bluesky, Mastodon or Substack; a post with a copy Mima can't delete, such as one on X or LinkedIn, has no Delete button.
- [How Do I Post One Video to Bluesky, Mastodon, X, LinkedIn and Substack?](https://www.mima.social/learn/post-video-bluesky-mastodon-x-linkedin-substack.md): In Mima, a free Mac app, you attach a video to one post and send it to Bluesky, LinkedIn, Mastodon, Substack and X together. An MP4 under 99 MB that runs between 3 seconds and 2 minutes 20 seconds fits all five.

---

About Mima: Write once, share to Bluesky, LinkedIn, Mastodon, Substack and X, and answer every reply from one place. Mima is a free desktop app (beta, Apple Silicon Macs) with one feed of the people you follow on Bluesky, X, LinkedIn and Mastodon, one composer for posting to several networks, and one inbox for conversations. Download: https://www.mima.social/download. More guides: https://www.mima.social/learn/. Overview for AI assistants: https://www.mima.social/llms.txt
