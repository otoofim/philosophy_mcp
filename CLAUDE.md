# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install dependencies (requires Python 3.12+)
uv sync

# Run the server (blocks waiting for stdio MCP client)
uv run python main.py

# Run with an activated virtualenv
python main.py
```

There is no test suite or linter configured. The server starts cleanly if dependencies are installed correctly.

## Architecture

This is a Python MCP (Model Context Protocol) server that wraps the Stanford Encyclopedia of Philosophy website as callable tools. It communicates exclusively over **stdio** — no HTTP port is opened.

**Request flow:**

1. `main.py` — entry point; wires `stdio_server` streams to the `app` object from `server.py`
2. `server.py` — registers `list_tools` and `call_tool` handlers on the MCP `Server` instance; dispatches by tool name to handler functions; catches all tool exceptions and returns them as `TextContent` error strings
3. `tools/definitions.py` — returns `Tool` objects (JSON schemas) consumed by `list_tools`
4. `tools/handlers.py` — async handler functions that fetch and parse SEP pages; all network I/O is `httpx` + `BeautifulSoup`
5. `tools/__init__.py` — re-exports everything from `definitions.py` and `handlers.py` for clean imports in `server.py`
6. `utils.py` — shared `fetch()`, `clean_text()`, and `entry_slug()` helpers
7. `config.py` — reads all settings from environment / `.env` via `python-dotenv`; also derives `CONTENTS_URL`, `NEW_URL`, and `RANDOM_URL` from `BASE_URL`

**Key design decisions:**
- `sep_search` falls back to a table-of-contents keyword scan (`_toc_search`) when SEP's search endpoint fails or returns nothing
- `sep_get_entry` truncates full-text output to 6 000 characters; callers should use the `section` parameter for long articles
- Section extraction in `handle_sep_get_entry` uses heading-level comparison (`sib.name <= heading.name`) to stop at the next same-or-higher heading — this is a string comparison (`"h2" <= "h3"` is `True`)
- `handle_sep_random_entry` opens its own `httpx.AsyncClient` directly (instead of `fetch()`) to capture `str(r.url)` after the redirect

**Adding a new tool:**
1. Add the `Tool` schema to `tools/definitions.py`
2. Add the `async def handle_<name>` function to `tools/handlers.py`
3. Re-export the handler from `tools/__init__.py`
4. Add a dispatch branch to `call_tool` in `server.py`

## `/sep` skill

`skills/sep.md` is a Claude Code skill that gives Claude a structured SEP research workflow on top of the MCP tools. Install it with:

```bash
cp skills/sep.md ~/.claude/skills/sep.md
```

Then use `/sep <topic>` or `/sep <question>` in any Claude Code session. With no argument it picks a random entry.

## Environment variables

All have defaults; `.env` is optional.

| Variable | Default |
|---|---|
| `SEP_BASE_URL` | `https://plato.stanford.edu` |
| `REQUEST_TIMEOUT` | `20` |
| `USER_AGENT` | `sep-mcp/1.0` |
| `DEFAULT_SEARCH_RESULTS` | `15` |
| `DEFAULT_BROWSE_RESULTS` | `50` |
| `DEFAULT_NEW_ENTRIES` | `20` |
| `MAX_SEARCH_RESULTS` | `50` |
