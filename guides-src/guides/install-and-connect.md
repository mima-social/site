---
title: Install Mima and connect your first network
slug: install-and-connect
summary: Download Mima for your Mac, open it, and sign in to Bluesky, Mastodon, X or LinkedIn so Mima can start collecting your feeds.
section: Get started
order: 1
updated: 2026-11-30
app_version: 0.7.0
related: find-your-way-around, connect-your-agent
---

Mima is a free beta for Apple Silicon Macs. Setting it up takes a few minutes: install it, agree to the terms, and connect at least one network.

## Install and open Mima

<!-- steps -->
1. Download Mima from [mima.social/download](https://www.mima.social/download). You get a .dmg file.
2. Open the .dmg and drag **Mima** onto **Applications**.
3. Open Mima from your Applications folder.
4. On the welcome screen, read the **Terms of Use** and the **Privacy Notice**. Tick **I am 18 or over and I agree to the Terms of Use and Privacy Notice.**, then select **Get started**.

## Choose a network

Mima now asks you to connect an account. You need one to continue, and you can add the others at any time. Mima connects one account per network.

1. Select the network you use most.

   ![Mima's first setup screen, titled Welcome to Mima. Five tiles: Bluesky, sign in with your browser. X (Web Connector), marked Beta, log in to X in Mima. X (OAuth), coming soon and greyed out. LinkedIn (Web Connector), marked Beta. Mastodon, connect with your instance. Below them, a Continue button that is not yet available.](/site-assets/app/onboard-networks.webp "Pick a network to connect. Continue becomes available once one account is connected. This picture is a recreation of the screen, not a screenshot.")
2. Follow the steps for that network below.

### Bluesky

<!-- steps -->
1. Select **Bluesky**, then **Connect Bluesky**.
2. Bluesky opens in your default browser. Sign in there. Mima never sees your password, and you do not need an app password.
3. Return to Mima. The Bluesky tile now says **Connected**.

### Mastodon

<!-- steps -->
1. Select **Mastodon**.
2. Type your Mastodon address, such as `@you@mastodon.social`, or only your server, such as `mastodon.social`.
3. Select **Connect Mastodon**. Your browser opens so you can authorize Mima. Your password is not shared with Mima.

### X or LinkedIn

X and LinkedIn connect through a Beta feature that Mima calls a Web Connector.

<!-- steps -->
1. Select **X (Web Connector)** or **LinkedIn (Web Connector)**.
2. Read the warning, **Experimental Feature - Use with Caution**. Using this connector may violate the platform's Terms of Service, and your account could be suspended or banned. To go on, select **I Understand, Continue**.
3. Sign in on the platform's own login page, which opens inside Mima. Mima does not store your password.

On X and LinkedIn, Mima reads your timeline, mentions and DMs. To post or reply there, Mima opens the platform's own composer with your text filled in, and you select Post on the platform.

## Finish setting up

<!-- steps -->
1. When at least one tile says **Connected**, select **Continue**.
2. Choose whether to turn on **Thread Summaries**, Mima's optional AI feature. It stays off unless you turn it on. If you turn it on, the next screen asks how to run it: **Download Local Model** (about 2 GB, works offline) or **Use API Key** (your own OpenAI, Anthropic or Google key, which sends the text to that provider).
3. Choose which usage data to share with the people who make Mima.
4. On the last screen you can sign up for updates or join the Discord. Both are optional. Select **Finish**.

To connect another network later, open **Settings > Accounts**.
