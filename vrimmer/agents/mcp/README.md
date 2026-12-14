# Connecting an MCP client to Vrimmer

Vrimmer's editor serves MCP to agents on this Mac while a project is open and **External agents** is on (the default). Each setup here runs the CLI the app carries as a stdio server, `vrimmer mcp`: it finds the running editor and its token by itself, so no token goes in your client's settings, and a new port or a replaced token needs no change. A call while Vrimmer is not running is answered with an error that says so.

The setups name `/Applications/Vrimmer.app/Contents/Helpers/vrimmer`. If Vrimmer is somewhere else, `vrimmer agents mcp-config --client NAME` prints the setup with the right path, and the app's **External agents** settings copy it too (**Copy MCP Setup**).

Vrimmer adds itself to Claude Code, Codex, Antigravity and the Gemini CLI by itself while **Connect Claude Code, Codex, Antigravity and Gemini CLI** is on in External agents settings, with the server's address and token. Use the files below for other clients, or when that is off.

| Client | File here | Goes in |
| --- | --- | --- |
| Claude Code | [claude-code.sh](claude-code.sh) | run once in a terminal (or .mcp.json in a project) |
| Claude Desktop | [claude-desktop.json](claude-desktop.json) | ~/Library/Application Support/Claude/claude_desktop_config.json |
| Cursor | [cursor.json](cursor.json) | ~/.cursor/mcp.json (or .cursor/mcp.json in a project) |
| Windsurf | [windsurf.json](windsurf.json) | ~/.codeium/windsurf/mcp_config.json |
| VS Code | [vscode.json](vscode.json) | .vscode/mcp.json in a workspace, or MCP: Add Server |
| Codex | [codex.toml](codex.toml) | ~/.codex/config.toml |
| Gemini CLI | [gemini-settings.json](gemini-settings.json) | ~/.gemini/settings.json |
| Google Antigravity | [antigravity.json](antigravity.json) | ~/.gemini/config/mcp_config.json (restart Antigravity after) |

Merge the `vrimmer` entry into the servers you already have. For Etto, the lean profile, use `"args": ["mcp", "--etto"]` and start Vrimmer with `VRIMMER_ETTO=1`.

A client that speaks Streamable HTTP can also connect to the address directly, with the token: **External agents › Copy client configuration** in the app. See [MCP.md](../docs/guides/MCP.md).
