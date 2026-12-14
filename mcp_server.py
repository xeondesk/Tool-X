#!/usr/bin/env python3
"""Tool-X MCP Server entry point.

Run the Model Context Protocol server over stdio:

    python mcp_server.py

Requires: pip install mcp>=1.0.0
"""
from modules.mcp_server import main

if __name__ == "__main__":
    main()
