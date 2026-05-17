# a11ycloud-flow

**Accessibility guardrails for Selenium. CI-native checks built into your test flow.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)

---

## What is this?

`a11ycloud-flow` brings 13 custom WCAG accessibility checks directly into your existing Selenium test suite — no framework migration, no separate audit tool, no extra browser session.

Your Selenium tests are already on the page. This tool piggybacks on that session to run real accessibility checks in real user flows.

---

## Quick Start

```bash
pip install a11ycloud-flow
a11ycloud-flow scan https://your-site.com --fast
```

---

## Helpers Included

| Helper | WCAG Criterion |
|--------|---------------|
| accessible_names | 4.1.2 |
| color_contrast | 1.4.3 |
| keyboard_navigator | 2.1.1 / 2.1.2 |
| focus_manager | 2.4.7 |
| focus_appearance | 2.4.11 / 2.4.12 |
| target_size | 2.5.5 |
| carousel_controls | 2.2.2 / 2.2.3 |
| reduced_motion | 2.3.3 |
| heading_structure | 2.4.6 |
| form_help_error | 3.3.1 / 3.3.2 / 3.3.3 |
| aria_patterns | Dialogs / widgets |
| state_sensitive_contrast | Focus / hover states |

---

## Status

Alpha — active development. See [EXTRACTION_CHECKLIST.md](EXTRACTION_CHECKLIST.md) for current progress.

---

## Links

- Website: [a11ycloud.dev](https://a11ycloud.dev)
- SeleniumConf 2026 talk: "Inclusive by Default: Designing Test Automation from Day One"
