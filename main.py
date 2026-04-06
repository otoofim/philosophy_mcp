"""
Stanford Encyclopedia of Philosophy (SEP) MCP Server — entry point.

Tools:
  - sep_search       : Search entries by keyword
  - sep_get_entry    : Fetch and read a full entry
  - sep_browse       : List entries by letter
  - sep_random_entry : Get a random entry
  - sep_new_entries  : List recently added/revised entries
"""

import asyncio

from mcp.server.stdio import stdio_server

from server import app


async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())