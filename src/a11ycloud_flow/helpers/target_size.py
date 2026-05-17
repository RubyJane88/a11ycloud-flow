"""
Target Size Checker - WCAG 2.1/2.2 2.5.5

Ensures clickable/tappable elements (buttons, links, icons) are at least 44x44px or equivalent area.
Flags elements that are too small for comfortable interaction.
"""

from selenium.webdriver.remote.webdriver import WebDriver
from typing import Dict, List, Optional


def check_target_size(driver: WebDriver, selector: Optional[str] = None) -> Dict:
    """
    Checks that all interactive elements meet the minimum target size (44x44px).
    Returns a dict with 'passed', 'failed', and 'issues'.
    """
    script = r"""
    function isVisible(el) {
        const style = window.getComputedStyle(el);
        return style.visibility !== 'hidden' && style.display !== 'none' && el.offsetParent !== null;
    }
    const scope = arguments[0] ? document.querySelector(arguments[0]) : document;
    if (!scope) return { error: 'Selector not found' };
    const targets = scope.querySelectorAll([
        'a[href]', 'button', 'input:not([type="hidden"]):not([type="range"])', 'select', 'textarea', '[role="button"]', '[role="link"]', '[tabindex]'
    ].join(','));
    const results = { passed: [], failed: [], issues: [] };
    targets.forEach(el => {
        if (!isVisible(el)) return;
        const rect = el.getBoundingClientRect();
        const info = {
            tag: el.tagName.toLowerCase(),
            id: el.id || null,
            role: el.getAttribute('role'),
            text: (el.textContent || '').trim().slice(0, 60),
            width: rect.width,
            height: rect.height
        };
        if (rect.width >= 44 && rect.height >= 44) {
            results.passed.push(info);
        } else {
            results.failed.push(info);
            results.issues.push({
                element: info,
                issue: 'Target size below 44x44px',
                wcag: 'WCAG 2.1/2.2 2.5.5',
                impact: 'moderate'
            });
        }
    });
    return results;
    """
    return driver.execute_script(script, selector)


def assert_target_size(driver: WebDriver, selector: Optional[str] = None):
    """
    Assert that all interactive elements meet minimum target size.
    Raises AssertionError if any failures are found.
    """
    results = check_target_size(driver, selector)
    if results.get('error'):
        raise ValueError(f"Selector error: {results['error']}")
    if results['failed']:
        sample = "\n".join([
            f"  - <{el['tag']}> {el['text']} (size: {el['width']}x{el['height']})"
            for el in results['failed'][:5]
        ])
        raise AssertionError(
            f"Found {len(results['failed'])} elements with target size below 44x44px:\n{sample}"
        )
