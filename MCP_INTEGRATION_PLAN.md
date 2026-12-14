# Tool-X — MCP (Model Context Protocol) Integration Plan

**Project:** Tool-X (hacking-tools installer for Termux & Linux)  
**Goal:** Expose Tool-X's tool catalog and installation capabilities as an MCP server so AI assistants can discover, search, and install security tools through a standardized protocol.  
**Status:** Plan draft  
**MCP Specification:** https://modelcontextprotocol.io

---

## 1. Overview

MCP (Model Context Protocol) is a standardized interface that lets AI assistants (clients) interact with external tools/servers. By wrapping Tool-X in an MCP server, AI assistants can:

- List all available tools and categories
- Search the tool catalog by name, category, or keyword
- Get detailed metadata for a tool (version, dependencies, URL, license, stars)
- Install tools through Tool-X's existing install flow
- Check if a tool is already installed
- Get installation status and errors

This turns Tool-X from a CLI-only installer into a programmable service that AI agents can drive.

---

## 2. Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   AI Assistant (MCP Client)                 │
│  (e.g., Claude, custom agent, Cursor, VS Code Copilot)      │
└──────────────────┬──────────────────────────────────────────┘
                   │ stdio / SSE / HTTP
                   ▼
┌─────────────────────────────────────────────────────────────┐
│                 Tool-X MCP Server (Python)                  │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐    │
│  │ Resources   │  │   Tools     │  │    Prompts      │    │
│  │ - catalog   │  │ - install   │  │ - install-help  │    │
│  │ - tool/{id} │  │ - search    │  │ - category-help │    │
│  │ - categories│  │ - uninstall │  │                 │    │
│  │ - status    │  │ - list-inst │  │                 │    │
│  └─────────────┘  │ - info      │  └─────────────────┘    │
│                   └─────────────┘                         │
│                   │                                       │
│                   ▼                                       │
│          ┌────────────────┐                               │
│          │  Tool-X Core   │  (existing data.json,         │
│          │  (data.json,   │   cat.json, menu.py, system.py)│
│          │   menu.py)     │                               │
│          └────────────────┘                               │
└─────────────────────────────────────────────────────────────┘
```

**Transport:** Start with `stdio` (simplest, works with `npx`/CLI clients). Add optional `SSE`/`streamable-HTTP` for remote access.

**Language:** Python (matches existing codebase). Use the official `mcp` Python SDK (`pip install mcp`).

---

## 3. MCP Capabilities to Expose

### 3.1 Resources (read-only data)

| Resource URI | Description |
|-------------|-------------|
| `toolx://catalog` | Full tool catalog (all 411+ tools with metadata) |
| `toolx://categories` | List of all 23 categories with tool counts |
| `toolx://tool/{name}` | Detailed info for a specific tool |
| `toolx://status` | Installation status summary (installed vs. not installed) |
| `toolx://category/{cat}` | All tools within a category |

### 3.2 Tools (actions the assistant can invoke)

| Tool Name | Description | Arguments |
|-----------|-------------|-----------|
| `search_tools` | Search catalog by keyword/category | `query`, `category` |
| `get_tool_info` | Get full metadata for a tool | `name` |
| `install_tool` | Install a tool via Tool-X | `name` |
| `list_installed` | Check which tools are installed | `category` (optional) |
| `uninstall_tool` | Remove an installed tool | `name` |
| `update_catalog` | Refresh tool versions from GitHub | none |

### 3.3 Prompts (templated assistant guidance)

| Prompt Name | Description |
|-------------|-------------|
| `install-help` | Guidance on installing a specific tool safely |
| `category-help` | Explain what a category contains and which tools to pick |
| `troubleshoot-install` | Help debug a failed installation |

---

## 4. Implementation Plan

### Phase 1 — MCP Server Core (Week 1)

| Task | Description | Files |
|------|-------------|-------|
| Add `mcp` dependency | Add `mcp>=1.0` to `requirements.txt` | `requirements.txt` |
| Create MCP server module | Implement `McpServer` with resources + tools | `modules/mcp_server.py` |
| Wrapper for catalog reads | Expose `data.json`/`cat.json` as MCP resources | `modules/mcp_server.py` |
| Wrapper for install actions | Call existing `tools.install()` via MCP tools | `modules/mcp_server.py` |
| CLI entry point | `python -m modules.mcp_server` or `toolx-mcp` | `mcp_server.py` (root) |
| Test MCP server locally | Run with `mcp inspector` or stdio client | `tests/test_mcp.py` |

### Phase 2 — Installation Integration (Week 1-2)

| Task | Description |
|------|-------------|
| Reuse `menu.tools.install()` | MCP `install_tool` delegates to existing install logic |
| Capture install output | Stream `os.system`/subprocess output back through MCP |
| Check install state | Detect if tool binary exists post-install |
| Error handling | Map Tool-X errors to MCP error responses |

### Phase 3 — Search & Discovery (Week 2)

| Task | Description |
|------|-------------|
| Full-text search | Search tool names, descriptions, categories |
| Category filtering | Browse by any of the 23 categories |
| Sorting | By stars, name, or install status |
| Resource templates | `toolx://tool/{name}` URI templating |

### Phase 4 — Packaging & Distribution (Week 2-3)

| Task | Description |
|------|-------------|
| Install script | Add `mcp` to `install.aex` / `requirements.txt` |
| CLI alias | `toolx-mcp` command to launch the MCP server |
| Documentation | `MCP.md` usage guide for AI assistants |
| Example client | Sample script showing an AI installing a tool via MCP |

### Phase 5 — Hardening & Security (Week 3)

| Task | Description |
|------|-------------|
| Input validation | Sanitize tool names before passing to install |
| Dry-run mode | `--dry-run` flag to preview installs without executing |
| Audit log | Log all MCP-initiated installs to `~/.toolx/mcp.log` |
| Sandbox warning | Explicit risk warning in MCP tool descriptions |

---

## 5. File Structure (proposed additions)

```
/workspaces/Tool-X
├── mcp_server.py                 # New: MCP server entry point
├── modules/
│   ├── mcp_server.py             # New: MCP server implementation
│   └── mcp_resources.py          # New: Resource URI handlers
├── requirements.txt              # Add: mcp>=1.0.0
├── install.aex                   # Add: pip install mcp
├── MCP.md                        # New: MCP usage documentation
├── tests/
│   └── test_mcp.py               # New: MCP server tests
└── .github/workflows/
    └── mcp.yml                   # New: MCP CI workflow
```

---

## 6. Example MCP Interactions

### List all vulnerability scanners
```json
// Client → Server: resources/list
// Server → Client: toolx://catalog filtered by category=vulnerability_scanner
```

### Install a tool
```json
// Client → Server: tools/call { name: "install_tool", arguments: { name: "nuclei" } }
// Server delegates to Tool-X menu.tools.install("Nuclei")
// Server → Client: "Installed Successfully: nuclei"
```

### Search tools
```json
// Client → Server: tools/call { name: "search_tools", arguments: { query: "wireless" } }
// Server → Client: [ { name: "Wifite", category: ["wireless_testing"], ... } ]
```

---

## 7. Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `mcp` | >=1.0.0 | Official MCP Python SDK |
| (existing) | `requests` | Already used for network/version updates |

Add to `requirements.txt`:
```
mcp>=1.0.0
```

Add to `install.aex`:
```
pip install mcp
```

---

## 8. Security Considerations

| Risk | Mitigation |
|------|------------|
| Arbitrary tool installation via AI | Require explicit confirmation; log all installs |
| Malicious tool URLs | Validate URLs are from known GitHub/GitLab domains |
| Command injection | Use `subprocess.run([...], shell=False)` (already done in Phase 2) |
| Sensitive system access | MCP server runs with same user privileges as Tool-X; document risk |
| Credential leakage | MCP server never exposes API keys or tokens |

---

## 9. Testing Plan

| Test | Description |
|------|-------------|
| `test_mcp_server_starts` | Server initializes without errors |
| `test_list_resources` | All 4 resource URIs return valid data |
| `test_search_tools` | Search returns matching tools |
| `test_install_tool_mock` | `install_tool` calls `tools.install()` with correct name (mocked) |
| `test_invalid_tool` | Installing nonexistent tool returns MCP error |
| `test_category_resource` | `toolx://category/{cat}` returns correct tools |

---

## 10. Success Metrics

- MCP server starts and responds to `initialize` handshake
- All catalog resources accessible via `toolx://` URIs
- `install_tool` successfully installs a tool through existing Tool-X flow
- AI assistant can discover and install a tool end-to-end via MCP
- CI workflow runs MCP tests on every push

---

## 11. Timeline (estimated)

| Phase | Duration | Deliverable |
|-------|----------|-------------|
| Phase 1 — Core | 1 week | Working MCP server with resources + basic tools |
| Phase 2 — Install | 1 week | `install_tool` works end-to-end |
| Phase 3 — Search | 3 days | Search & category browsing |
| Phase 4 — Packaging | 3 days | `mcp_server.py`, CLI alias, docs |
| Phase 5 — Hardening | 1 week | Security, logging, dry-run, CI |
| **Total** | **~3 weeks** | Production-ready MCP server |

---

## 12. Next Steps

1. Review and approve this plan
2. Create `modules/mcp_server.py` with the MCP server implementation
3. Add `mcp` to `requirements.txt` and `install.aex`
4. Write `tests/test_mcp.py`
5. Add `.github/workflows/mcp.yml` CI
6. Document in `MCP.md`
