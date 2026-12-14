# Tool-X MCP Server

Tool-X exposes its tool catalog and installation capabilities through the
[Model Context Protocol (MCP)](https://modelcontextprotocol.io). This lets AI
assistants discover, search, and install security tools through a standardized
interface.

## What MCP gives you

| Capability | What you can do |
|------------|-----------------|
| **Discover tools** | List all 411+ tools across 23 categories |
| **Search** | Find tools by keyword (name, category, URL, dependencies) |
| **Install** | Install any catalog tool via Tool-X's existing installer |
| **Check status** | See which tools are already installed |
| **Uninstall** | Remove installed tool binaries |
| **Get help** | Category guidance and install troubleshooting prompts |

## Quick start

### 1. Install Tool-X with MCP support

```bash
apt update && apt install git
git clone https://github.com/xeondesk/Tool-X.git
cd Tool-X
chmod +x install.aex
sh install.aex
```

The `install.aex` bootstrap installs Python, runs `pip install -r requirements.txt`
(which now includes `mcp>=1.0.0`), and runs `install.py`. The `mcp_server.py` entry
point is copied to your `$PATH` as `toolx-mcp`.

### 2. Launch the MCP server

```bash
# stdio transport (for local MCP clients)
toolx-mcp

# or directly
python mcp_server.py
```

The server speaks MCP over stdio by default.

### 3. Connect an MCP client

Configure your MCP client (e.g., Claude Desktop, Cursor, VS Code) to run:

```json
{
  "mcpServers": {
    "toolx": {
      "command": "toolx-mcp"
    }
  }
}
```

## Available MCP tools

| Tool | Description | Example arguments |
|------|-------------|-------------------|
| `search_tools` | Search catalog by keyword and/or category | `{ "query": "nmap", "category": "vulnerability_scanner" }` |
| `get_tool_info` | Get detailed metadata for a tool | `{ "name": "nuclei" }` |
| `install_tool` | Install a tool via Tool-X | `{ "name": "nuclei", "dry_run": true }` |
| `list_installed` | List already-installed tools | `{ "category": "wireless_testing" }` |
| `uninstall_tool` | Remove an installed tool binary | `{ "name": "nmap" }` |
| `update_catalog` | Refresh tool versions from GitHub/GitLab | `{ }` |

### Dry-run mode

Set `"dry_run": true` on `install_tool` to validate without installing:

```json
{ "name": "nuclei", "dry_run": true }
```

Returns what *would* be installed (package manager, dependencies, URL) without
touching the system.

## Available MCP resources

| URI | Description |
|-----|-------------|
| `toolx://catalog` | All tools with metadata (JSON) |
| `toolx://categories` | All categories with labels (JSON) |
| `toolx://status` | Installed vs. not-installed summary (JSON) |
| `toolx://template/{name}` | Detailed metadata for one tool |
| `toolx://category/{category}` | All tools in a category |

## Available MCP prompts

| Prompt | Description |
|--------|-------------|
| `install-help` | Step-by-step guidance for installing a specific tool |
| `category-help` | Explains a category and suggests tools |
| `troubleshoot-install` | Helps debug a failed installation |

## Example: AI assistant installs a tool

```
User: "Install a web vulnerability scanner"

AI: [calls search_tools with category="vulnerability_scanner"]
    → Returns: Nuclei, Wapiti, OWASP Mantis, ...

User: "Install Nuclei"

AI: [calls install_tool with name="nuclei"]
    → "Installed 'nuclei' successfully"

AI: "Nuclei has been installed. Run it with: nuclei -t example.com"
```

## Example client script

See `scripts/mcp_example_client.py` for a complete Python example that connects
to the Tool-X MCP server and installs a tool.

## Security

⚠️ **Use at your own risk.** Tool-X installs third-party tools that may run with
elevated privileges. Review any tool before installing it.

- MCP install runs with the same user privileges as Tool-X
- Tool URLs are fetched from GitHub/GitLab — verify sources you trust
- All installs are logged; use `dry_run` first to preview changes

## Requirements

- Python 3.x
- `mcp>=1.0.0` (installed automatically via `requirements.txt`)
- Tool-X installed (via `install.aex` or `install.py`)

## License

Dual-licensed under MIT and GPL-3.0. See `LICENSE` file for details.
