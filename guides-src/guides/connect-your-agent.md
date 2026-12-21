---
title: Connect your AI agent to Mima
slug: connect-your-agent
summary: Let Claude Desktop, Codex, Claude Code, Goose or another AI app on your Mac search and read your posts, mentions and DMs through Mima.
section: AI agents
order: 1
updated: 2026-12-16
app_version: 0.8.1
related: mcp-server-bluesky-x-linkedin-mastodon
---

Mima can share what it holds with an AI app on the same Mac: your posts, mentions and DMs from Bluesky, LinkedIn, Mastodon, Substack and X. The app can search and read them. It cannot post, send, like or mark anything read.

## Before you start

- You need Mima 0.7.0 or later.
- Install the AI app you want to connect.
- What your agent reads becomes part of its chat. If the agent uses a cloud model, as Claude Desktop and Codex do, that text goes to the company that runs the model. Connect only an agent you would trust with your messages.

## Connect your agent

<!-- include: connect-agent-howto -->

## Check that it works

Open a new chat in your AI app and ask a question about your accounts, such as "How many unread DMs and replies do I have?" The agent answers from what Mima has stored as of its last sync.

If your agent says Mima is not reachable, check that Mima is open and that the **Local MCP server** switch in **Settings > Connectors** is on.

## Turn it off

The **Local MCP server** switch at the top of **Settings > Connectors** turns every connection off at once. To remove Mima from one app, select **Disconnect** on the Claude Desktop or ChatGPT card, then quit and reopen that app.

## Update Mima with an agent connected

<!-- include: update-with-agent -->

## What this connection cannot do

- Mima's integration is read-only. AI Assistants can never accidentally publish posts on your behalf.
- The server is local. Chats on claude.ai and ordinary ChatGPT chats run in the cloud and cannot reach it.
