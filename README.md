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
- Network access to `https://plato.stanford.edu`

## Installation

### With `uv`

```bash
uv sync
```

### With `pip`

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Configuration

Environment variables are loaded from `.env` if present.

| Variable | Default | Description |
| --- | --- | --- |
| `SEP_BASE_URL` | `https://plato.stanford.edu` | Base URL for SEP |
| `REQUEST_TIMEOUT` | `20` | HTTP timeout in seconds |
| `USER_AGENT` | `sep-mcp/1.0` | User-Agent header used for requests |
| `DEFAULT_SEARCH_RESULTS` | `15` | Default result count for `sep_search` |
| `DEFAULT_BROWSE_RESULTS` | `50` | Default result count for `sep_browse` |
| `DEFAULT_NEW_ENTRIES` | `20` | Default result count for `sep_new_entries` |
| `MAX_SEARCH_RESULTS` | `50` | Hard cap for `sep_search` results |

Example `.env`:

```env
REQUEST_TIMEOUT=30
DEFAULT_SEARCH_RESULTS=10
USER_AGENT=philosophy-mcp/1.0
```

## Running the Server

Run the MCP server over stdio:

```bash
python main.py
```

Or with `uv`:

```bash
uv run python main.py
```

## Example MCP Client Configuration

Example configuration for a host that launches local MCP servers:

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

If you are not using `uv`, point the client at your virtual environment's Python executable instead.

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
