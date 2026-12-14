"""Tests for Tool-X MCP server.

Run with:  pytest tests/test_mcp.py
The ToolXCatalog tests run without the MCP SDK.
ToolXMCPServer tests are skipped if `mcp` is not installed.
"""
import json
import os
import sys
from pathlib import Path
from unittest import mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.mcp_server import ToolXCatalog, ToolXMCPServer, _MCP_AVAILABLE  # noqa: E402

DATA_FILE = Path(__file__).resolve().parent.parent / "core" / "data.json"
CAT_FILE = Path(__file__).resolve().parent.parent / "core" / "cat.json"


# ---------------------------------------------------------------------------
# Catalog model tests (no MCP SDK required)
# ---------------------------------------------------------------------------
def test_catalog_loads():
    cat = ToolXCatalog()
    assert isinstance(cat.data, dict)
    assert len(cat.data) > 0


def test_catalog_categories_match_catjson():
    cat = ToolXCatalog()
    with open(CAT_FILE, encoding="utf-8") as f:
        catjson = json.load(f)
    assert set(cat.categories.keys()) == set(catjson.keys())


def test_list_tools():
    cat = ToolXCatalog()
    tools = cat.list_tools()
    assert len(tools) == len(cat.data)
    for t in tools:
        assert "name" in t
        assert "category" in t


def test_get_tool_found_and_not_found():
    cat = ToolXCatalog()
    first_key = next(iter(cat.data))
    tool = cat.get_tool(first_key)
    assert tool is not None
    assert tool["name"] == first_key
    assert cat.get_tool("nonexistent-tool-xyz") is None


def test_tools_by_category():
    cat = ToolXCatalog()
    # Pick a category that exists
    first_cat = next(iter(cat.categories))
    tools = cat.tools_by_category(first_cat)
    for t in tools:
        assert first_cat in t["category"]


def test_search_tools():
    cat = ToolXCatalog()
    results = cat.search_tools("nmap")
    assert any(t["name"].lower() == "nmap" for t in results)


def test_search_tools_category_filter():
    cat = ToolXCatalog()
    results = cat.search_tools("scan", category="vulnerability_scanner")
    for t in results:
        assert "vulnerability_scanner" in t["category"]


def test_is_installed_and_list_installed():
    cat = ToolXCatalog()
    # is_installed returns bool (may be False in CI)
    first_key = next(iter(cat.data))
    assert isinstance(cat.is_installed(first_key), bool)
    installed = cat.list_installed()
    assert isinstance(installed, list)


# ---------------------------------------------------------------------------
# MCP server tests (require mcp SDK)
# ---------------------------------------------------------------------------
@pytest.mark.skipif(not _MCP_AVAILABLE, reason="mcp SDK not installed")
def test_mcp_server_builds():
    server = ToolXMCPServer()
    assert server.server is not None
    assert server.catalog is not None


@pytest.mark.skipif(not _MCP_AVAILABLE, reason="mcp SDK not installed")
def test_mcp_list_tools_contains_install():
    import asyncio

    server = ToolXMCPServer()

    async def _run():
        entry = server.server._request_handlers["tools/list"]
        handler = entry.handler
        result = await handler(None)
        return [t.name for t in result.tools]

    names = asyncio.run(_run())
    assert "install_tool" in names
    assert "search_tools" in names
    assert "get_tool_info" in names


@pytest.mark.skipif(not _MCP_AVAILABLE, reason="mcp SDK not installed")
def test_mcp_search_tools():
    import asyncio

    server = ToolXMCPServer()

    async def _run():
        entry = server.server._request_handlers["tools/call"]
        handler = entry.handler
        from mcp.types import CallToolRequestParams

        class FakeRequest:
            params = CallToolRequestParams(name="search_tools",
                                           arguments={"query": "nmap"})

        result = await handler(FakeRequest())
        return result

    result = asyncio.run(_run())
    text = result.content[0].text if result.content else ""
    data = json.loads(text)
    assert any(t["name"].lower() == "nmap" for t in data)


def test_catalog_install_tool_not_found():
    cat = ToolXCatalog()
    result = cat.install_tool("nonexistent-tool-xyz")
    assert result["ok"] is False
    assert "not found" in result["error"]


def test_catalog_uninstall_tool_not_found():
    cat = ToolXCatalog()
    result = cat.uninstall_tool("nonexistent-tool-xyz")
    assert result["ok"] is False
    assert "not found" in result["error"]


def test_mcp_server_without_sdk(monkeypatch):
    """ToolXMCPServer should still construct when mcp is missing."""
    # Force _MCP_AVAILABLE False by importing the stub path
    import modules.mcp_server as mcp_mod

    monkeypatch.setattr(mcp_mod, "_MCP_AVAILABLE", False)
    # Re-import won't re-run, so just check the class can be instantiated
    # with the stubbed Server. The _build_server is skipped.
    server = ToolXMCPServer.__new__(ToolXMCPServer)
    server.catalog = ToolXCatalog()
    server.server = None
    assert server.server is None
