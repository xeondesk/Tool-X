# Tool-X — Project Analysis & Improvement Plan

**Date:** 14 Dec 2026  
**Repository:** Tool-X (Kali Linux hacking-tools installer for Termux & Linux)  
**Status:** Analysis complete — improvement plan draft  
**Prepared for:** Project maintainers / contributors

---

## 1. Executive Summary

Tool-X is a menu-driven Python CLI that installs ~370+ security/hacking tools on Termux (Android) and Linux (Debian/Ubuntu, RHEL/yum, Arch/pacman, Alpine/apk, macOS/brew). It ships a curated tool catalog (`core/data.json`), a system detector (`modules/system.py`), a menu/UI (`modules/menu.py`, `modules/logo.py`), an installer (`install.py`), a shell bootstrapper (`install.aex`), and a GitHub Actions metadata updater.

**Overall finding:** The project is functional in intent but currently **unrunnable** in its checked-out working tree because an in-progress refactor introduced a syntax/indentation error in `modules/logo.py` (line 123). Beyond that, the codebase shows significant defects: duplicate/unreachable logic, misspelled variables causing silent `NameError`s, a malformed test suite, no automated testing in CI, inconsistent tool-catalog data, and several security-risk patterns (`os.system` with unsanitized data, auto `pip install` at import time).

This document provides a baseline analysis, a prioritized defect backlog, and a phased improvement plan.

---

## 2. Project Overview

| Attribute | Detail |
|---|---|
| Purpose | Install ~370+ hacking/security tools in Termux & Linux |
| Entry point | `Tool-X.py` → `modules.menu.main.menu()` |
| Installer | `install.py` (copies `modules/`, `core/`, `Tool-X.py` to system paths) |
| Shell bootstrap | `install.aex` (installs Python, runs `pip install -r requirements.txt`, then `install.py`) |
| Tool catalog | `core/data.json` (371 tools) + `core/cat.json` (15 categories) |
| Enhanced catalog | `core/data_enhanced.json` (GitHub metadata: stars, forks, license, archived) — **not consumed by the app** |
| Version updater | `core/update_versions.py` + `.github/workflows/update.yml` (weekly, commits to `data.json`) |
| Enhancement script | `scripts/enhance_tools_git.py` (normalizes categories, fetches GitHub/GitLab metadata) |
| Tests | `tests/test_toolx.pyY` (misnamed, references nonexistent functions) |
| Licenses | Dual MIT + GPL-3.0 |
| Python deps | `requests`, `idna`, `certifi`, `chardet`, `pyyaml` |

**Supported package managers:** `pkg` (Termux), `apt-get`/`apt` (Debian/Ubuntu), `yum` (RHEL), `apk` (Alpine), `brew` (macOS).  
**Tool install methods:** `git` clone (345 tools), system `package_manager` (24 tools), `curl` (2 tools).

---

## 3. Codebase Inventory

```
/workspaces/Tool-X
├── Tool-X.py              # App entry point (10 lines)
├── install.py             # System installer (73 lines)
├── install.aex            # Shell bootstrap (79 lines)
├── requirements.txt       # 5 Python dependencies
├── LICENSE-MIT, LICENSE-GPL-3.0
├── README.md
├── _config.yml
├── .gitignore
├── core/
│   ├── data.json          # 371 tool definitions
│   ├── data_enhanced.json # GitHub metadata (unused by app)
│   ├── cat.json           # 15 category labels
│   ├── Tool-X, toolx      # Installed CLI wrappers
│   ├── toolx.png, toolx_cat.png
│   └── update_versions.py # Version refresh script
├── modules/
│   ├── __init__.py
│   ├── logo.py            # ASCII UI (BROKEN in working tree — IndentationError)
│   ├── menu.py            # Menu + install logic (324 lines)
│   └── system.py          # OS/package-manager/sudo detector
├── scripts/
│   ├── enhance_tools_git.py # Catalog enrichment (203 lines)
│   └── tests/
├── tests/
│   └── test_toolx.pyY     # Misnamed/incomplete pytest suite
├── .github/
│   ├── workflows/update.yml   # Weekly version auto-update
│   ├── ISSUE_TEMPLATE/        # bug_report.md, feature_request.md
│   └── dependabot.yml         # GitHub Actions weekly updates
```

---

## 4. Current-State Assessment

### What works
- CLI menu structure (show tools, browse by category, update, about, uninstall).
- OS detection covers the major Termux/Linux package managers.
- Install flow for `git`, `package_manager`, `curl` methods exists.
- Catalog enrichment script exists and produces `data_enhanced.json`.
- CI workflow auto-updates tool versions weekly and Dependabot keeps actions current.
- Issue templates exist for bugs and feature requests.

### What is broken / blocked right now
1. **`modules/logo.py` — IndentationError (line 123).** The working-tree refactor converted `logo` class → `Logo` with `@classmethod`/`cls`, but left a dangling line `@{YELLOW}  [ + ] {GREEN}Sorry?` with no `def` declaration and wrong indentation. `python3 -m py_compile` fails; the app cannot start.
2. **`modules/menu.py` — duplicate `if cmd == "1":` (lines 181–182)** and **unreachable `os.system("clear"); logo.exit()` after `break`** (lines 194–196) in `menu()`.
3. **`tests/test_toolx.pyY`** — wrong file extension (`.pyY`), imports `main_menu`/`display_logo`/`system.platform`/`Tool_X` which do not exist; the suite cannot meaningfully run.
4. **`core/data_enhanced.json`** is generated but never read by the application (app reads `data.json` only).
5. Working tree has uncommitted changes to `README.md`, `modules/logo.py`, `modules/menu.py` (partial refactor in flight).

---

## 5. Defects & Issues Found

### P0 — Critical (app will not run / data loss risk)
| # | Issue | Location | Impact |
|---|-------|----------|--------|
| C1 | `IndentationError` + dangling decorator line in `logo.py` | `modules/logo.py:123` | App cannot start; `py_compile` fails |
| C2 | Duplicate `if cmd == "1":` in `menu()` | `modules/menu.py:181–182` | Logic duplication; second branch is dead |
| C3 | Unreachable code after `break` (clear + exit) | `modules/menu.py:194–196` | Dead code; suggests `x`/`X`/`exit` handling was removed unintentionally |
| C4 | `violate` → `violet` rename only partially applied | `modules/menu.py` | Working tree fixed, but committed HEAD still has `violate` NameError paths |

### P1 — High (correctness, stability, security)
| # | Issue | Location | Impact |
|---|-------|----------|--------|
| H1 | `os.system()` with unsanitized tool names/URLs | `modules/menu.py`, `install.py` | Command-injection surface if catalog is compromised |
| H2 | `system.py` auto-runs `pip install requests` at import time with no fallback handling | `modules/system.py:3–7` | Silent failures, unexpected network/PIP usage at import |
| H3 | `connection()` hardcodes Google, no timeout, broad `except:` | `modules/system.py:99–104` | Unreliable offline detection; swallows real errors |
| H4 | `wget` branch downloads twice (`-o` then `-O`), success check inverted | `modules/menu.py:282–300` | Wget installs may misreport success/failure |
| H5 | Installer uses `os.path.exists(system.bin+"/"+package_name)` to confirm install | `modules/menu.py` | Binary name ≠ package name; false negatives/positives |
| H6 | `update()` clones from `threatcode/Tool-X` (upstream) rather than the repo fork/origin | `modules/menu.py:119,138` | Update may overwrite local customizations |
| H7 | No input validation/sanitization on numeric menu input beyond `int()` | `modules/menu.py` | Crash/abuse path on malformed input |

### P2 — Medium (quality, maintainability, data)
| # | Issue | Location | Impact |
|---|-------|----------|--------|
| M1 | Category names inconsistent: 37 distinct values in `data.json` vs 15 in `cat.json`; mixed case (`Exploitation Tools` vs `exploitation_tools`) | `core/data.json`, `core/cat.json` | Category browsing broken/mismatched |
| M2 | `data_enhanced.json` produced but unused; `data.json` is the source of truth but lacks stars/license/archived fields | `core/*.json` | Enrichment work is wasted |
| M3 | Version strings are stale placeholders (`1.0`, `2.0`) for most tools | `core/data.json` | "About" and update info inaccurate |
| M4 | `update_versions.py` hits GitHub API unauthenticated for 371 repos serially — will be rate-limited | `core/update_versions.py` | Weekly CI update likely fails silently |
| M5 | Mixed class/function style (`class logo:` with `self` committed vs `Logo` with `cls` in working tree) | `modules/logo.py` | Refactor inconsistency; confusing for contributors |
| M6 | No `if __name__ == "__main__"` guard in `enhance_tools_git.py` is fine, but script not wired into CI/test | `scripts/enhance_tools_git.py` | Not part of verified pipeline |

### P3 — Low (process, hygiene)
| # | Issue | Location | Impact |
|---|-------|----------|--------|
| L1 | Test file misnamed `test_toolx.pyY` | `tests/test_toolx.pyY` | Pytest won't collect it by default |
| L2 | No CI test job (workflow only updates versions) | `.github/workflows/update.yml` | Regressions ship undetected |
| L3 | No `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md` | repo root | Contributor onboarding weak |
| L4 | `install.aex` has typo `apt -get` (line 17) | `install.aex:17` | Bootstrapping may fail on apt systems |
| L5 | `.gitignore` contents unknown; potential secret/log leakage | `.gitignore` | Needs review |

---

## 6. Risk Assessment

| Risk | Likelihood | Impact | Rating |
|---|---|---|---|
| App fails to launch (C1) | Certain (in working tree) | High | **Critical** |
| Command injection via catalog (H1) | Low | High | High |
| Silent update/version failures (M4, H6) | Medium | Medium | Medium |
| Category browsing broken (M1) | Certain | Medium | Medium |
| Installer false success/failure (H5, H4) | Medium | Medium | Medium |
| Contributor friction / unmergeable refactor | Medium | Medium | Medium |

**Security context:** This is a security-tool installer that runs with `sudo` and executes remote code (git clones, curls). Supply-chain integrity of `data.json` URLs and input sanitization are the highest security concerns.

---

## 7. Improvement Recommendations (Prioritized)

### Phase 1 — Stabilize (P0, do first)
1. **Fix `modules/logo.py`**: remove/complete the dangling `@{YELLOW}` line, restore valid `def already_installed(...)` method, restore consistent indentation so `py_compile` passes.
2. **Reconcile the in-flight refactor**: either complete the `Logo`/`cls` refactor across `logo.py` and `menu.py`, or revert to the committed `logo`/`self` style. Do not leave a half-applied refactor in the working tree.
3. **Fix `menu.py`**: remove duplicate `if cmd == "1":`, restore `x`/`X`/`exit` handling, remove unreachable code after `break`.
4. **Verify app runs**: `python3 Tool-X.py` starts and menu displays without error.

### Phase 2 — Harden (P1)
5. Add input validation and whitelisting for menu commands.
6. Replace/validate `os.system()` calls; prefer `subprocess.run([...], shell=False)` with argument lists; avoid passing catalog URLs/names through a shell.
7. Fix `connection()`: add timeout, target a reliable endpoint, narrow exception handling.
8. Fix `wget` double-download and inverted success check.
9. Improve install confirmation (check actual tool binary, not just package name).
10. Point `update()` at the repository's own origin remote (or make it configurable).
11. Remove auto `pip install` at import time in `system.py`; declare `requests` in `requirements.txt` and fail loudly if missing.

### Phase 3 — Data quality (P2)
12. Normalize `data.json` categories to match `cat.json` (single source of truth, lowercase slugs).
13. Merge `data_enhanced.json` fields (stars, forks, license, archived) back into `data.json` or make the app consume `data_enhanced.json`.
14. Add GitHub token support to `update_versions.py` / `enhance_tools_git.py` to avoid rate limits.
15. Refresh stale version placeholders via the enrichment script.

### Phase 4 — Testing & CI (P2/P3)
16. Rename `test_toolx.pyY` → `test_toolx.py`; rewrite tests against real module APIs (`main.menu`, `tools.install` with monkeypatched `os.system`, `system.connection`).
17. Add a CI test job (pytest on push/PR) alongside the existing weekly version-update workflow.
18. Add `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`.
19. Fix `install.aex` typo `apt -get` → `apt-get`.

---

## 8. Suggested Roadmap

| Phase | Focus | Target |
|---|---|---|
| 1 | Stabilize | App compiles & launches; menu navigable |
| 2 | Harden | No shell injection; reliable network/offline detection; correct wget flow |
| 3 | Data | Consistent categories; enriched catalog consumed by app |
| 4 | Verify | Test suite passes in CI; contribution docs in place |
| 5 | Polish | README/install docs updated; release tag |

Suggested cadence: Phase 1 within 1 week (unblocks all development); Phases 2–3 over the next 2–4 weeks; Phase 4 ongoing.

---

## 9. Success Metrics

- `python3 -m py_compile` passes on all `.py` files (exit 0).
- `python3 Tool-X.py` launches and displays the main menu without exceptions.
- `pytest tests/` collects and passes all tests; CI test job green on every PR.
- Category count in `data.json` matches `cat.json` exactly (15 categories).
- `data.json` includes stars/forks/license/archived for every GitHub-sourced tool.
- Zero `os.system()` calls with unsanitized catalog-derived strings.

---

## 10. Appendix — Key file snapshot (committed HEAD vs working tree)

| File | Committed state | Working-tree state | Note |
|---|---|---|---|
| `modules/logo.py` | `class logo` with `self`, lowercase colors, `{violate}` | `class Logo` with `cls`, uppercase colors, `{white}`; **broken** (IndentationError line 123) | In-flight refactor |
| `modules/menu.py` | `{violate}` refs → NameError on invalid input | `{violet}` fixed | Partially fixed in tree |
| `tests/test_toolx.pyY` | Exists, references nonexistent APIs | Same | Misnamed, non-functional |
| `README.md` | Credits `rajkumardusad` | Credits `threatcode` | Trivial doc fix |
| `core/data_enhanced.json` | Present, unused | Same | Enrichment output not consumed |

---

**Next step:** Review this analysis with maintainers, agree on priority ordering, then begin Phase 1 (fix `logo.py` and `menu.py` so the app runs again).
