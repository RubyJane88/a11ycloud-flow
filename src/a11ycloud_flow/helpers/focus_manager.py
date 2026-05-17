"""
Focus Visibility Helper - WCAG 2.4.7

Checks that focusable elements show a visible focus indicator.
"""

from typing import Dict, List, Optional
from selenium.webdriver.remote.webdriver import WebDriver


def check_focus_visible(driver: WebDriver, selector: Optional[str] = None) -> Dict:
    """
    Verify focus indicators (outline/box-shadow) are visible on focusable elements.
    """
    script = r"""
    function hasVisibleFocus(el) {
        const style = window.getComputedStyle(el);
        const outlineWidth = parseFloat(style.outlineWidth || '0');
        const outlineStyle = style.outlineStyle;
        const boxShadow = style.boxShadow || '';
        const isOutlineVisible = outlineWidth > 0 && outlineStyle !== 'none';
        const isShadowVisible = boxShadow !== 'none' && boxShadow.trim() !== '';
        return isOutlineVisible || isShadowVisible;
    }

    const scope = arguments[0]
        ? document.querySelector(arguments[0])
        : document;
    if (!scope) return { error: 'Selector not found' };

    const focusables = scope.querySelectorAll([
        'a[href]', 'button', 'input:not([type="hidden"])', 'select', 'textarea',
        '[role="button"]', '[role="link"]', '[tabindex]'
    ].join(','));

    const results = { passed: [], failed: [], issues: [] };

    focusables.forEach(el => {
        // Only evaluate elements that can actually receive focus
        el.focus({ preventScroll: true });
        const visible = hasVisibleFocus(el);
        const info = {
            tag: el.tagName.toLowerCase(),
            id: el.id || null,
            role: el.getAttribute('role'),
            text: (el.textContent || '').trim().slice(0, 60)
        };

        if (visible) {
            results.passed.push(info);
        } else {
            results.failed.push(info);
            results.issues.push({
                element: info,
                issue: 'Focus indicator not visible',
                wcag: '2.4.7',
                impact: 'serious'
            });
        }
    });

    return results;
    """
    return driver.execute_script(script, selector)


def assert_focus_visible(driver: WebDriver, selector: Optional[str] = None):
    """
    Assert that focus indicators are visible on focusable elements.
    """
    results = check_focus_visible(driver, selector)

    if results.get('error'):
        raise ValueError(f"Selector error: {results['error']}")

    if results['failed']:
        sample = "\n".join([
            f"  - <{el['tag']}> {el['text']} (wcag 2.4.7)"
            for el in results['failed'][:5]
        ])
        raise AssertionError(
            f"Found {len(results['failed'])} elements without visible focus indicators:\n{sample}"
        )
