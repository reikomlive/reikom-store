# Connecting an MCP client

MCP clients on the same computer, such as Claude Code, can read the open project and edit it while you watch. This works on macOS, with nothing to set up: **External agents** and **Live edits** are on by default, so an agent's small batches apply immediately and each is one undo step. Turn either off in **AI settings → External agents** (with Live edits off, each plan needs your approval).

To connect a client by hand, open **External agents** in the AI panel and choose **Copy client configuration**. It contains your access token, so treat it like a password. The `vrimmer` CLI and the Python package need no configuration: the running app shares its address and token with them in `~/Library/Application Support/Vrimmer/agent_session.json`, readable only by you.

The server starts when a project opens, and tools answer only while one is open.

The native Mac app also connects the agent apps it finds by itself while its server listens (ADR 0037): **Claude Code** (`~/.claude.json`), **Codex** (`~/.codex/config.toml`), **Antigravity** (a plugin of its own in `~/.gemini/config/plugins/vrimmer/`) and the **Gemini CLI** (one `vrimmer` entry in `~/.gemini/settings.json`). Each entry goes again when the server stops, the setting is turned off or the app quits, and a `vrimmer` server you added yourself is left alone. Turn it off with **Connect Claude Code, Codex, Antigravity and Gemini CLI** in External agents settings, or "Connect Agent Apps Automatically" in Search commands. The buttons below are for a client set up by hand.

### Connecting with the vrimmer command

Any client that starts an MCP server as a command (Claude Desktop, Cursor,
Windsurf, VS Code and most others) can run the CLI the app carries as a stdio
server. It reads the running editor's address and token from
`agent_session.json` for every message, so no token goes in the client's
settings, and a new port or a replaced token needs no change:

```json
{"mcpServers": {"vrimmer": {"command": "/Applications/Vrimmer.app/Contents/Helpers/vrimmer", "args": ["mcp"]}}}
```

**External agents › Copy MCP Setup** copies this with the app's real path, and
`vrimmer agents mcp-config --client NAME` prints it in each client's own shape
(`claude-code`, `claude-desktop`, `cursor`, `windsurf`, `vscode`, `codex`,
`gemini`, `antigravity`). The agent kit in the app has the same setups in
`Contents/Resources/agents/mcp/`. `["mcp", "--etto"]` reaches the lean Etto
profile. A message sent while Vrimmer is not running is answered with an error
that says so; when the editor starts again with a new session, the command
opens a new one by itself. Each line on stdin is one JSON-RPC message, and calls
run side by side.

### Google Antigravity and the Gemini CLI

Each names a server's address its own way, so the native Mac app has a button for each in **External agents** (and in **Search commands**: "Copy Agent Configuration for Antigravity", "… for Gemini CLI"):

| Client | Button | Goes into | Address key |
| --- | --- | --- | --- |
| Claude Code and most others | **Copy client configuration** | the client's own MCP settings | `"type": "http"`, `url` |
| Google Antigravity (app and command line) | **Copy configuration for Antigravity** | `~/.gemini/config/mcp_config.json`, or `.agents/mcp_config.json` in one workspace | `serverUrl` |
| Gemini CLI | **Copy configuration for Gemini CLI** | `~/.gemini/settings.json` | `httpUrl` |

Merge the `vrimmer` entry into the `mcpServers` you already have. Antigravity reads that file when it starts, so restart it afterwards; Vrimmer then shows under **Customizations → Installed → MCP Servers** with its tools. The server speaks Streamable HTTP only; the Gemini CLI's plain `url` means the older SSE transport, which it does not.

### The edit plan card (MCP Apps)

A host that draws [MCP Apps](https://modelcontextprotocol.io/extensions/apps/overview), such as Antigravity, shows a previewed edit as a card beside the agent's call: the plan's label, what it changes, and where it stands (previewed, waiting for your answer, applied, rejected, out of date, expired). The native Mac app serves it as the resource `ui://vrimmer/edit-plan.html` and links it from `preview_edit`, `preview_template` and `apply_live_edit`. The card only shows. It has no button, it can ask the server for a plan's status and nothing else, and it loads nothing from the network. You still approve or reject in Vrimmer. A client that does not know MCP Apps reads the same text answers as before.

Checked in Antigravity 2.35.2 on 2026-11-26 against the native Mac app: its agent previewed an edit, Antigravity drew the card, and the card went from Previewed to Waiting for your answer when the agent asked, and to Applied when the edit was approved in Vrimmer.

## Profiles

The server has two profiles on the same port, behind the same token and the same checks (loopback only, no browser `Origin`, local `Host`):

| Path | Shown when | `tools/list` | `initialize` |
|---|---|---|---|
| `/mcp` (default) | always | every tool, plus `etto` with Etto on: 13,620 bytes | a short route question (which of Etto, MCP tools, CLI or Python to use; details in `vrimmer guide routes`), then the full instructions: 1,920 bytes |
| `/mcp/etto` (lean, for Etto agents) | only with `VRIMMER_ETTO=1`; otherwise it is an unknown path (404) | only `etto`: 803 bytes | the Etto flow and the ECCL command card generated from Vrimmer's descriptors, and when to offer another route: 1,770 bytes |

A client re-reads its tool list as input on every model turn, so an Etto agent pointed at `/mcp/etto` saves about 12.8 KB per turn. The lean instructions are byte-stable between calls and launches (no times, revisions or session values), so a provider's prompt cache can reuse them. With Etto on, **External agents** also offers **Copy Etto client configuration**, a `vrimmer-etto` server at the lean path. Sizes are whole JSON-RPC response bodies, measured by `test/features/mcp/mcp_test.dart` ("response sizes of both profiles"). See [Etto](ETTO.md).

## How an agent edits

1. `get_timeline` and `list_clips` read the project, and `list_edit_tools` lists the available edit steps.
2. `preview_edit` dry-runs steps and returns what would change, without changing the project. Steps that make files (shapes, textures, cut-outs, sounds) write them to the app's own folder first, as `preview_template` does. A step can name what it makes with `as`, and later steps use it as `$name`. `add_chart` with `data_file` is refused, since the file would be read before you approve.
3. `request_edit` shows the plan to you in Vrimmer.
4. `get_edit_status` reports `applied`, `rejected`, `stale` (the timeline changed first) or `expired` (no answer within 5 minutes).

An applied edit is one undo step.

For continuous work, use `apply_live_edit`, `show_review` and
`get_review_feedback`. Build 0–30 seconds, show that range, then build the next
40 seconds while reading comments between batches. See [Live review](LIVE_REVIEW.md)
for the agent prompt, drawing toolbar, and Python/CLI examples.

A project can report `p9m4x2h7q` with clip `c12` on track `t3`.
Use the IDs returned by reads. For example, pass
`{"plan_id":"pl9m4x2h7q"}` to `request_edit` using the actual `plan_id` from
`preview_edit`. A draft's new timeline IDs are the ones the commit keeps.
ID scopes and prefixes

## Templates

`list_templates` lists ready-made scenes and their inputs. `preview_template` plans one into the open project and returns a `plan_id`, which goes through `request_edit` and `get_edit_status` like any plan, so you still approve it. It goes after the main track, or at `at_ms`; with `replace` it takes the place of the scene starting there (or of what starts up to `replace_to_ms`), keeping sound and subtitles and the old scene's length unless `duration_ms` is given, as `vrimmer template apply --at --replace` does. Media inputs are full file paths or web addresses.

## Agent skills

[`skills/vrimmer-corporate-thriller-edit`](../../skills/vrimmer-corporate-thriller-edit/SKILL.md) teaches an agent to make narration-led business documentaries with these templates, over MCP, the CLI or Python. Install it wherever your agent keeps skills.

[`skills/vrimmer-explainer-animation`](../../skills/vrimmer-explainer-animation/SKILL.md) does the same for monochrome explainer animation (a glowing white world on black, or minimal white line drawings), with the explainer-kit pack and the motion tools: paths, morphs, expressions, parenting, the 2D camera, rolling counters, figures and 3D props.

[`skills/vrimmer-creator-explainer-edit`](../../skills/vrimmer-creator-explainer-edit/SKILL.md) covers warm, fast-paced creator explainer edits combining live footage, illustrated cards, callouts and paced cuts.

To check the server against the official Python client:

```bash
python3.12 -m venv /tmp/mcp-venv
```

```bash
/tmp/mcp-venv/bin/pip install mcp
```

```bash
VRIMMER_MCP_PYTHON=/tmp/mcp-venv/bin/python flutter test test/features/mcp
```

To edit with no app running, use the command line instead. See `docs/guides/CLI.md`.

## Verify an external client against the live macOS app

The native Mac app is the editor agents reach. Check it with the official MCP
TypeScript SDK (already on this Mac inside firebase-tools; `MCP_SDK` points
elsewhere). Start a sandboxed copy so your own app and agent apps are left
alone, then point the check at its session folder:

```bash
open -n /path/to/Vrimmer.app --args --open film.vrim --agents-sandbox /tmp/vh/Library/Application\ Support/Vrimmer --agents-port 47931
```

```bash
VRIMMER_SESSION_DIR="/tmp/vh/Library/Application Support/Vrimmer" node tool/verify_native_agents.mjs info
```

`live "Title"` lands a text clip through `apply_live_edit`; `request "Title"`
previews it, asks with `request_edit`, and waits for your Preview, Approve or
Reject in the window. `HOME=/tmp/vh vrimmer open|live …` and Python with the
same `HOME` reach the same copy.

The Flutter app's integration check, kept while the Flutter app stays, runs a separate process using the official Python
MCP SDK against a real editor window. It reads a temporary sample project,
previews an edit without changing the timeline, requests approval, clicks the
real **Apply edit** button, and verifies the changed clips over MCP. It also
checks ⌘Z undo, rejection, stale-plan refusal after a local edit, and the
`no_project` response after the editor closes.

```bash
python3.12 -m venv /tmp/vrimmer-mcp-venv
/tmp/vrimmer-mcp-venv/bin/pip install mcp
python3 tool/verify_mcp_live.py /tmp/vrimmer-mcp-live-results \
  --python /tmp/vrimmer-mcp-venv/bin/python \
  --workspace /tmp/vrimmer-mcp-live-workspace
```

The check builds and launches a private copy, leaving any running Vrimmer app
and user projects alone. It uses an ephemeral loopback port, an in-memory token
store, and temporary project storage. Connection credentials travel on the
client's stdin and are excluded from screenshots, reports, and command lines.
The output folder contains `report.json`, the test log, and screenshots of the
approval, applied edit, rejection, and stale-plan dialogs. A nonzero exit means
the complete flow did not pass. This validates the official SDK transport; it
does not configure an individual client's saved MCP settings.
