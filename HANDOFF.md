# a11ycloud-flow — Session Handoff

Use this file at the start of a new VS Code Copilot session to restore context quickly.

---

## What This Repo Is

Standalone Python package extracted from `RubyJane88/a11ycloud`.

- Product direction: CLI + pytest plugin + CI templates for Selenium accessibility testing
- Brand: `a11ycloud-flow`
- Package import: `a11ycloud_flow`
- CLI command: `a11ycloud-flow`
- Plugin name target: `pytest-a11ycloud-flow`

Roadmap source doc (monorepo):
`/Users/rubyjane/Documents/Dev/a11ycloud/seleniumconf/STANDALONE_PRODUCT_ROADMAP_CLAUDE_HANDOFF.md`

---

## Current State (Accurate)

- [x] Repo extracted to `/Users/rubyjane/Documents/Dev/a11ycloud-flow`
- [x] Helpers copied to `src/a11ycloud_flow/helpers/` (13 files including `__init__.py`)
- [x] Supporting references copied to `legacy_reference/`
- [x] CI templates copied to `templates/ci/` (GitHub, GitLab, Azure)
- [x] Legacy tests copied to `tests/legacy_demo/tests/` including `external/`
- [x] `.gitignore` added and junk files cleaned (`.DS_Store`, `__pycache__`)
- [x] `pyproject.toml` fixed enough for editable install
- [x] `src/a11ycloud_flow/__init__.py` added
- [x] `src/a11ycloud_flow/cli.py` placeholder added
- [x] Local editable install succeeds

---

## Local Validation Results

Passed:

- `pip install -e ".[dev]"`
- `python -c "import a11ycloud_flow; print(a11ycloud_flow.__version__)"`
- `a11ycloud-flow --version`

Known test caveat:

- `tests/legacy_demo/tests/test_aria_patterns_unit.py` currently fails collection because it loads helper files from an old hardcoded path (`tests/src/helpers/...`).
- This is a migration-path issue in the legacy test, not a missing helper file in the package.

---

## Do We Have All Necessary Files Copied?

For Phase 0 extraction, yes.

Included:

- Core helper logic (`src/a11ycloud_flow/helpers/*`)
- Original runner/config/docs as references (`legacy_reference/*`)
- Legacy tests (`tests/legacy_demo/tests/*`)
- CI templates (`templates/ci/*`)

Not yet implemented (expected for current phase):

- Production CLI behavior (`scan`, `--fast`, `--full`, outputs)
- Normalized result model and report engine wiring
- Reworked package-native test suite (legacy tests still need path adaptation)

---

## How To Run Locally (Next Session)

From repo root (`/Users/rubyjane/Documents/Dev/a11ycloud-flow`):

1. Activate environment

```bash
source .venv/bin/activate
```

2. Reinstall editable package

```bash
pip install -e ".[dev]"
```

3. Basic health checks

```bash
python -c "import a11ycloud_flow; print(a11ycloud_flow.__version__)"
a11ycloud-flow --version
```

4. Run a focused legacy test (currently expected to fail until path fix)

```bash
pytest -q tests/legacy_demo/tests/test_aria_patterns_unit.py
```

5. Run guardrails

```bash
ruff check .
black --check .
```

---

## Immediate Next Work Items

1. Update legacy tests to import helpers from package path (`a11ycloud_flow.helpers`) instead of hardcoded file paths.
2. Implement CLI subcommand scaffold (`scan`) in `src/a11ycloud_flow/cli.py`.
3. Add package-level tests that validate helper contracts without external-site dependencies.
4. Commit post-fix changes.
5. Install GitHub CLI (`gh`) and push when ready.

---

## GitHub Publish Notes

`gh` CLI is not installed in this environment yet.

```bash
brew install gh
gh auth login
gh repo create RubyJane88/a11ycloud-flow --public --source=. --remote=origin --push
```

---

## Source Monorepo Reference

`/Users/rubyjane/Documents/Dev/a11ycloud`

- Branch used during extraction: `demo/inclusive-testing`
- Original helper source: `demo/inclusive-testing/src/helpers/`
