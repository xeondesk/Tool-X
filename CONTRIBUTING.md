# Contributing to Tool-X

Thank you for considering a contribution to Tool-X! This project is a
menu-driven installer for ~370+ security/hacking tools on Termux and Linux.

## How to contribute

1. **Fork the repository** and create a feature branch from `main`.
2. **Run the app locally** before and after your change:
   ```bash
   python3 Tool-X.py
   ```
3. **Compile-check all Python files:**
   ```bash
   python3 -m py_compile Tool-X.py install.py modules/*.py scripts/*.py
   ```
4. **Run the test suite:**
   ```bash
   pip install pytest
   pytest tests/
   ```
5. **Commit with a clear message**, e.g. `fix: normalize wget install branch`.
6. **Open a pull request** describing what changed and why.

## Code style

- Follow PEP 8 where practical (4-space indentation, `snake_case` functions,
  `CapWords` classes).
- Keep color/ANSI constants in `modules/logo.py` (uppercase) and reference
  them rather than hard-coding escape sequences.
- Avoid `os.system()` with catalog-derived data (URLs, package names,
  dependencies). Use `system.run([...])` from `modules/system.py`, which
  invokes `subprocess.run` without a shell.

## Tool catalog (`core/data.json`)

- Category values must be lowercase snake_case slugs that exist as keys in
  `core/cat.json`.
- To add a tool, append an entry with `name`, `package_name`, `version`,
  `category` (list), `url`, `package_manager` (`git`/`package_manager`/`curl`),
  and `dependency` (list).
- Run `scripts/normalize_catalog.py` after editing categories, then verify
  `pytest tests/test_toolx.py::test_all_tool_categories_exist_in_catjson`.

## Security

Tool-X runs with elevated privileges and executes remote code (git clones,
curls). If you discover a supply-chain or installation vulnerability, please
see [SECURITY.md](SECURITY.md) before opening a public issue.

## License

Dual-licensed under MIT and GPL-3.0. By contributing, you agree your
contributions are licensed under the same terms.
