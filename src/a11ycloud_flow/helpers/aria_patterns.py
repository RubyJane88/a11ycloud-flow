"""
ARIA Patterns Checker (skeleton)

Provides a small set of checks for common ARIA widget patterns. For the
demo we'll implement a single rule for `role=dialog`: ensure dialogs have an
accessible name (aria-label or aria-labelledby or an included heading).

This is intentionally small and easy to extend during the talk.
"""

from typing import Dict, Optional

from selenium.webdriver.remote.webdriver import WebDriver


def check_aria_patterns(driver: WebDriver, selector: Optional[str] = None) -> Dict:
    """
    Check a small set of ARIA patterns. Returns a dict with 'passed',
    'failed' and 'issues'.
    """
    script = r"""
    const dialogs = Array.from(document.querySelectorAll('[role="dialog"]'));
    const failed = [];
    dialogs.forEach(d => {
        const hasLabel = d.hasAttribute('aria-label') || d.hasAttribute('aria-labelledby');
        if (!hasLabel) {
            // look for a heading inside the dialog
            const h = d.querySelector('h1,h2,h3,h4,h5,h6');
            if (!h) {
                failed.push({
                    tag: d.tagName.toLowerCase(),
                    id: d.id || null,
                    outerHTML: d.outerHTML.slice(0, 500),
                });
            }
        }
    });
    const issues = failed.length ? [{ issue: 'Dialog missing accessible name', wcag: '4.1.2' }] : [];
    return { passed: [], failed: failed, issues: issues };
    """
    return driver.execute_script(script)


def assert_aria_patterns(driver: WebDriver, selector: Optional[str] = None) -> None:
    results = check_aria_patterns(driver, selector)
    if results.get("failed"):
        sample = "\n".join(
            [
                f" - <{f.get('tag')}> id={f.get('id')} snippet={f.get('outerHTML')[:80]}..."
                for f in results.get("failed", [])[:5]
            ]
        )
        raise AssertionError(f"ARIA pattern issues detected:\n{sample}")
