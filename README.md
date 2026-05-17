# a11ycloud-flow

**Accessibility guardrails for Selenium. Drop in the checks. CI catches the regressions.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![Status: Alpha](https://img.shields.io/badge/status-alpha-orange.svg)]()

`a11ycloud-flow` brings 12 WCAG accessibility checks directly into your existing Selenium test suite — no framework migration, no separate audit tool, no extra browser session. Your Selenium tests are already on the page. This tool piggybacks on that session to catch real accessibility regressions in real user flows.

---

## Install

```bash
pip install a11ycloud-flow
```

Or from source:

```bash
git clone https://github.com/RubyJane88/a11ycloud-flow.git
cd a11ycloud-flow
pip install -e ".[dev]"
```

Requires Python 3.10+ and Chrome (for the CLI scanner).

---

## CLI — scan any URL

```bash
# Fast scan (accessible names, heading structure, target size)
a11ycloud-flow scan https://your-site.com

# Full scan (adds ARIA pattern checks)
a11ycloud-flow scan https://your-site.com --full

# JSON output — pipe into your reporting pipeline
a11ycloud-flow scan https://your-site.com --format json

# Save results to file
a11ycloud-flow scan https://your-site.com --format json --out results.json
```

### Sample output

```
a11ycloud-flow scan — https://example.com
Mode: fast
────────────────────────────────────────────────────────────

✗  Accessible Names  [WCAG 4.1.2]
   5 passed  /  2 failed
   · <button>  (no accessible name)
   · <a>  <a href="#nowhere"></a>

✓  Heading Structure  [WCAG 2.4.6]
   4 passed  /  0 failed

✗  Target Size  [WCAG 2.5.5]
   3 passed  /  1 failed
   · <button> (20×20px)  Close

────────────────────────────────────────────────────────────
Total  12 passed  /  3 failed
Exit: 1  (failures found)
```

Exit code is `0` on clean, `1` if any check fails — wires cleanly into CI.

---

## Use helpers inside your Selenium tests

All helpers follow the same two-function pattern:

- `check_*` — returns a dict with `passed`, `failed`, and `issues` lists. Use it when you want to inspect or report on results.
- `assert_*` — raises `AssertionError` with a human-readable summary on failure. Use it as a test assertion.

```python
from selenium import webdriver
from a11ycloud_flow.helpers import (
    assert_heading_structure,
    assert_target_size,
    assert_all_interactive_elements_named,
    check_accessible_names,
)

def test_checkout_page_a11y(driver):
    driver.get("https://your-site.com/checkout")

    # Raises AssertionError with details if anything fails
    assert_heading_structure(driver)
    assert_target_size(driver)
    assert_all_interactive_elements_named(driver)


def test_product_page_a11y_report(driver):
    driver.get("https://your-site.com/products/example")

    # Get raw results to build a custom report
    results = check_accessible_names(driver)
    if results["failed"]:
        for issue in results["issues"]:
            print(f"  [{issue['wcag']}] {issue['issue']}")
    assert not results["failed"]
```

### Scope checks to a section

Every helper accepts an optional CSS `selector` to narrow the check to part of the page:

```python
from a11ycloud_flow.helpers import assert_heading_structure, assert_accessible_names

# Only check the main content area
assert_heading_structure(driver, selector="main")
assert_all_interactive_elements_named(driver, selector="#checkout-form")
```

---

## Helpers reference

| Helper | WCAG | What it checks |
|--------|------|----------------|
| `check_accessible_names` / `assert_all_interactive_elements_named` | 4.1.2 | Every interactive element (button, link, input) has an accessible name |
| `check_heading_structure` / `assert_heading_structure` | 2.4.6 | Heading levels don't skip (no h1 → h3) |
| `check_target_size` / `assert_target_size` | 2.5.5 | Click/tap targets are at least 44×44 px |
| `check_color_contrast` / `assert_color_contrast` | 1.4.3 | Text meets minimum contrast ratio |
| `check_focus_visible` / `assert_focus_visible` | 2.4.7 | Focus indicator is visible on interactive elements |
| `check_focus_appearance` / `assert_focus_appearance` | 2.4.11 / 2.4.12 | Focus ring meets size and contrast requirements |
| `verify_keyboard_navigation` / `assert_keyboard_accessible` | 2.1.1 / 2.1.2 | All functionality reachable by keyboard |
| `check_focus_trap` / `assert_no_focus_trap` | 2.1.2 | Keyboard focus is not trapped unexpectedly |
| `check_form_help_error` / `assert_form_help_error` | 3.3.1 / 3.3.2 / 3.3.3 | Inputs have associated help text and error messages |
| `check_carousel_controls` / `assert_carousel_controls` | 2.2.2 / 2.2.3 | Auto-playing carousels have pause and stop controls |
| `check_reduced_motion` / `assert_reduced_motion` | 2.3.3 | Animations respect `prefers-reduced-motion` |
| `check_aria_patterns` / `assert_aria_patterns` | 4.1.2 | Dialogs, comboboxes, and other widgets use correct ARIA roles and names |
| `check_state_sensitive_contrast` / `assert_state_sensitive_contrast` | 1.4.11 | Focus and hover states meet non-text contrast requirements |

Import from the helpers package:

```python
from a11ycloud_flow.helpers import check_heading_structure, assert_target_size
# or pick the whole namespace
from a11ycloud_flow import helpers
```

---

## CI integration

Drop-in templates for the three main CI platforms are in [`templates/ci/`](templates/ci/).

### GitHub Actions

```yaml
# .github/workflows/accessibility.yml
# Copy from templates/ci/github/accessibility.yml
```

The template runs `a11ycloud-flow scan` on your staging URL and fails the build if any checks do not pass.

### GitLab CI

```yaml
# Copy from templates/ci/gitlab/.gitlab-ci.yml
```

### Azure Pipelines

```yaml
# Copy from templates/ci/azure/azure-pipelines.yml
```

---

## Try the demo page

A sample HTML page with intentional accessibility issues is included for local testing:

```bash
# Serve the demo page
python -m http.server 8765 --directory demo

# In another terminal
a11ycloud-flow scan http://localhost:8765/sample.html --full
```

The demo page includes unlabelled buttons and inputs, a skipped heading level, and an undersized click target — so you can see exactly what the output looks like for real failures.

---

## Development

```bash
# Install with dev dependencies
pip install -e ".[dev]"

# Run unit tests (no browser required)
pytest tests/

# Lint
ruff check .
black --check .
```

---

## Roadmap

- [ ] `pytest-a11ycloud-flow` plugin — zero-config automatic checks on every test
- [ ] Normalised result model with severity levels
- [ ] HTML report output
- [ ] `a11ycloud-flow.toml` config file

---

## License

MIT — see [LICENSE](LICENSE).

---

Built by [RubyJane88](https://github.com/RubyJane88).
