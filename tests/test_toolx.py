"""Test suite for Tool-X.

Run with:  pytest tests/
"""
import json
import os
import sys
from unittest import mock

import pytest

# Ensure the repository root (containing the `modules` package) is importable
# regardless of the working directory pytest is invoked from.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Adjust the import paths based on your project layout.
from modules import menu as menu_module
from modules import system as system_module

DATA_FILE = os.path.join(os.path.dirname(__file__), "..", "core", "data.json")
CAT_FILE = os.path.join(os.path.dirname(__file__), "..", "core", "cat.json")


# ---------------------------------------------------------------------------
# Data file tests
# ---------------------------------------------------------------------------
def test_data_file_exists():
    """Ensure core/data.json exists."""
    assert os.path.isfile(DATA_FILE), "data.json is missing in core/"


def test_cat_file_exists():
    """Ensure core/cat.json exists."""
    assert os.path.isfile(CAT_FILE), "cat.json is missing in core/"


def test_data_file_valid_json():
    """Check that core/data.json is valid JSON and a dict."""
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    assert isinstance(data, dict), "data.json should contain a JSON object"
    assert len(data) > 0, "data.json should not be empty"


def test_cat_file_valid_json():
    """Check that core/cat.json is valid JSON and a dict."""
    with open(CAT_FILE, "r", encoding="utf-8") as f:
        cat = json.load(f)
    assert isinstance(cat, dict), "cat.json should contain a JSON object"


def test_all_tool_categories_exist_in_catjson():
    """Every category used by a tool must be defined in cat.json."""
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    with open(CAT_FILE, "r", encoding="utf-8") as f:
        cat = json.load(f)
    cat_keys = set(cat.keys())
    missing = []
    for key, item in data.items():
        for c in item.get("category", []):
            if c not in cat_keys:
                missing.append((key, c))
    assert not missing, f"Tools reference categories missing from cat.json: {missing}"


def test_categories_are_normalized():
    """Category keys should be lowercase, deduplicated, snake_case slugs."""
    import re

    slug_re = re.compile(r"^[a-z0-9_]+$")
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    for key, item in data.items():
        cats = item.get("category", [])
        assert cats, f"{key}: category list should not be empty"
        assert len(cats) == len(set(cats)), f"{key}: categories should be deduplicated"
        for c in cats:
            assert slug_re.match(c), (
                f"{key}: category '{c}' is not a lowercase snake_case slug"
            )


# ---------------------------------------------------------------------------
# Menu module tests
# ---------------------------------------------------------------------------
def test_menu_module_has_required_functions():
    """Ensure menu.py exposes the expected classes and methods."""
    required = [
        ("main", "menu"),
        ("main", "category"),
        ("main", "update"),
        ("main", "about"),
        ("main", "install_tools"),
        ("tools", "__init__"),
        ("tools", "install"),
    ]
    for cls_name, func_name in required:
        cls = getattr(menu_module, cls_name, None)
        assert cls is not None, f"menu module is missing class {cls_name}"
        assert hasattr(cls, func_name), (
            f"menu.{cls_name} is missing method {func_name}"
        )


# ---------------------------------------------------------------------------
# System module tests
# ---------------------------------------------------------------------------
def test_system_module_has_required_functions():
    """Ensure system.py exposes the expected methods."""
    for func_name in ("run", "connection", "origin_url"):
        assert hasattr(system_module.sys, func_name), (
            f"system.sys is missing method {func_name}"
        )


def test_origin_url_returns_none_or_str(monkeypatch):
    """origin_url() should return a string or None, never raise."""
    sysinst = system_module.sys()
    # Simulate git being unavailable.
    with mock.patch.object(system_module.subprocess, "run", side_effect=FileNotFoundError):
        result = sysinst.origin_url()
    assert result is None or isinstance(result, str)


def test_connection_returns_bool(monkeypatch):
    """connection() should return a bool even when requests raises."""
    sysinst = system_module.sys()

    class FakeResp:
        ok = False

    monkeypatch.setattr(
        system_module.requests,
        "get",
        lambda *a, **k: (_ for _ in ()).throw(system_module.requests.RequestException("boom")),
    )
    assert sysinst.connection() is False


# ---------------------------------------------------------------------------
# Entry point smoke test
# ---------------------------------------------------------------------------
def test_toolx_py_imports_without_running():
    """Tool-X.py should be importable without launching the menu."""
    try:
        import Tool_X  # noqa: F401  (module name has a hyphen on disk)
    except ImportError:
        pytest.skip("Tool-X.py cannot be imported directly (hyphenated filename)")


def test_tools_init_loads_data(monkeypatch):
    """tools.__init__ should load data.json and cat.json without network."""
    # Avoid hitting the network via system.connection() inside install paths;
    # __init__ only reads files.
    tools_instance = menu_module.tools()
    assert isinstance(tools_instance.data, dict)
    assert isinstance(tools_instance.category_data, dict)
    assert len(tools_instance.names) == len(tools_instance.data)
    assert len(tools_instance.category) == len(tools_instance.category_data)
