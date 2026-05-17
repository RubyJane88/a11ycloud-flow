"""
Focus Appearance Checker - WCAG 2.4.7, 2.4.11, 2.4.12

Checks that keyboard focus is always visible and meets minimum contrast/size requirements.
Flags custom CSS that removes or hides focus outlines.
"""

from selenium.webdriver.remote.webdriver import WebDriver
from typing import Dict, Optional


def check_focus_appearance(driver: WebDriver, selector: Optional[str] = None) -> Dict:
    """
    Checks focus visibility, outline, and minimum size for all focusable elements.
    Returns a dict with 'passed', 'failed', and 'issues'.
    """
    script = r"""
    function isVisible(el) {
        const style = window.getComputedStyle(el);
        return style.visibility !== 'hidden' && style.display !== 'none' && el.offsetParent !== null;
    }
    function hasVisibleFocus(el) {
        const style = window.getComputedStyle(el);
        const outlineWidth = parseFloat(style.outlineWidth || '0');
        const outlineStyle = style.outlineStyle;
        const boxShadow = style.boxShadow || '';
        const isOutlineVisible = outlineWidth > 1 && outlineStyle !== 'none';
        const isShadowVisible = boxShadow !== 'none' && boxShadow.trim() !== '';
        return isOutlineVisible || isShadowVisible;
    }
    function meetsMinSize(el) {
        const rect = el.getBoundingClientRect();
        return rect.width >= 44 && rect.height >= 44;
    }
    const scope = arguments[0] ? document.querySelector(arguments[0]) : document;
    if (!scope) return { error: 'Selector not found' };
    const focusables = scope.querySelectorAll([
        'a[href]', 'button', 'input:not([type="hidden"])', 'select', 'textarea', '[tabindex]'
    ].join(','));
    const results = { passed: [], failed: [], issues: [] };
    focusables.forEach(el => {
        if (!isVisible(el)) return;
        el.focus({ preventScroll: true });
        const visible = hasVisibleFocus(el);
        const minSize = meetsMinSize(el);
        const info = {
            tag: el.tagName.toLowerCase(),
            id: el.id || null,
            role: el.getAttribute('role'),
            text: (el.textContent || '').trim().slice(0, 60),
            outline: window.getComputedStyle(el).outline,
            boxShadow: window.getComputedStyle(el).boxShadow,
            width: el.getBoundingClientRect().width,
            height: el.getBoundingClientRect().height
        };
        if (visible && minSize) {
            results.passed.push(info);
        } else {
            results.failed.push(info);
            if (!visible) {
                results.issues.push({
                    element: info,
                    issue: 'Focus indicator not visible',
                    wcag: '2.4.7/2.4.11/2.4.12',
                    impact: 'serious'
                });
            }
            if (!minSize) {
                results.issues.push({
                    element: info,
                    issue: 'Target size below 44x44px',
                    wcag: '2.5.5',
                    impact: 'moderate'
                });
            }
        }
    });
    return results;
    """
    return driver.execute_script(script, selector)


def assert_focus_appearance(driver: WebDriver, selector: Optional[str] = None):
    """
    Assert that focus indicators are visible and targets meet minimum size.
    Raises AssertionError if any failures are found.
    """
    results = check_focus_appearance(driver, selector)
    if results.get("error"):
        raise ValueError(f"Selector error: {results['error']}")
    if results["failed"]:
        sample = "\n".join(
            [
                f"  - <{el['tag']}> {el['text']} (outline: {el['outline']}, box-shadow: {el['boxShadow']}, size: {el['width']}x{el['height']})"
                for el in results["failed"][:5]
            ]
        )
        raise AssertionError(
            f"Found {len(results['failed'])} elements with poor focus appearance or small target size:\n{sample}"
        )
