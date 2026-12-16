# Can I Delete a Cross-Post from Bluesky, Mastodon and Substack at Once?

> Yes. In Mima, a free Mac app, one Delete removes a post from every network you sent it to, as long as all its copies are on Bluesky, Mastodon or Substack; a post that also went to X or LinkedIn has no Delete button.

Topic: Posting · Updated: 2026-12-16 · Source: https://www.mima.social/learn/delete-cross-post-every-network/

## TL;DR

- In [Mima](https://www.mima.social), a post you sent to several networks shows as one card in the News Wall. Select **Delete** on that card, and Mima deletes every copy of the post.
- This works when every copy is on Bluesky, Mastodon or Substack (as a Note).
- Mima can't delete posts on X or LinkedIn. If any copy of a post went out on X or LinkedIn, its card has no **Delete** button, and you delete each copy on its own network.
- If one copy can't be deleted, the card comes back and Mima names the network to try again.
- Deleting every copy at once arrived in Mima 0.8.1, released on 15 December 2026.

## Where to find it

Your own posts are in the **News Wall**, next to everyone else's. A post you sent to more than one network shows once, with a mark for each network it went to. When Mima can delete every copy, **Delete** is the last button in the card's row of actions.

![Two of Rosa Lin's own posts in the News Wall. The first went to Bluesky, Mastodon and Substack, and its row of actions ends with a Delete button. The second went to Bluesky and X, and its row has no Delete button.](https://www.mima.social/site-assets/app/delete-crosspost.webp "A post on Bluesky, Mastodon and Substack has Delete. A post that also went to X does not. People and posts in these pictures are made up.")

## How to delete a cross-post

<!-- steps -->
1. In the News Wall, find the post and select **Delete** on its card.
2. Mima asks you to confirm, in a box titled **Delete post**: "Are you sure you want to delete this post? This action cannot be undone." Select **Delete**.
3. The card leaves the News Wall at once, while Mima deletes each copy on its network. When every copy is gone, Mima says **Post deleted**.

If you are offline, nothing is deleted: the card comes back at once, and Mima says "You're offline, so this post can't be deleted. Reconnect to the internet and try again."

## When a copy can't be deleted

Sometimes one network doesn't accept the delete. Then the card comes back where it was, holding only the copies that are still up, and Mima tells you which network to try again. For example: "Couldn't be deleted on Mastodon, please try again."

If the problem is your account, the message says what to fix and has a button for it. **Re-authenticate** is for an account that needs you to sign in again, and **Reconnect** is for an account you disconnected. Fix the account, then select **Delete** again.

## What it doesn't do

- **Delete on X or LinkedIn.** Mima reads X and LinkedIn through its Beta Web Connectors, and they can't delete posts. Any post with a copy on X or LinkedIn has no **Delete** button in Mima, so its copies on Bluesky, Mastodon and Substack stay too. Delete each copy on its own network.
- **Delete one copy and keep the others.** **Delete** removes every copy of the post. To remove only one, delete it on that network.
- **Delete Substack articles or DMs.** On Substack, Mima deletes Notes only.
- **Undo.** A deleted post is gone from the network, as it would be if you deleted it there.

## FAQ

**Why is there no Delete button on my post?** At least one copy of it is on X or LinkedIn, which Mima can't delete from. Delete that copy on X or LinkedIn, and each of the other copies on its own network.

**Does deleting in Mima delete the post on Bluesky, Mastodon and Substack too?** Yes. Mima deletes each copy on its network, not only in Mima.

**What happens if I lose my internet connection partway through?** Mima stops and tells you that you are offline. The copies it already deleted stay deleted, and the card comes back with the copies that are still up, so you can try again when you are back online.

**Does Mima remove my own posts when it clears out old ones?** No. Since Mima 0.8.1, your own posts and replies stay in Mima until you delete them on the network. Mima can't always tell that an older post is yours if you have changed your handle since, so a few of those may still be cleared out.

**Can I delete a reply I sent from Conversations?** Yes, for a network that can delete it. Open the conversation and select **Delete message**, the bin button at the top of your own message.

## Related guides

- [How to Cross-Post to Bluesky, LinkedIn, Mastodon, Substack, and X from a Mac](https://www.mima.social/learn/cross-post-bluesky-x-linkedin-mastodon-mac.md): On an Apple Silicon Mac, Mima lets you write one post for Bluesky, LinkedIn, Mastodon, Substack, and X. It publishes to Bluesky, Mastodon and Substack directly, and for X and LinkedIn it opens each network’s own composer with your post filled in, and you click Post there.
- [Is There a Desktop App for Substack Notes?](https://www.mima.social/learn/substack-notes-desktop-app-mac.md): Yes. Mima is a free Mac app that shows Substack Notes and new articles from the writers you follow beside Bluesky, LinkedIn, Mastodon and X, and lets you post Notes, reply, restack and answer DMs without opening Substack.

---

About Mima: Delete a cross-post once and every copy goes with it. Mima is a free desktop app (beta, Apple Silicon Macs) with one feed of the people you follow on Bluesky, X, LinkedIn and Mastodon, one composer for posting to several networks, and one inbox for conversations. Download: https://www.mima.social/download. More guides: https://www.mima.social/learn/. Overview for AI assistants: https://www.mima.social/llms.txt
