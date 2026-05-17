## ⚠️ Exception: Embedded JavaScript Line Length

For embedded JavaScript (or other scripting languages) inside Python
triple-quoted strings, we relax the line length rule. Long lines in these
embedded scripts are allowed and marked with `# noqa: E501` to avoid Flake8
errors. This is a common and accepted practice in Python projects that use
Selenium or browser automation.

If you see `# noqa: E501` in a helper, it is intentional and safe.

## ⚙️ Code Style: Line Length Policy

The maximum line length for this project is set to **120 characters** (see
`.flake8` at the repo root).

- This reduces unnecessary line wrapping, especially for long strings and
  f-strings.
- If you need to change this, update the `max-line-length` setting in `.flake8`
  and ensure Black and Flake8 are aligned.

### Why These Tools?

- **Black**: The uncompromising Python code formatter. Black automatically
  formats your code to a consistent style, making code reviews faster and
  reducing bike-shedding about whitespace and formatting. Its opinionated
  defaults are now the de facto standard for Python projects.

- **isort**: Automatically sorts and organizes your Python imports. This keeps
  imports clean, grouped, and free of duplicates, which improves readability and
  reduces merge conflicts. isort is widely adopted in open source and enterprise
  Python codebases.

- **Flake8**: The most popular Python linter. Flake8 checks your code for style
  issues, programming errors, and common bugs. It enforces PEP8 and can be
  extended with plugins (like flake8-bugbear) for even stricter checks. Using
  Flake8 helps catch issues early and ensures your codebase remains clean and
  maintainable.

> **Industry best practice:** Using Black, isort, and Flake8 together is the
> standard for modern Python projects. They automate code style, catch errors
> before they reach production, and make collaboration easier for teams of any
> size.

## 🧹 Pre-commit Hooks for Code Quality

This project uses [pre-commit](https://pre-commit.com/) to enforce code quality
and consistency before every commit and push.

### What Hooks Are Used?

- **Black**: Auto-formats Python code for consistency.
- **isort**: Sorts and organizes imports.
- **Flake8**: Lints for code style and common errors (with flake8-bugbear).
- **Check for merge conflicts**: Prevents committing unresolved conflict
  markers.
- **Check for large files**: Prevents accidental commits of large files.
- **End-of-file fixer**: Ensures files end with a newline.
- **Pytest (pre-push)**: Optionally runs all tests before pushing (can be
  disabled if not desired).

### How to Set Up

1. Install dependencies (if not already):
   ```bash
   pip install pre-commit black isort flake8 flake8-bugbear
   ```
2. Install the hooks:
   ```bash
   pre-commit install --hook-type pre-commit --hook-type pre-push
   ```
   (If you use a virtual environment, you may need to run with the full path,
   e.g. `~/.venv/bin/pre-commit install ...`)
3. Now, every time you commit or push, the hooks will run automatically.

### Configuration

See `.pre-commit-config.yaml` in this folder for details. You can run all hooks
manually with:

```bash
pre-commit run --all-files
```

If you want to skip hooks for a specific commit, use:

```bash
git commit --no-verify
```

---

# Demo Completion & Power Platform Integration

This project is being finalized as the core demo for the SeleniumConf talk and
open-source release. After the demo, the next phase is to integrate
accessibility test results with Microsoft Power Apps for business-friendly
dashboards and workflow automation.

**Planned Power Apps Integration:**

- Export results as JSON or via API endpoint.
- Use Power Apps (Canvas App) with a custom connector or Dataverse/SharePoint
  integration to display results.
- Optionally, automate notifications or data sync with Power Automate.

See the [ROADMAP.md](ROADMAP.md) for details and the
[TALK_OUTLINE.md](docs/TALK_OUTLINE.md) for presentation context.

## Carousel Controls Helper

**File:** `src/helpers/carousel_controls.py`

Checks for auto-rotating carousels/sliders and verifies presence of accessible
pause/stop/hide controls.

**WCAG Coverage:** 2.2.2 (Pause, Stop, Hide), 2.2.3 (No Timing)

**How it works:**

- Detects carousels/sliders using common attributes, classes, and ARIA labels.
- Flags any auto-rotating carousel/slider missing accessible controls.
- Returns details for each detected carousel, including control status.

**Usage:**

```python
from src.helpers import assert_carousel_controls
assert_carousel_controls(driver)
```

# Inclusive by Default: Selenium Accessibility Testing Demo

> **SeleniumConf Demo Project** Building test automation where accessibility
> checks are built-in, not bolted-on.

## 🎯 What This Demo Shows

Most teams add accessibility testing as an afterthought—a separate checklist
that's easy to skip when deadlines loom. This demo shows how to make your
Selenium tests catch accessibility issues automatically, just like they catch
broken buttons or failed logins.

### The Problem → The Solution

| Before                  | After                     |
| ----------------------- | ------------------------- |
| Selenium tests pass ✅  | Selenium tests pass ✅    |
| Accessibility broken ❌ | Accessibility verified ✅ |
| Separate a11y checklist | Built into every test     |

## 🛠️ Tech Stack

- **Selenium WebDriver** - Browser automation
- **Python 3.10+** - Programming language
- **Pytest** - Test framework
- **axe-core** - Accessibility rule engine
- **webdriver-manager** - Automatic driver management

## 📁 Project Structure

```
inclusive-testing/
├── .gitignore                    # Ignore venv, caches, reports
├── src/
│   ├── helpers/
│   │   ├── __init__.py
│   │   ├── accessible_names.py       # Name/Role/Value checks (4.1.2)
│   │   ├── color_contrast.py         # Contrast checks (1.4.3)
│   │   ├── keyboard_navigator.py     # Keyboard order & focus traps (2.1.1/2.1.2)
│   │   ├── focus_manager.py          # Visible focus (2.4.7)
│   │   ├── focus_appearance.py       # Focus appearance (2.4.11, 2.4.12)
│   │   ├── target_size.py            # Target size (2.5.5)
│   │   ├── carousel_controls.py      # Carousel/timing controls (2.2.2, 2.2.3)
│   │   ├── reduced_motion.py         # Reduced motion (2.3.3)
│   │   ├── heading_structure.py      # Heading structure (2.4.6)
│   │   ├── form_help_error.py        # Form help/error association (3.3.1, 3.3.2, 3.3.3)
│   ├── pages/
│   │   ├── base_page.py              # Page Object with a11y built-in
│   │   └── login_page.py             # Example page object
│   └── tests/
│       ├── conftest.py               # Pytest fixtures
│       ├── test_login_functional.py  # "Before" - traditional tests
│       └── test_login_accessible.py  # "After" - a11y-first tests
├── docs/
│   └── FILE_ORDER.md                 # File creation order & purposes
├── reports/                          # Generated test reports
├── requirements.txt
├── pytest.ini
└── README.md
```

## 🚀 Quick Start

### 1. Create virtual environment

```bash
cd demo/inclusive-testing
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run tests

```bash
# Run all tests
pytest

# Run only accessibility tests
pytest -m accessibility

# Run only keyboard navigation tests
pytest -m keyboard

# Run with visible browser (not headless)
pytest --headed
```

## New runner features

- The runner now supports two modes: `--fast` (default) for a small PR-friendly
  subset of helpers, and `--full` for a deep sweep.
- Use `--screenshot-on-fail` to capture screenshots for any failing helper;
  screenshots are saved to `reports/screenshots/` and linked in the generated
  report.

Example:

```bash
python run_accessibility_helpers.py https://example.com --full --screenshot-on-fail
```

The fast mode runs the most important checks quickly (Accessible Names, Color
Contrast, Keyboard Navigation, Focus Management). The full mode adds heading
structure, focus appearance, target-size, carousel checks, reduced-motion,
ARIA-patterns, and a lightweight state-sensitive contrast check.

## 🔑 Key Selenium Features Used

| Selenium Feature           | Accessibility Use Case                        |
| -------------------------- | --------------------------------------------- |
| `execute_script()`         | Inject JS to analyze DOM accessibility        |
| `ActionChains`             | Test keyboard navigation (Tab, Enter, Escape) |
| `switch_to.active_element` | Track focus during keyboard testing           |
| `get_attribute()`          | Check ARIA attributes                         |
| `value_of_css_property()`  | Verify focus indicator styles                 |

## 📋 Helper Functions

### 1. `check_accessible_names()` - WCAG 4.1.2

Verifies all interactive elements have accessible names.

### 2. `check_color_contrast()` - WCAG 1.4.3

Validates text meets 4.5:1 contrast ratio.

### 3. `verify_keyboard_navigation()` - WCAG 2.1.1

Tests Tab navigation using Selenium ActionChains.

### 4. `check_focus_trap()` - WCAG 2.1.2

Detects keyboard traps in modals/dialogs.

### 5. `check_focus_visible()` - WCAG 2.4.7

Ensures focus indicators are visible.

### 6. `check_focus_appearance()` - WCAG 2.4.11, 2.4.12

Checks that focus appearance meets minimum size and contrast.

### 7. `check_target_size()` - WCAG 2.5.5

Ensures clickable/tappable elements are at least 44x44px.

### 8. `check_carousel_controls()` - WCAG 2.2.2, 2.2.3

Detects auto-rotating carousels and verifies pause/stop/hide controls.

### 9. `check_reduced_motion()` - WCAG 2.3.3

Detects if the site honors prefers-reduced-motion and flags motion-dependent
cues.

### 10. `check_heading_structure()` - WCAG 2.4.6

Checks heading order and structure for screen reader navigation.

### 11. `check_form_help_error()` - WCAG 3.3.1, 3.3.2, 3.3.3

Checks that form fields have associated help/error messages announced to screen
readers.

## 🧪 Running the Demo

### Show "The Problem"

```bash
pytest src/tests/test_login_functional.py -v
```

Tests pass ✅ but accessibility is broken!

### Show "The Solution"

```bash
pytest src/tests/test_login_accessible.py -v
```

Same tests with accessibility built-in.

### Generate HTML Report

```bash
pytest --html=reports/test_report.html
open reports/test_report.html
```

## 🔁 CI / Automation

Add this project to CI (examples: GitHub Actions, GitLab CI, Azure Pipelines) to
guard PRs:

```yaml
name: accessibility-checks
on: [push, pull_request]
jobs:
  accessibility:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'
      - run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt
        working-directory: demo/inclusive-testing
      - env:
          PYTEST_ADDOPTS: '--maxfail=1 --disable-warnings'
        run: |
          pytest -m accessibility --html=reports/accessibility.html --self-contained-html
        working-directory: demo/inclusive-testing
      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: accessibility-report
          path: demo/inclusive-testing/reports/accessibility.html
```

Pre-commit hook (fast gate) example:

```bash
#!/usr/bin/env bash
set -euo pipefail
cd demo/inclusive-testing
python -m venv .tmp-precommit-venv
source .tmp-precommit-venv/bin/activate
pip install -q -r requirements.txt
pytest -m accessibility --maxfail=1 --disable-warnings -q
deactivate
rm -rf .tmp-precommit-venv
```

Use the pre-commit hook only if you want a local guardrail; CI is the primary
gate.

Ignore files (this branch)

- `.gitignore` in `demo/inclusive-testing` ignores venvs, caches, reports,
  IDE/OS noise, and webdriver cache.

GitLab CI equivalent (`.gitlab-ci.yml` at repo root):

```yaml
stages:
	- test

variables:
	WORKDIR: "demo/inclusive-testing"

accessibility:
	stage: test
	image: python:3.12-slim
	script:
		- python -m pip install --upgrade pip
		- pip install -r "$WORKDIR/requirements.txt"
		- cd "$WORKDIR" && pytest -m accessibility --maxfail=1 --disable-warnings --html=reports/accessibility.html --self-contained-html
	artifacts:
		when: always
		paths:
			- demo/inclusive-testing/reports/accessibility.html
		expire_in: 7 days
```

Azure Pipelines equivalent (`azure-pipelines.yml`):

```yaml
trigger:
	branches:
		include:
			- main
			- demo/inclusive-testing

pool:
	vmImage: ubuntu-latest

variables:
	WORKDIR: demo/inclusive-testing

steps:
	- checkout: self
	- task: UsePythonVersion@0
		inputs:
			versionSpec: '3.12'
	- script: |
			python -m pip install --upgrade pip
			pip install -r $(WORKDIR)/requirements.txt
		displayName: 'Install dependencies'
	- script: |
			cd $(WORKDIR)
			pytest -m accessibility --maxfail=1 --disable-warnings --html=reports/accessibility.html --self-contained-html
		displayName: 'Run accessibility tests'
	- task: PublishBuildArtifacts@1
		inputs:
			pathToPublish: $(WORKDIR)/reports/accessibility.html
			artifactName: accessibility-report
		condition: succeededOrFailed()
```

## 📚 Related Blog Posts

- [Inclusive by Default: Building Accessibility into Selenium](https://a11ycloud.dev/blog/inclusive-by-default-accessibility-test-automation)
- [Accessibility Automation Guidelines](https://a11ycloud.dev/blog/accessibility-automation-guidelines)

## 👩‍💻 Author

**Ruby Jane Cabagnot**

- GitHub: [@RubyJane88](https://github.com/RubyJane88)
- LinkedIn: [rubyjane88](https://linkedin.com/in/rubyjane88)
- Blog: [a11ycloud.dev](https://a11ycloud.dev)

## 📄 License

MIT License - Feel free to use this in your own projects!

---

_Presented at SeleniumConf 2025_
