# Can I Delete a Cross-Post from Bluesky, Mastodon and Substack at Once?

> Yes. In Mima, a free Mac app, one Delete removes a post from every network you sent it to, as long as Mima can delete all its copies on Bluesky, Mastodon or Substack; a post with a copy Mima can't delete, such as one on X or LinkedIn, has no Delete button.

Topic: Posting · Updated: 2026-12-16 · Source: https://www.mima.social/learn/delete-cross-post-every-network/

## TL;DR

- In [Mima](https://www.mima.social), a post you sent to several networks usually shows as one card in the News Wall. Select **Delete** on that card, and Mima deletes every copy of the post, on every network you sent it to.
- **Delete** acts on the whole send, including copies this card doesn't show. A copy whose text has since changed, for example after an edit on one network, has a card of its own, and it goes too.
- This works only when Mima can delete every copy: on Bluesky, Mastodon or Substack (as a Note). A copy that is still sending counts too.
- If Mima can't delete one of the copies, the card has no **Delete** button. A copy on X or LinkedIn is one example, but not the only one.
- If one copy can't be deleted, the card comes back and Mima names the network to try again.
- Deleting every copy at once arrived in Mima 0.8.1, released on 15 December 2026.

## Where to find it

Your own posts are in the **News Wall**, next to everyone else's. A post you sent to more than one network usually shows once, with a mark for each network it went to. When Mima can delete every copy, **Delete** is the last button in the card's row of actions.

![Two of Rosa Lin's own posts in the News Wall. The first went to Bluesky, Mastodon and Substack, and its row of actions ends with a Delete button. The second went to Bluesky and X, and its row has no Delete button.](https://www.mima.social/site-assets/app/delete-crosspost.webp "A post on Bluesky, Mastodon and Substack has Delete. A post that also went to X does not. People and posts in these pictures are made up.")

## How to delete a cross-post

<!-- steps -->
1. In the News Wall, find the post and select **Delete** on its card.
2. Before you confirm, remember that **Delete** removes every copy you sent together, including copies this card doesn't show. If one copy's text has changed, for example after an edit on one network, that copy has its own card in the News Wall, and it is deleted too. To keep a copy, don't use **Delete** in Mima: delete the copies you don't want on their own networks.
3. Mima asks you to confirm, in a box titled **Delete post**: "Are you sure you want to delete this post? This action cannot be undone." Select **Delete**.
4. The card leaves the News Wall at once, while Mima deletes each copy on its network. When every copy is gone, Mima says **Post deleted**.

If Mima knows you are offline when you select **Delete**, it sends no delete to any network. The card comes back at once, and Mima says "You're offline, so this post can't be deleted. Reconnect to the internet and try again."

## When a copy can't be deleted

Sometimes a network doesn't accept the delete, or doesn't answer in time. Then the card comes back where it was, holding the copies Mima couldn't confirm as deleted, and Mima tells you which network to try again. For example: "Couldn't be deleted on Mastodon, please try again."

A copy on that card isn't always still up. If the connection drops while Mima is deleting, or a network answers late, a delete Mima already sent can still go through afterwards. When it does, Mima takes that copy off the card. Check the network before you select **Delete** again.

If the problem is your account, the message says what to fix and has a button for it. **Re-authenticate** is for an account that needs you to sign in again, and **Reconnect** is for an account you disconnected. Fix the account, then select **Delete** again.

## Copies marked Probably posted

A copy that a network accepted, but that Mima couldn't confirm, shows on a card of its own marked **Probably posted**, with a **Discard** button. **Discard** removes it from Mima only: the post probably stays on the network. Mima's box says so, for example: "This was probably posted to Mastodon. Discarding removes it from Mima only. To remove the post, delete it on Mastodon."

**Delete** on the post's other card doesn't remove a **Probably posted** copy either. Mima tells you, for example: "Mastodon may already have this post, so Mima didn't remove it. Delete it on Mastodon, or discard it from its own card here."

A copy that was never sent, marked **Not sent**, has no post on its network. **Delete** on the post's main card discards it from Mima with the other copies.

## What it doesn't do

- **Delete when Mima can't delete every copy.** Mima reads X and LinkedIn through its Beta Web Connectors, and they can't delete posts. So, for example, a post with a copy on X or LinkedIn has no **Delete** button in Mima, and its copies on Bluesky, Mastodon and Substack stay too. **Delete** also stays hidden while Mima can't yet confirm that every copy's account can delete, for example while it is still checking. Delete each copy on its own network.
- **Delete one copy and keep the others.** **Delete** removes every copy of the send, including copies on other cards. To remove only one, delete it on that network.
- **Delete Substack articles or DMs.** On Substack, Mima deletes Notes only.
- **Undo.** A deleted post is gone from the network, as it would be if you deleted it there.

## FAQ

**Why is there no Delete button on my post?** Mima can't delete at least one copy of it, and that copy can be on another card. For example, a copy on X or LinkedIn, a Substack article, a copy that is still sending to a network Mima can't delete from, or a copy whose account Mima can't yet confirm. Delete each copy on its own network.

**Does deleting in Mima delete the post on Bluesky, Mastodon and Substack too?** Yes. Mima deletes each copy on its network, not only in Mima. The **Discard** button on a **Probably posted** or **Not sent** card is different: it removes that copy from Mima only.

**What happens if I lose my internet connection partway through?** Mima tells you that you are offline, and the card comes back with every copy it couldn't confirm as deleted. A delete Mima sent before the connection dropped can still go through afterwards. When you are back online, check each network, then select **Delete** again for the copies that are still there.

**Does Mima remove my own posts when it clears out old ones?** No. Since Mima 0.8.1, your own posts and replies stay in Mima until you delete them on the network. Mima can't always tell that an older post is yours if you have changed your handle since, so a few of those may still be cleared out.

**Can I delete a reply I sent from Conversations?** Yes, for a network that can delete it. Open the conversation and select **Delete message**, the bin button at the top of your own message.

## Related guides

- [How to Cross-Post to Bluesky, LinkedIn, Mastodon, Substack, and X from a Mac](https://www.mima.social/learn/cross-post-bluesky-x-linkedin-mastodon-mac.md): On an Apple Silicon Mac, Mima lets you write one post for Bluesky, LinkedIn, Mastodon, Substack, and X. It publishes to Bluesky, Mastodon and Substack directly, and for X and LinkedIn it opens each network’s own composer with your post filled in, and you click Post there.
- [Is There a Desktop App for Substack Notes?](https://www.mima.social/learn/substack-notes-desktop-app-mac.md): Yes. Mima is a free Mac app that shows Substack Notes and new articles from the writers you follow beside Bluesky, LinkedIn, Mastodon and X, and lets you post Notes, reply, restack and answer DMs without opening Substack.

---

About Mima: Delete a cross-post once and every copy goes with it. Mima is a free desktop app (beta, Apple Silicon Macs) with one feed of the people you follow on Bluesky, X, LinkedIn and Mastodon, one composer for posting to several networks, and one inbox for conversations. Download: https://www.mima.social/download. More guides: https://www.mima.social/learn/. Overview for AI assistants: https://www.mima.social/llms.txt
