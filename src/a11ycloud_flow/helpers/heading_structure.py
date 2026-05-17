# demo/inclusive-testing/src/helpers/heading_structure.py
"""
Heading Structure Helper - WCAG 2.4.6

Checks that headings do not skip levels (e.g., h2 -> h4).
"""

from typing import Dict, List, Optional
from selenium.webdriver.remote.webdriver import WebDriver

def check_heading_structure(driver: WebDriver, selector: Optional[str] = None) -> Dict:
    """
    Verify heading levels are logically nested (no skipped levels).
    Returns dict with 'passed', 'failed', 'issues'.
    """
    script = r"""
    const scope = arguments[0] ? document.querySelector(arguments[0]) : document;
    if (!scope) return { error: 'Selector not found' };

    const headings = [...scope.querySelectorAll('h1, h2, h3, h4, h5, h6')];
    const results = { passed: [], failed: [], issues: [] };
    let lastLevel = 0;

    headings.forEach(h => {
        const level = parseInt(h.tagName.substring(1), 10);
        const text = (h.textContent || '').trim();
        const info = { level, text: text.slice(0, 80), tag: h.tagName.toLowerCase() };

        // Allow same or +1 increments; flag larger jumps (e.g., 2 -> 4)
        if (lastLevel > 0 && level - lastLevel > 1) {
            results.failed.push(info);
            results.issues.push({
                element: info,
                issue: `Skipped heading level (${lastLevel} -> ${level})`,
                wcag: '2.4.6',
                impact: 'moderate'
            });
        } else {
            results.passed.push(info);
        }
        lastLevel = level;
    });

    return results;
    """
    return driver.execute_script(script, selector)

def assert_heading_structure(driver: WebDriver, selector: Optional[str] = None):
    results = check_heading_structure(driver, selector)
    if results.get("error"):
        raise ValueError(f"Selector error: {results['error']}")
    if results["failed"]:
        sample = "\n".join([
            f"  - {h['tag']} \"{h['text']}\" (jump to level {h['level']})"
            for h in results["failed"][:5]
        ])
        raise AssertionError(
            f"Found {len(results['failed'])} heading nesting issues:\n{sample}"
        )