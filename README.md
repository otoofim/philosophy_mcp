# philosophy-mcp

An MCP server that exposes the Stanford Encyclopedia of Philosophy as callable tools.

The server runs over stdio and is intended for use from an MCP-compatible client such as Claude Desktop, VS Code, or any custom host that can launch Python-based MCP servers.

## Features

- Search SEP entries by keyword or phrase
- Fetch a full SEP article by slug or URL
- Extract a specific section from an article
- Browse the table of contents by letter
- Return a random SEP entry
- List recently published or revised entries

## Tools

### `sep_search`

Search the Stanford Encyclopedia of Philosophy for entries matching a keyword or phrase.

Input:

```json
{
	"query": "free will",
	"max_results": 10
}
```

Notes:

- `query` is required
- `max_results` defaults to `15`
- `max_results` is capped at `50`
- Falls back to a table-of-contents scan if SEP search is unavailable

### `sep_get_entry`

Fetch a SEP article by slug or full URL. Optionally extract a specific section.

Input:

```json
{
	"entry": "free-will",
	"section": "Consequences and Conditional Analysis"
}
```

Notes:

- `entry` is required
- `entry` accepts either a slug such as `aristotle` or a full SEP URL
- If `section` is omitted, the tool returns title, metadata, table of contents, preamble, and a truncated body
- If `section` is provided, matching is case-insensitive substring matching against section headings

### `sep_browse`

Browse the SEP table of contents.

Input:

```json
{
	"letter": "A",
	"max_results": 25
}
```

Notes:

- `letter` is optional; omit it to browse across all entries
- `max_results` defaults to `50`

### `sep_random_entry`

Return a random SEP entry.

Input:

```json
{}
```

### `sep_new_entries`

List the most recently published or revised SEP entries.

Input:

```json
{
	"max_results": 10
}
```

Notes:

- `max_results` defaults to `20`

## Requirements

- Python 3.12+
- [`uv`](https://docs.astral.sh/uv/getting-started/installation/) (recommended) or `pip`
- Network access to `https://plato.stanford.edu`

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/your-username/philosophy_mcp.git
cd philosophy_mcp
```

### 2. Install dependencies

**With `uv` (recommended)**

```bash
uv sync
```

`uv` creates and manages the virtual environment automatically. No activation step is needed — all subsequent `uv run` commands use it transparently.

**With `pip`**

```bash
python3 -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows
pip install -e .
```

### 3. (Optional) Configure environment variables

Copy the example below into a `.env` file at the project root and adjust as needed:

```env
REQUEST_TIMEOUT=30
DEFAULT_SEARCH_RESULTS=10
USER_AGENT=philosophy-mcp/1.0
```

All variables have built-in defaults, so `.env` is optional.

| Variable | Default | Description |
| --- | --- | --- |
| `SEP_BASE_URL` | `https://plato.stanford.edu` | Base URL for SEP |
| `REQUEST_TIMEOUT` | `20` | HTTP timeout in seconds |
| `USER_AGENT` | `sep-mcp/1.0` | User-Agent header used for requests |
| `DEFAULT_SEARCH_RESULTS` | `15` | Default result count for `sep_search` |
| `DEFAULT_BROWSE_RESULTS` | `50` | Default result count for `sep_browse` |
| `DEFAULT_NEW_ENTRIES` | `20` | Default result count for `sep_new_entries` |
| `MAX_SEARCH_RESULTS` | `50` | Hard cap for `sep_search` results |

### 4. Verify the server starts

```bash
uv run python main.py
```

The process should start and block — it is waiting for a client to connect over stdio. Press `Ctrl-C` to stop. If it exits immediately with a traceback, check that dependencies installed correctly.

---

## Connecting to an MCP client

### Claude Desktop

Claude Desktop reads its MCP server list from a JSON config file.

**Config file location**

| Platform | Path |
| --- | --- |
| macOS | `~/Library/Application Support/Claude/claude_desktop_config.json` |
| Windows | `%APPDATA%\Claude\claude_desktop_config.json` |

Open the file (create it if it does not exist) and add the `philosophy` server under `mcpServers`:

**Using `uv` (recommended)**

```json
{
  "mcpServers": {
    "philosophy": {
      "command": "uv",
      "args": ["run", "python", "main.py"],
      "cwd": "/absolute/path/to/philosophy_mcp"
    }
  }
}
```

**Using a virtualenv Python directly**

```json
{
  "mcpServers": {
    "philosophy": {
      "command": "/absolute/path/to/philosophy_mcp/.venv/bin/python",
      "args": ["main.py"],
      "cwd": "/absolute/path/to/philosophy_mcp"
    }
  }
}
```

Replace `/absolute/path/to/philosophy_mcp` with the actual path on your machine (e.g. `/home/alice/projects/philosophy_mcp` or `C:\Users\Alice\projects\philosophy_mcp`).

After saving the file, **restart Claude Desktop**. The tools will appear in the tool list and Claude will call them automatically when relevant.

---

### VS Code (Claude extension or Cline)

If you are using an MCP-capable VS Code extension, add the server to your workspace or user `settings.json`:

```json
{
  "mcp.servers": {
    "philosophy": {
      "command": "uv",
      "args": ["run", "python", "main.py"],
      "cwd": "/absolute/path/to/philosophy_mcp"
    }
  }
}
```

Reload the window (`Ctrl+Shift+P` → **Developer: Reload Window**) after saving.

---

### Claude Code (CLI)

Add the server to your project's `.claude/settings.json` or the global `~/.claude/settings.json`:

```json
{
  "mcpServers": {
    "philosophy": {
      "command": "uv",
      "args": ["run", "python", "main.py"],
      "cwd": "/absolute/path/to/philosophy_mcp"
    }
  }
}
```

Then start Claude Code from any directory — the philosophy tools will be available in every session.

---

## Running the server manually

```bash
# uv
uv run python main.py

# activated virtualenv
python main.py
```

The server communicates over stdio only. Launching it directly in a terminal is useful for confirming it starts without errors, but actual tool calls must come from an MCP client.

---

## Claude Code Skill

The `skills/` directory contains a `/sep` skill for [Claude Code](https://claude.ai/code) that gives Claude a structured research workflow on top of this MCP server.

### Install

Copy the skill file to your Claude Code skills directory:

```bash
cp skills/sep.md ~/.claude/skills/sep.md
```

### Usage

```
/sep free will
/sep what is the difference between act and rule consequentialism?
/sep                    # picks a random entry
```

Claude will search SEP, read the most relevant article(s), and return a structured overview covering the main positions, key thinkers, open debates, and further reading suggestions.

### How it works

1. Calls `sep_search` with your query (or `sep_random_entry` if no query is given)
2. Selects the most relevant entry (or two, if the topic is ambiguous)
3. Calls `sep_get_entry`; follows up with targeted `section` reads for long articles
4. Synthesizes an overview — direct answer first if you asked a specific question, then broader context

---

## Project Structure

```text
.
├── config.py             # Environment-backed settings
├── main.py               # stdio entry point
├── server.py             # MCP server and tool dispatch
├── utils.py              # HTTP and HTML parsing helpers
├── tools/
│   ├── definitions.py    # MCP tool schemas
│   └── handlers.py       # Tool implementations
├── skills/
│   └── sep.md            # Claude Code /sep skill
└── pyproject.toml
```

## Implementation Notes

- HTTP requests are made with `httpx`
- HTML parsing uses `BeautifulSoup`
- Entry text is cleaned before being returned to the client
- Full article output is truncated to keep responses manageable
- Section extraction stops at the next heading when possible

## Limitations

- Output quality depends on the current SEP HTML structure
- Search results rely on SEP's search page and may fall back to title matching only
- Large entries are truncated unless a specific section is requested
- A network connection is required for all tools
