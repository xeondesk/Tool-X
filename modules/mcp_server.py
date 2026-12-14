"""
mcp_server.py
Model Context Protocol (MCP) server for Tool-X.

Exposes Tool-X's tool catalog and installation capabilities as MCP
resources, tools, and prompts so AI assistants can discover, search,
and install security tools through a standardized protocol.

Transports:
    - stdio (default, for CLI/MCP clients)
    - Optional SSE/HTTP can be added later.

Usage:
    python mcp_server.py          # run stdio server
    python -m modules.mcp_server  # alternative entry

Environment:
    TOOLX_DATA_PATH   - override path to core/data.json
    TOOLX_CAT_PATH    - override path to core/cat.json
"""

from __future__ import annotations

import asyncio
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Lazy MCP import: the core catalog logic works without the MCP SDK installed.
# The SDK is only required when actually serving over MCP transport.
# ---------------------------------------------------------------------------
try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import (
        CallToolRequest,
        CallToolResult,
        GetPromptRequest,
        GetPromptResult,
        ListPromptsRequest,
        ListPromptsResult,
        ListResourcesRequest,
        ListResourcesResult,
        ListToolsRequest,
        ListToolsResult,
        Prompt,
        PromptArgument,
        PromptMessage,
        ReadResourceRequest,
        ReadResourceResult,
        Resource,
        TextContent,
        TextResourceContents,
        Tool,
    )
    _MCP_AVAILABLE = True
except ImportError:  # pragma: no cover - MCP SDK not installed
    _MCP_AVAILABLE = False

    # Minimal stubs so the module can be imported/tested without the SDK.
    class Server:  # type: ignore[no-redef]
        def __init__(self, *a, **k):
            pass

    stdio_server = None  # type: ignore[assignment]


# ---------------------------------------------------------------------------
# Catalog paths
# ---------------------------------------------------------------------------
_BASE_DIR = Path(__file__).resolve().parent.parent
_DEFAULT_DATA_PATH = _BASE_DIR / "core" / "data.json"
_DEFAULT_CAT_PATH = _BASE_DIR / "core" / "cat.json"


def _load_json(path: str | Path) -> dict[str, Any]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# Core catalog model (testable without MCP SDK)
# ---------------------------------------------------------------------------
class ToolXCatalog:
    """In-memory model of the Tool-X catalog and install state."""

    def __init__(self, data_path: str | Path | None = None,
                 cat_path: str | Path | None = None):
        self.data_path = Path(data_path) if data_path else _DEFAULT_DATA_PATH
        self.cat_path = Path(cat_path) if cat_path else _DEFAULT_CAT_PATH
        self.data: dict[str, dict[str, Any]] = {}
        self.categories: dict[str, str] = {}
        self._reload()

    def _reload(self) -> None:
        self.data = _load_json(self.data_path)
        self.categories = _load_json(self.cat_path)

    # -- read helpers -------------------------------------------------------

    def list_tools(self) -> list[dict[str, Any]]:
        return [{"name": k, **v} for k, v in self.data.items()]

    def list_categories(self) -> list[dict[str, str]]:
        return [{"key": k, "label": v} for k, v in self.categories.items()]

    def get_tool(self, name: str) -> dict[str, Any] | None:
        return self.data.get(name)

    def tools_by_category(self, category: str) -> list[dict[str, Any]]:
        return [
            {"name": k, **v}
            for k, v in self.data.items()
            if category in v.get("category", [])
        ]

    def search_tools(self, query: str,
                     category: str | None = None) -> list[dict[str, Any]]:
        """Search tools by keyword and/or category.

        Results are ranked: exact name match first, then tools in the
        requested category, then keyword matches.
        """
        q = query.lower()
        results: list[tuple[int, dict[str, Any]]] = []
        for key, item in self.data.items():
            if category and category not in item.get("category", []):
                continue
            haystack = " ".join([
                key,
                item.get("name", "") or "",
                " ".join(item.get("category", [])),
                item.get("url", "") or "",
            ]).lower()
            if q not in haystack:
                continue
            # Relevance score: lower = more relevant
            score = 0
            if key.lower() == q or item.get("name", "").lower() == q:
                score = 0  # exact name match
            elif category and category in item.get("category", []):
                score = 1  # category match
            elif q in key.lower() or q in item.get("name", "").lower():
                score = 2  # keyword in name
            else:
                score = 3  # keyword elsewhere
            results.append((score, {"name": key, **item}))
        results.sort(key=lambda x: (x[0], x[1]["name"].lower()))
        return [item for _, item in results]

    # -- install state ------------------------------------------------------

    def _tool_binary_path(self, name: str) -> str | None:
        """Best-guess path where a tool binary might live."""
        import os as _os
        item = self.data.get(name)
        if not item:
            return None
        pm = item.get("package_manager", "")
        pkg = item.get("package_name", name)
        home = _os.getenv("HOME", "")
        if pm == "git":
            return f"{home}/{pkg}"
        if pm in ("package_manager", "curl", "wget"):
            return f"{home}/{pkg}"
        # package managers install to PATH; check common bins
        for bin_dir in ("/usr/bin", "/bin", "/usr/local/bin",
                        "/data/data/com.termux/files/usr/bin"):
            p = f"{bin_dir}/{pkg}"
            if _os.path.exists(p):
                return p
        return None

    def is_installed(self, name: str) -> bool:
        path = self._tool_binary_path(name)
        return bool(path and os.path.exists(path))

    def list_installed(self, category: str | None = None) -> list[dict[str, Any]]:
        results: list[dict[str, Any]] = []
        for key, item in self.data.items():
            if category and category not in item.get("category", []):
                continue
            if self.is_installed(key):
                results.append({"name": key, **item, "installed": True})
        return results

    # -- install / uninstall -----------------------------------------------

    def install_tool(self, name: str, dry_run: bool = False) -> dict[str, Any]:
        """Install a tool via Tool-X's existing install logic.

        Args:
            name: Tool name (catalog key)
            dry_run: If True, validate but do not install

        Returns:
            dict with ok, name, message, and optional fields
        """
        item = self.data.get(name)
        if not item:
            return {"ok": False, "error": f"Tool '{name}' not found in catalog"}

        if self.is_installed(name):
            return {"ok": False, "error": f"Tool '{name}' is already installed",
                    "already_installed": True}

        if dry_run:
            return {
                "ok": True,
                "name": name,
                "dry_run": True,
                "message": f"Would install '{name}'",
                "package_manager": item.get("package_manager"),
                "dependencies": item.get("dependency", []),
                "url": item.get("url"),
            }

        try:
            # Import lazily so the MCP server can start without a full
            # Tool-X installation (data.json only).
            from modules.menu import tools  # type: ignore
            t = tools()
            t.install(name)

            # Verify installation actually happened
            if self.is_installed(name):
                return {"ok": True, "name": name,
                        "message": f"Installed '{name}' successfully",
                        "installed": True}
            else:
                return {"ok": False, "name": name,
                        "error": f"Install of '{name}' completed but binary not found",
                        "installed": False}
        except Exception as exc:  # pragma: no cover - runtime install path
            return {"ok": False, "name": name,
                    "error": str(exc)}

    def uninstall_tool(self, name: str) -> dict[str, Any]:
        """Mark a tool for removal. Best-effort using the binary path."""
        item = self.data.get(name)
        if not item:
            return {"ok": False, "error": f"Tool '{name}' not found in catalog"}

        path = self._tool_binary_path(name)
        if path and os.path.exists(path):
            try:
                os.remove(path)
                return {"ok": True, "name": name,
                        "message": f"Removed '{path}'"}
            except OSError as exc:
                return {"ok": False, "name": name,
                        "error": f"Cannot remove '{path}': {exc}"}
        return {"ok": False, "name": name,
                "error": f"Tool '{name}' binary not found at '{path}'"}


# ---------------------------------------------------------------------------
# MCP server (only active when the SDK is installed)
# ---------------------------------------------------------------------------
class ToolXMCPServer:
    """Wrapper that registers MCP resources/tools/prompts against the catalog."""

    def __init__(self, catalog: ToolXCatalog | None = None):
        self.catalog = catalog or ToolXCatalog()
        self.server: Server | None = None
        if _MCP_AVAILABLE:
            self._build_server()

    # -- server construction ----------------------------------------------

    def _build_server(self) -> None:
        assert _MCP_AVAILABLE
        self.server = Server("toolx")

        cat = self.catalog

        # ----- resources/list -----
        async def _handle_list_resources(req) -> ListResourcesResult:
            return ListResourcesResult(resources=[
                Resource(
                    uri="toolx://catalog",
                    name="Full Tool Catalog",
                    description="All tools in core/data.json with metadata",
                    mimeType="application/json",
                ),
                Resource(
                    uri="toolx://categories",
                    name="Tool Categories",
                    description="All categories with labels",
                    mimeType="application/json",
                ),
                Resource(
                    uri="toolx://status",
                    name="Installation Status",
                    description="Summary of installed vs. not installed tools",
                    mimeType="application/json",
                ),
                Resource(
                    uri="toolx://template/{name}",
                    name="Individual Tool",
                    description="Detailed metadata for a specific tool",
                    mimeType="application/json",
                ),
                Resource(
                    uri="toolx://category/{category}",
                    name="Tools by Category",
                    description="All tools within a given category",
                    mimeType="application/json",
                ),
            ])

        # ----- resources/read -----
        async def _handle_read_resource(req) -> ReadResourceResult:
            uri = req.params.uri
            if uri == "toolx://catalog":
                content = json.dumps(cat.list_tools(), indent=2)
            elif uri == "toolx://categories":
                content = json.dumps(cat.list_categories(), indent=2)
            elif uri == "toolx://status":
                total = len(cat.data)
                installed = sum(1 for k in cat.data if cat.is_installed(k))
                content = json.dumps({
                    "total": total,
                    "installed": installed,
                    "not_installed": total - installed,
                }, indent=2)
            elif uri.startswith("toolx://template/"):
                name = uri[len("toolx://template/"):]
                tool = cat.get_tool(name)
                if not tool:
                    raise ValueError(f"Tool '{name}' not found")
                content = json.dumps(tool, indent=2)
            elif uri.startswith("toolx://category/"):
                category = uri[len("toolx://category/"):]
                content = json.dumps(cat.tools_by_category(category), indent=2)
            else:
                raise ValueError(f"Unknown resource URI: {uri}")
            return ReadResourceResult(contents=[
                TextResourceContents(uri=uri, mimeType="application/json", text=content)
            ])

        # ----- tools/list -----
        async def _handle_list_tools(req) -> ListToolsResult:
            return ListToolsResult(tools=[
                Tool(
                    name="search_tools",
                    description="Search the Tool-X catalog by keyword and/or category",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "query": {"type": "string",
                                      "description": "Search keyword"},
                            "category": {"type": "string",
                                         "description": "Filter by category key"},
                        },
                        "additionalProperties": False,
                    },
                ),
                Tool(
                    name="get_tool_info",
                    description="Get detailed metadata for a specific tool",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "name": {"type": "string",
                                     "description": "Tool name (catalog key)"},
                        },
                        "required": ["name"],
                        "additionalProperties": False,
                    },
                ),
                Tool(
                    name="install_tool",
                    description="Install a tool via Tool-X (runs the existing installer)",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "name": {"type": "string",
                                     "description": "Tool name (catalog key)"},
                            "dry_run": {"type": "boolean",
                                        "description": "Validate without installing"},
                        },
                        "required": ["name"],
                        "additionalProperties": False,
                    },
                ),
                Tool(
                    name="list_installed",
                    description="List tools that are already installed",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "category": {"type": "string",
                                         "description": "Filter by category key"},
                        },
                        "additionalProperties": False,
                    },
                ),
                Tool(
                    name="uninstall_tool",
                    description="Remove an installed tool binary",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "name": {"type": "string",
                                     "description": "Tool name (catalog key)"},
                        },
                        "required": ["name"],
                        "additionalProperties": False,
                    },
                ),
                Tool(
                    name="update_catalog",
                    description="Refresh tool versions from GitHub/GitLab",
                    inputSchema={
                        "type": "object",
                        "properties": {},
                        "additionalProperties": False,
                    },
                ),
            ])

        # ----- tools/call -----
        async def _handle_call_tool(req) -> CallToolResult:
            name = req.params.name
            arguments = req.params.arguments or {}

            if name == "search_tools":
                results = cat.search_tools(
                    arguments.get("query", ""),
                    arguments.get("category"),
                )
                return CallToolResult(content=[
                    TextContent(type="text", text=json.dumps(results, indent=2))
                ])

            if name == "get_tool_info":
                tool = cat.get_tool(arguments["name"])
                if not tool:
                    return CallToolResult(content=[
                        TextContent(type="text", text=json.dumps(
                            {"error": f"Tool '{arguments['name']}' not found"},
                            indent=2))
                    ])
                return CallToolResult(content=[
                    TextContent(type="text", text=json.dumps(tool, indent=2))
                ])

            if name == "install_tool":
                result = await asyncio.to_thread(
                    cat.install_tool,
                    arguments["name"],
                    dry_run=arguments.get("dry_run", False),
                )
                return CallToolResult(content=[
                    TextContent(type="text", text=json.dumps(result, indent=2))
                ])

            if name == "list_installed":
                results = cat.list_installed(arguments.get("category"))
                return CallToolResult(content=[
                    TextContent(type="text", text=json.dumps(results, indent=2))
                ])

            if name == "uninstall_tool":
                result = cat.uninstall_tool(arguments["name"])
                return CallToolResult(content=[
                    TextContent(type="text", text=json.dumps(result, indent=2))
                ])

            if name == "update_catalog":
                return CallToolResult(content=[
                    TextContent(type="text", text=json.dumps(
                        {"ok": False,
                         "error": "Use scripts/enhance_tools_git.py "
                                  "or the update.yml workflow"},
                        indent=2))
                ])

            return CallToolResult(content=[
                TextContent(type="text", text=json.dumps(
                    {"error": f"Unknown tool: {name}"}, indent=2))
            ])

        # ----- prompts/list -----
        async def _handle_list_prompts(req) -> ListPromptsResult:
            return ListPromptsResult(prompts=[
                Prompt(
                    name="install-help",
                    description="Guidance on safely installing a specific tool",
                    arguments=[
                        PromptArgument(
                            name="name",
                            description="Tool name",
                            required=True,
                        ),
                    ],
                ),
                Prompt(
                    name="category-help",
                    description="Explain what a category contains and which tools to pick",
                    arguments=[
                        PromptArgument(
                            name="category",
                            description="Category key",
                            required=True,
                        ),
                    ],
                ),
                Prompt(
                    name="troubleshoot-install",
                    description="Help debug a failed installation",
                    arguments=[
                        PromptArgument(
                            name="name",
                            description="Tool name that failed",
                            required=True,
                        ),
                        PromptArgument(
                            name="error",
                            description="Error message",
                            required=False,
                        ),
                    ],
                ),
            ])

        # ----- prompts/get -----
        async def _handle_get_prompt(req) -> GetPromptResult:
            name = req.params.name
            arguments = req.params.arguments or {}

            if name == "install-help":
                tool_name = arguments.get("name", "the tool")
                tool = cat.get_tool(tool_name)
                deps = ", ".join(tool.get("dependency", [])) if tool else "none"
                pm = tool.get("package_manager", "unknown") if tool else "unknown"
                return GetPromptResult(
                    description=f"Install help for {tool_name}",
                    messages=[
                        {
                            "role": "user",
                            "content": {
                                "type": "text",
                                "text": (
                                    f"To install **{tool_name}**:\n"
                                    f"- Package manager: {pm}\n"
                                    f"- Dependencies: {deps}\n"
                                    f"- Run: `Tool-X` → option 1 → select {tool_name}\n"
                                    f"- Or via MCP: `install_tool` with name='{tool_name}'\n"
                                    f"⚠️  Use at your own risk — review the tool before installing."
                                ),
                            },
                        },
                    ],
                )
            if name == "category-help":
                category = arguments.get("category", "")
                tools = cat.tools_by_category(category)
                names = ", ".join(t["name"] for t in tools[:10])
                return GetPromptResult(
                    description=f"Category help for {category}",
                    messages=[
                        {
                            "role": "user",
                            "content": {
                                "type": "text",
                                "text": (
                                    f"Category **{category}** contains {len(tools)} tools.\n"
                                    f"Examples: {names}\n"
                                    f"Browse with `Tool-X` → option 2 → select this category.\n"
                                    f"Or via MCP: `search_tools` with category='{category}'."
                                ),
                            },
                        },
                    ],
                )
            if name == "troubleshoot-install":
                tool_name = arguments.get("name", "the tool")
                error = arguments.get("error", "unknown error")
                return GetPromptResult(
                    description=f"Troubleshoot install of {tool_name}",
                    messages=[
                        {
                            "role": "user",
                            "content": {
                                "type": "text",
                                "text": (
                                    f"Installation of **{tool_name}** failed.\n"
                                    f"- Error: {error}\n"
                                    f"- Check network connectivity (`Tool-X` → option 3)\n"
                                    f"- Verify dependencies are installed\n"
                                    f"- Try again: `install_tool` with name='{tool_name}'\n"
                                    f"- If it persists, report with the full error output."
                                ),
                            },
                        },
                    ],
                )
            raise ValueError(f"Unknown prompt: {name}")

        # Register all handlers
        self.server.add_request_handler("resources/list", ListResourcesRequest, _handle_list_resources)
        self.server.add_request_handler("resources/read", ReadResourceRequest, _handle_read_resource)
        self.server.add_request_handler("tools/list", ListToolsRequest, _handle_list_tools)
        self.server.add_request_handler("tools/call", CallToolRequest, _handle_call_tool)
        self.server.add_request_handler("prompts/list", ListPromptsRequest, _handle_list_prompts)
        self.server.add_request_handler("prompts/get", GetPromptRequest, _handle_get_prompt)

    # -- serving ----------------------------------------------------------

    async def run_stdio(self) -> None:
        """Run the MCP server over stdio."""
        if not _MCP_AVAILABLE or self.server is None:
            raise RuntimeError(
                "MCP SDK not installed. Run: pip install mcp>=1.0.0")
        assert stdio_server is not None
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                self.server.create_initialization_options(),
            )


def main() -> None:
    """CLI entry point: python mcp_server.py"""
    server = ToolXMCPServer()
    if not _MCP_AVAILABLE:
        print("ERROR: MCP SDK not installed. Run: pip install mcp>=1.0.0",
              file=sys.stderr)
        sys.exit(1)
    asyncio.run(server.run_stdio())


if __name__ == "__main__":
    main()
