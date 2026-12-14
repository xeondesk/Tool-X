#!/usr/bin/env python3
"""
mcp_example_client.py
Example MCP client for Tool-X.

Demonstrates connecting to the Tool-X MCP server over stdio and performing
common operations: list categories, search tools, get tool info, and
dry-run an install.

Prerequisites:
    pip install mcp>=1.0.0

Usage:
    python scripts/mcp_example_client.py
"""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

# Ensure the MCP SDK is available
try:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
except ImportError:
    print("ERROR: MCP SDK not installed. Run: pip install mcp>=1.0.0")
    sys.exit(1)


async def main() -> None:
    # Launch the Tool-X MCP server over stdio
    server_params = StdioServerParameters(
        command="python",
        args=["mcp_server.py"],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the MCP session
            await session.initialize()
            print("✓ Connected to Tool-X MCP server\n")

            # 1. List available tools
            print("=== Available MCP tools ===")
            tools_result = await session.list_tools()
            for tool in tools_result.tools:
                print(f"  - {tool.name}: {tool.description}")
            print()

            # 2. List resources
            print("=== Available MCP resources ===")
            resources_result = await session.list_resources()
            for resource in resources_result.resources:
                print(f"  - {resource.uri}: {resource.name}")
            print()

            # 3. Search for vulnerability scanners
            print("=== Searching for 'nmap' ===")
            search_result = await session.call_tool(
                "search_tools",
                {"query": "nmap"},
            )
            print(search_result.content[0].text[:500])
            print()

            # 4. Get info for a specific tool
            print("=== Tool info: nuclei ===")
            info_result = await session.call_tool(
                "get_tool_info",
                {"name": "nuclei"},
            )
            print(info_result.content[0].text[:500])
            print()

            # 5. Dry-run install (safe — doesn't install anything)
            print("=== Dry-run install: nuclei ===")
            dry_run_result = await session.call_tool(
                "install_tool",
                {"name": "nuclei", "dry_run": True},
            )
            print(dry_run_result.content[0].text)
            print()

            # 6. List installed tools
            print("=== Installed tools ===")
            installed_result = await session.call_tool(
                "list_installed",
                {},
            )
            print(installed_result.content[0].text[:500])
            print()

            print("✓ Example client finished")


if __name__ == "__main__":
    asyncio.run(main())
