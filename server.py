"""
MCP server instance and tool dispatch.
"""

from typing import Any

from mcp.server import Server
from mcp.types import Tool, TextContent

from config import DEFAULT_SEARCH_RESULTS, DEFAULT_BROWSE_RESULTS, DEFAULT_NEW_ENTRIES
from tools import (
    get_tool_definitions,
    handle_sep_search,
    handle_sep_get_entry,
    handle_sep_browse,
    handle_sep_random_entry,
    handle_sep_new_entries,
)

app = Server("sep-mcp")


@app.list_tools()
async def list_tools() -> list[Tool]:
    return get_tool_definitions()


@app.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    try:
        if name == "sep_search":
            text = await handle_sep_search(
                arguments["query"],
                arguments.get("max_results", DEFAULT_SEARCH_RESULTS),
            )
        elif name == "sep_get_entry":
            text = await handle_sep_get_entry(
                arguments["entry"],
                arguments.get("section"),
            )
        elif name == "sep_browse":
            text = await handle_sep_browse(
                arguments.get("letter"),
                arguments.get("max_results", DEFAULT_BROWSE_RESULTS),
            )
        elif name == "sep_random_entry":
            text = await handle_sep_random_entry()
        elif name == "sep_new_entries":
            text = await handle_sep_new_entries(arguments.get("max_results", DEFAULT_NEW_ENTRIES))
        else:
            text = f"Unknown tool: {name}"
    except Exception as e:
        text = f"Error in tool '{name}': {e}"

    return [TextContent(type="text", text=text)]
