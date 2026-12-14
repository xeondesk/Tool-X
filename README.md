# Tool-X

Tool-X is a menu-driven installer for ~370+ security and hacking tools on
Termux (Android) and Linux. It detects your OS and package manager, then lets
you browse and install tools by name or by category.

<p align="center">
<img width="53%" src="core/toolx.png"/>
<img width="38%" src="core/toolx_cat.png"/>
</p>

--------------------------------------------------------------------------------

## Features

- **~371 tools** across 23 categories (Information Gathering, Vulnerability Scanner,
  Exploitation Tools, Wireless Testing, Forensics Tools, Web Hacking, Stress Testing,
  Sniffing & Spoofing, Password Attacks, Maintaining Access, IP-Tracking, Mobile Security,
  Network Scanning, Package, Post Exploitation, Privacy & Anonymization, Remote Access,
  Social Engineering, DDoS, Web Server, Termux OS, Programming Language, Security)
- Install by **tool name** or browse by **category**
- Supports install methods: `git` clone, system package manager, `wget`, `curl`
- Automatic **OS/package-manager detection** (Termux/pkg, Debian/apt, RHEL/yum,
  Alpine/apk, macOS/brew)
- **Self-update** from the repository origin
- Weekly automated version updates via GitHub Actions
- Tested with `pytest`; contributions welcome (see CONTRIBUTING.md)

--------------------------------------------------------------------------------

## Operating System Requirements

Tool-X works on any of the following operating systems:

- **Android** (using the Termux app)
- **Linux** (Debian/Ubuntu — `apt`, RHEL/CentOS — `yum`, Alpine — `apk`)
- **macOS** (Homebrew — `brew`)

--------------------------------------------------------------------------------

## How to Install

Open the terminal and type the following commands.

```bash
apt update
apt install git
git clone https://github.com/NxPKG/Tool-X.git
cd Tool-X
chmod +x install.aex
sh install.aex   # if this does not work, try ./install.aex
```

The bootstrap script (`install.aex`) installs Python if needed, installs the
Python dependencies from `requirements.txt`, and runs the system installer
(`install.py`), which copies Tool-X to your system paths.

--------------------------------------------------------------------------------

## How to Use

Run `Tool-X` (or `toolx`) from your terminal. Enter a number at the prompt:

- **(1)** : Show all available tools, then type a tool's number to install it
- **(2)** : Show tools by category, then pick a category and a tool to install
- **(3)** : Update Tool-X from the repository origin
- **(4)** : About Us (version, tool count, license)
- **(x)** : Exit the tool

After installation, run `Tool-X` or `toolx` from anywhere in your terminal.

--------------------------------------------------------------------------------

## Tool Catalog

The full list of installable tools is maintained in `core/data.json` with
categories defined in `core/cat.json`. Every category used by a tool must
exist as a key in `cat.json`. After editing categories, run:

```bash
python3 scripts/normalize_catalog.py
pytest tests/
```

Tool metadata (stars, forks, license, archived status) is enriched from
GitHub/GitLab via `scripts/enhance_tools_git.py` (set `GITHUB_TOKEN` for a
higher API rate limit).

--------------------------------------------------------------------------------

## Testing & CI

Run the test suite locally:

```bash
pip install pytest
pytest tests/
```

CI runs `py_compile` and `pytest` on every push and pull request
(`.github/workflows/ci.yml`).

--------------------------------------------------------------------------------

## Contributing

Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on how to
contribute, code style, and how to add new tools to the catalog.

## Code of Conduct

Please see [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## Security

Please see [SECURITY.md](SECURITY.md) for our vulnerability reporting policy
and safe-use disclaimer.

--------------------------------------------------------------------------------

## Acknowledgments

Tool-X was originally created by [threatcode]. This version includes
modifications and new features by [nxpkg].

## License

This project is dual-licensed under the terms of the MIT License and the
GNU General Public License v3.0 (GPL-3.0). You may choose either license to
govern your use of this project. See the `LICENSE` file for details.

**Warning**

Use this tool at your own risk! The maintainers are not responsible for how
the installed tools are used or for any harm resulting from their use. Only
install tools you intend to use, and only on systems you own or are
authorized to test.
