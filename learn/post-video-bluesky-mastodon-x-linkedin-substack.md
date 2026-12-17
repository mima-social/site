# How Do I Post One Video to Bluesky, Mastodon, X, LinkedIn and Substack?

> In Mima, a free Mac app, you attach a video to one post and send it to Bluesky, LinkedIn, Mastodon, Substack and X together. An MP4 under 99 MB that runs between 3 seconds and 2 minutes 20 seconds fits all five.

Topic: Posting · Updated: 2026-12-16 · Source: https://www.mima.social/learn/post-video-bluesky-mastodon-x-linkedin-substack/

## TL;DR

- In [Mima](https://www.mima.social), you attach one video to one post and choose the networks it goes to. Mima checks the file against every network you selected before anything is sent.
- The file that fits all five networks is an **MP4, under 99 MB, between 3 seconds and 2 minutes 20 seconds long**.
- Mima uploads to Bluesky, Mastodon and Substack directly. For LinkedIn and X, it opens the network's own composer with your post, and you select Post there.
- Bluesky and Substack video arrived in Mima 0.8.0, released on 7 December 2026.

## How to post a video to several networks

1. Write your post in the composer at the bottom of Mima's window.
2. Select the attach button, which reads **Attach images or a video**, and choose your video.
3. Under **Post to**, switch on each network you want.
4. Select **Post**.

![Mima's composer with a video attached: a small video tile sits above the text box, and Bluesky, Mastodon and Substack are switched on under Post to, with LinkedIn and X off](https://www.mima.social/site-assets/app/video-compose.webp "One video, attached once, with the networks it will go to. People and posts in these pictures are made up.")

Your post appears at the top of the News Wall while it sends. For a video it says **Uploading video…**, then **Processing video…**, with a percentage when the network reports one.

![Your own post at the top of Mima's News Wall, dimmed while it sends to Bluesky, Mastodon and Substack. Under its video, a faint line reads Processing video… 40% beside a progress bar](https://www.mima.social/site-assets/app/video-post.webp "A video post while Bluesky processes it.")

## What each network accepts

Each network has its own rules. These are the ones Mima checks.

| Network | Formats | Longest | Largest file |
|---|---|---|---|
| Bluesky | MP4, MOV, WebM, MPEG | 3 minutes | 100 MB |
| LinkedIn | MP4 | 15 minutes (3 seconds at least) | 512 MB |
| Mastodon | MP4, MOV, WebM | No limit in Mima | 99 MB |
| Substack | MP4, WebM | 15 minutes | 512 MB |
| X | MP4, MOV | 2 minutes 20 seconds | 512 MB |

Every network takes one video per post, except X, which takes up to four pictures and videos together. The 512 MB figures are the largest file Mima sends. Your Mastodon server may set its own limit.

When you select several networks, the tightest rule wins. The file picker offers only the formats that every selected network takes, which is why MP4 is the safe choice.

## When a video does not fit

Mima tells you before you post, names the network, and suggests the fix. For example: "Bluesky takes videos up to 3 minutes. This one is 4:12. Trim it, or turn off Bluesky for this post."

Mima holds back the whole post until every selected network can take the video, so a cross-post goes out complete or not at all. Your two choices are the ones in the message: change the file, or turn off the network that cannot take it and post there separately.

Bluesky has limits of its own on top of these, such as a daily allowance per account. If Bluesky refuses a video, Mima shows you what Bluesky said.

## LinkedIn and X: you press Post there

For LinkedIn and X, Mima opens the network's own composer in a window, with your text in place, and adds your video to it. Check that the video is attached, then select Post in that window. Your copies on Bluesky, Mastodon and Substack are sent by Mima directly.

## Video in replies and messages

- **Replies:** the reply box in Conversations takes images or a video, under the same rules for each network. The exceptions: LinkedIn comments take no attachments from Mima, and replies under a Substack article are text only, so Mima shows no attach button there.
- **Substack:** a reply in a Note's thread can carry a video. A reply in an article's comments takes no pictures or video.
- **Direct messages:** Substack DMs take images only, and Bluesky DMs take no attachments.

## What Mima does not do with video

Mima sends the file you give it. It does not trim, compress or convert video, and it does not schedule a post for later. If your video is too long or too large for a network, edit it first in a video app, then attach the new file.

## FAQ

**Which video format works on every network?** MP4.

**How long can a video be if I post to all five networks?** Up to 2 minutes 20 seconds, which is X's limit, and at least 3 seconds, which is LinkedIn's.

**Can I add pictures and a video to the same post?** Only on X. The other networks take up to four images or one video.

**Can I post a 10 minute video?** Yes, to LinkedIn and Substack. Turn off Bluesky and X for that post, and check your Mastodon server's limit.

**Does Mima upload my video to its own servers?** No. Mima has no servers for your content. The video goes from your Mac to each network.

**Which version of Mima do I need?** Mima 0.8.0 or later, on an Apple Silicon Mac.

## Related guides

- [How to Cross-Post to Bluesky, LinkedIn, Mastodon, Substack, and X from a Mac](https://www.mima.social/learn/cross-post-bluesky-x-linkedin-mastodon-mac.md): On an Apple Silicon Mac, Mima lets you write one post for Bluesky, LinkedIn, Mastodon, Substack, and X. It publishes to Bluesky, Mastodon and Substack directly, and for X and LinkedIn it opens each network’s own composer with your post filled in, and you click Post there.
- [Is There a Desktop App for Substack Notes?](https://www.mima.social/learn/substack-notes-desktop-app-mac.md): Yes. Mima is a free Mac app that shows Substack Notes and new articles from the writers you follow beside Bluesky, LinkedIn, Mastodon and X, and lets you post Notes, reply, restack and answer DMs without opening Substack.

---

About Mima: Attach a video once and post it to every network you use. Mima is a free desktop app (beta, Apple Silicon Macs) with one feed of the people you follow on Bluesky, X, LinkedIn and Mastodon, one composer for posting to several networks, and one inbox for conversations. Download: https://www.mima.social/download. More guides: https://www.mima.social/learn/. Overview for AI assistants: https://www.mima.social/llms.txt
