"""
Color Contrast Helper - WCAG 1.4.3

Checks text contrast using computed foreground/background colors.
"""

from selenium.webdriver.remote.webdriver import WebDriver
from typing import Dict, Optional


def check_color_contrast(driver: WebDriver, selector: Optional[str] = None) -> Dict:
    """
    Verify text contrast meets WCAG 1.4.3 thresholds.

    Args:
        driver: Selenium WebDriver instance
        selector: Optional CSS selector to scope the check

    Returns:
        Dict with 'passed', 'failed', and 'issues' lists
    """
    script = r"""
    function toRGB(color) {
        if (!color) return null;
        if (color.startsWith('rgb')) {
            const parts = color.match(/rgba?\(([^)]+)\)/)[1]
                .split(',')
                .map(v => parseFloat(v.trim()));
            return { r: parts[0], g: parts[1], b: parts[2], a: parts[3] ?? 1 };
        }
        // Handle hex colors
        if (color.startsWith('#')) {
            let hex = color.replace('#', '');
            if (hex.length === 3) {
                hex = hex.split('').map(h => h + h).join('');
            }
            const num = parseInt(hex, 16);
            return { r: (num >> 16) & 255, g: (num >> 8) & 255, b: num & 255, a: 1 };
        }
        return null;
    }

    function getBackgroundColor(el) {
        let node = el;
        while (node) {
            const style = window.getComputedStyle(node);
            if (style && style.backgroundColor && style.backgroundColor !== 'transparent' && !style.backgroundColor.startsWith('rgba(0, 0, 0, 0)')) {
                return style.backgroundColor;
            }
            node = node.parentElement;
        }
        return 'rgb(255, 255, 255)';
    }

    function relLuminance({ r, g, b }) {
        const channel = (v) => {
            const srgb = v / 255;
            return srgb <= 0.03928 ? srgb / 12.92 : Math.pow((srgb + 0.055) / 1.055, 2.4);
        };
        return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b);
    }

    function contrastRatio(fg, bg) {
        const L1 = relLuminance(fg);
        const L2 = relLuminance(bg);
        const lighter = Math.max(L1, L2);
        const darker = Math.min(L1, L2);
        return (lighter + 0.05) / (darker + 0.05);
    }

    function isLargeText(el) {
        const style = window.getComputedStyle(el);
        const size = parseFloat(style.fontSize) || 0;
        const weight = parseInt(style.fontWeight, 10);
        const isBold = weight >= 700;
        return size >= 18 || (isBold && size >= 14);
    }

    const scope = arguments[0]
        ? document.querySelector(arguments[0])
        : document;

    if (!scope) return { error: 'Selector not found' };

    const targets = scope.querySelectorAll([
        'a', 'button', 'input:not([type="hidden"])', 'select', 'textarea',
        'p', 'span', 'li', 'label', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6'
    ].join(','));

    const results = { passed: [], failed: [], issues: [] };

    targets.forEach(el => {
        const style = window.getComputedStyle(el);
        const fgColor = toRGB(style.color);
        const bgColor = toRGB(getBackgroundColor(el));
        if (!fgColor || !bgColor) return;

        const ratio = contrastRatio(fgColor, bgColor);
        const large = isLargeText(el);
        const threshold = large ? 3.0 : 4.5;
        const info = {
            tag: el.tagName.toLowerCase(),
            text: (el.textContent || '').trim().slice(0, 80),
            ratio: Number(ratio.toFixed(2)),
            threshold,
            largeText: large
        };

        if (ratio >= threshold) {
            results.passed.push(info);
        } else {
            results.failed.push(info);
            results.issues.push({
                element: info,
                issue: 'Low color contrast',
                wcag: '1.4.3',
                impact: ratio < 3 ? 'critical' : 'serious'
            });
        }
    });

    return results;
    """
    return driver.execute_script(script, selector)


def assert_color_contrast(driver: WebDriver, selector: Optional[str] = None):
    """
    Assertion that fails if text contrast is below WCAG 1.4.3 thresholds.

    Raises:
        AssertionError: When elements do not meet contrast thresholds
    """
    results = check_color_contrast(driver, selector)

    if results.get("error"):
        raise ValueError(f"Selector error: {results['error']}")

    if results["failed"]:
        sample = "\n".join(
            [
                f"  - {el['tag']} \"{el['text']}\" ratio {el['ratio']} (< {el['threshold']})"
                for el in results["failed"][:5]
            ]
        )
        raise AssertionError(f"Found {len(results['failed'])} elements with low color contrast:\n{sample}")
