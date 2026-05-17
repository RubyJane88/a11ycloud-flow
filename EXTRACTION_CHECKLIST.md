# a11ycloud-flow Extraction Checklist

This file tracks what to extract from the current monorepo into the standalone
`a11ycloud-flow` repository.

## Status

- [ ] Extraction not started
- [ ] Folder moved outside monorepo root
- [ ] Helpers copied
- [ ] Supporting files copied
- [ ] CI templates copied
- [ ] Verification complete
- [ ] Automation guardrails passed (lint/tests/secrets)
- [ ] New repo initialized and first commit created

## Paths

- Source monorepo root: `/Users/rubyjane/Documents/Dev/a11ycloud`
- Source demo project:
  `/Users/rubyjane/Documents/Dev/a11ycloud/demo/inclusive-testing`
- Destination standalone repo: `/Users/rubyjane/Documents/Dev/a11ycloud-flow`

## Step-by-Step Commands

Run in order:

```bash
export SRC=/Users/rubyjane/Documents/Dev/a11ycloud/demo/inclusive-testing
export DST=/Users/rubyjane/Documents/Dev/a11ycloud-flow
```

```bash
if [ -d /Users/rubyjane/Documents/Dev/a11ycloud/a11ycloud-flow ]; then
  mv /Users/rubyjane/Documents/Dev/a11ycloud/a11ycloud-flow /Users/rubyjane/Documents/Dev/a11ycloud-flow
fi
```

```bash
mkdir -p "$DST/src/a11ycloud_flow/helpers"
mkdir -p "$DST/tests/legacy_demo"
mkdir -p "$DST/templates/ci/github"
mkdir -p "$DST/templates/ci/gitlab"
mkdir -p "$DST/templates/ci/azure"
mkdir -p "$DST/legacy_reference"
```

```bash
cp "$SRC/src/helpers/"*.py "$DST/src/a11ycloud_flow/helpers/"
```

```bash
cp "$SRC/run_accessibility_helpers.py" "$DST/legacy_reference/"
cp "$SRC/requirements.txt" "$DST/legacy_reference/requirements-demo.txt"
cp "$SRC/pytest.ini" "$DST/legacy_reference/pytest-demo.ini"
cp "$SRC/README.md" "$DST/legacy_reference/README-demo.md"
```

```bash
cp -R "$SRC/src/tests" "$DST/tests/legacy_demo/"
cp -R "$SRC/src/pages" "$DST/legacy_reference/pages"
```

```bash
cp "$SRC/.github/workflows/accessibility-fast-lane.yml" "$DST/templates/ci/github/"
cp "$SRC/.github/workflows/accessibility-nightly.yml" "$DST/templates/ci/github/"
cp "$SRC/.github/workflows/accessibility.yml" "$DST/templates/ci/github/"
cp "$SRC/.gitlab-ci.yml" "$DST/templates/ci/gitlab/"
cp "$SRC/azure-pipelines.yml" "$DST/templates/ci/azure/"
```

```bash
echo "Helper count:" && find "$DST/src/a11ycloud_flow/helpers" -maxdepth 1 -type f -name "*.py" | wc -l
echo "CI templates:" && find "$DST/templates/ci" -type f | sort
echo "Legacy refs:" && find "$DST/legacy_reference" -type f | sort
```

```bash
cd "$DST"
git init -b main
git add .
git commit -m "Initial extraction from demo: helpers, CI templates, and migration references"
```

## Automation Guardrails Before First Push

Run these after extraction and before pushing to remote.

### 1) Python environment and base dependencies

```bash
cd "$DST"
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

If `requirements-demo.txt` exists:

```bash
pip install -r legacy_reference/requirements-demo.txt
```

Install baseline quality tools:

```bash
pip install pytest ruff black pre-commit pip-audit
```

### 2) Safety and ignore rules

Ensure `.gitignore` contains at least:

```text
.venv/
__pycache__/
*.pyc
.pytest_cache/
.ruff_cache/
.DS_Store
reports/
```

### 3) Local quality gates

Run format and lint checks:

```bash
black --check .
ruff check .
```

Run tests (legacy tests may be flaky; run what is stable first):

```bash
pytest -q tests/legacy_demo/tests || true
```

Optional stricter rerun for specific stable tests:

```bash
pytest -q tests/legacy_demo/tests/test_aria_patterns_unit.py
```

### 4) Dependency and secret guardrails

Dependency vulnerability scan:

```bash
pip-audit
```

Secret pattern scan before commit:

```bash
git grep -nE "(AKIA|BEGIN PRIVATE KEY|ghp_|xoxb-|AIza|SECRET_KEY=|TOKEN=)" || true
```

### 5) Pre-commit hooks and commit gate

```bash
pre-commit install
pre-commit run --all-files
git add .
git commit -m "chore: extraction baseline with guardrails"
```

### 6) Final push readiness check

```bash
git status
git log --oneline -n 3
```

Then push only when status is clean.

## Do-Not-Forget Helper File Map

Source: `demo/inclusive-testing/src/helpers`  
Destination: `src/a11ycloud_flow/helpers`

- `__init__.py` -> `__init__.py`
- `accessible_names.py` -> `accessible_names.py`
- `aria_patterns.py` -> `aria_patterns.py`
- `carousel_controls.py` -> `carousel_controls.py`
- `color_contrast.py` -> `color_contrast.py`
- `focus_appearance.py` -> `focus_appearance.py`
- `focus_manager.py` -> `focus_manager.py`
- `form_help_error.py` -> `form_help_error.py`
- `heading_structure.py` -> `heading_structure.py`
- `keyboard_navigator.py` -> `keyboard_navigator.py`
- `reduced_motion.py` -> `reduced_motion.py`
- `state_sensitive_contrast.py` -> `state_sensitive_contrast.py`
- `target_size.py` -> `target_size.py`

## Supporting Files to Copy

- `demo/inclusive-testing/run_accessibility_helpers.py` ->
  `legacy_reference/run_accessibility_helpers.py`
- `demo/inclusive-testing/requirements.txt` ->
  `legacy_reference/requirements-demo.txt`
- `demo/inclusive-testing/pytest.ini` -> `legacy_reference/pytest-demo.ini`
- `demo/inclusive-testing/README.md` -> `legacy_reference/README-demo.md`
- `demo/inclusive-testing/src/tests` -> `tests/legacy_demo/tests`
- `demo/inclusive-testing/src/pages` -> `legacy_reference/pages`

## CI Templates to Copy

- `demo/inclusive-testing/.github/workflows/accessibility-fast-lane.yml` ->
  `templates/ci/github/`
- `demo/inclusive-testing/.github/workflows/accessibility-nightly.yml` ->
  `templates/ci/github/`
- `demo/inclusive-testing/.github/workflows/accessibility.yml` ->
  `templates/ci/github/`
- `demo/inclusive-testing/.gitlab-ci.yml` ->
  `templates/ci/gitlab/.gitlab-ci.yml`
- `demo/inclusive-testing/azure-pipelines.yml` ->
  `templates/ci/azure/azure-pipelines.yml`

## Execution Log

Use this section to track completed actions.

- Not started yet.
