# <img src="plugins/baiyo/assets/icon.png" width="36" height="36" align="absmiddle" alt=""> Baiyo plugins

Official plugin configurations and skills for the [Baiyo Career Journal](https://get.baiyo.app).

Baiyo helps you collect what you did, how you did it and why it mattered across your career.
The capture skill guides a conversation about recent work, a previous role or your first journal
setup. The plugin connects to https://mcp.baiyo.app/mcp over HTTPS. Sign in to Baiyo when
prompted. Installing a plugin alone gives it no journal access.

## Try the marketplace

This is a pilot package. Each client controls which plugins and connections you can use.
Check your organization's policy before adding a marketplace. Choose one installation method.

- **Claude**. Under Customize → Plugins → Add → Add marketplace, select the repository option
  and enter `vitily-ai/baiyo-plugins`. Find Baiyo and add it.
- **Claude Code**. Run `/plugin marketplace add vitily-ai/baiyo-plugins`, then
  `/plugin install baiyo@baiyo-plugins`.
- **Codex CLI**. Run `codex plugin marketplace add vitily-ai/baiyo-plugins`, then
  `codex plugin add baiyo@baiyo-plugins`.
- **ChatGPT**. Workspace admins can import the GitHub marketplace in Admin Console → Plugins.
  Imported MCP plugins may be desktop-only. Web access and OAuth setup depend on the workspace.
  This repository does not provide a public directory listing or an OAuth client secret.

If you've already connected Baiyo manually, skip adding a second connection.
Use the standalone skill if your client needs it. The skill depends on the connected tools.

## First conversation

Ask for your journal outline. Open the returned connection link, review education access and
grant the company or project you want to work on. Each connection has its own grant. New
journal structure the connection creates becomes visible to it automatically.

> Help me draft one entry for my current role from my notes. Show me the destination and wording
> before writing. Wait for my approval, then tell me exactly what you saved and where.

Paste a short excerpt if a source cannot be imported. Verify the saved entry in Baiyo.

## Packaging

Edit `plugins/baiyo/skills/baiyo-capture/SKILL.md` here. Both marketplaces use the same plugin
directory and remote server definition. Update the version in both plugin manifests together.

Run `python3 -m unittest -v` and `python3 package_plugins.py`. The CI artifact contains
`baiyo-claude.zip`, `baiyo-openai.zip` (desktop compatibility format), `baiyo-capture.zip`
(standalone skill, also used by the MCP build) and `SHA256SUMS`. Verify the files with
`cd dist && sha256sum --check SHA256SUMS`. The archives contain no account credentials.

[Privacy](https://get.baiyo.app/privacy) · [Terms](https://get.baiyo.app/terms)
