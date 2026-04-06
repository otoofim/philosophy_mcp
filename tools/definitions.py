"""
Tool definitions (list_tools handler).
"""

from mcp.types import Tool

from config import DEFAULT_SEARCH_RESULTS, DEFAULT_BROWSE_RESULTS, DEFAULT_NEW_ENTRIES, MAX_SEARCH_RESULTS


def get_tool_definitions() -> list[Tool]:
    return [
        Tool(
            name="sep_search",
            description=(
                "Search the Stanford Encyclopedia of Philosophy for entries "
                "matching a keyword or phrase. Returns a ranked list of matching "
                "entry titles and their URLs."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Keyword or phrase to search for (e.g. 'free will', 'Kant', 'consciousness')",
                    },
                    "max_results": {
                        "type": "integer",
                        "description": f"Maximum number of results to return (default {DEFAULT_SEARCH_RESULTS}, max {MAX_SEARCH_RESULTS})",
                        "default": DEFAULT_SEARCH_RESULTS,
                    },
                },
                "required": ["query"],
            },
        ),
        Tool(
            name="sep_get_entry",
            description=(
                "Fetch and read a Stanford Encyclopedia of Philosophy article. "
                "Provide either the entry slug (e.g. 'free-will') or a full SEP URL. "
                "Returns the article title, authors, last revised date, preamble, "
                "table of contents, and full text."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "entry": {
                        "type": "string",
                        "description": "Entry slug (e.g. 'free-will', 'aristotle') or full SEP URL",
                    },
                    "section": {
                        "type": "string",
                        "description": "Optional: specific section title to extract (case-insensitive substring match)",
                    },
                },
                "required": ["entry"],
            },
        ),
        Tool(
            name="sep_browse",
            description=(
                "Browse the Stanford Encyclopedia of Philosophy table of contents, "
                "optionally filtered by starting letter. Returns a list of entry titles and URLs."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "letter": {
                        "type": "string",
                        "description": "Single letter A-Z to filter entries (omit for all entries)",
                    },
                    "max_results": {
                        "type": "integer",
                        "description": f"Maximum results to return (default {DEFAULT_BROWSE_RESULTS})",
                        "default": DEFAULT_BROWSE_RESULTS,
                    },
                },
            },
        ),
        Tool(
            name="sep_random_entry",
            description="Return a random Stanford Encyclopedia of Philosophy entry.",
            inputSchema={"type": "object", "properties": {}},
        ),
        Tool(
            name="sep_new_entries",
            description=(
                "List the most recently published or revised entries in the "
                "Stanford Encyclopedia of Philosophy."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "max_results": {
                        "type": "integer",
                        "description": f"Number of recent entries to return (default {DEFAULT_NEW_ENTRIES})",
                        "default": DEFAULT_NEW_ENTRIES,
                    }
                },
            },
        ),
    ]
