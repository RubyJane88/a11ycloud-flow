"""
Carousel Controls Checker

**WCAG Coverage:**
    - 2.2.2 Pause, Stop, Hide
    - 2.2.3 No Timing

**Purpose:**
Detects auto-rotating carousels/sliders and checks for presence of accessible pause/stop/hide controls.
Flags missing or inaccessible controls.

**How it works:**
- Finds carousels/sliders using common attributes, classes, and ARIA labels.
- Checks for buttons/links with pause/stop/hide text or aria-labels.
- Returns details for each detected carousel, including control status.

**Usage:**
```python
from src.helpers import assert_carousel_controls
assert_carousel_controls(driver)
```
"""

from selenium.webdriver.remote.webdriver import WebDriver
from typing import Dict, Optional


def check_carousel_controls(driver: WebDriver, selector: Optional[str] = None) -> Dict:
    """
    Checks for auto-rotating carousels/sliders and verifies pause/stop/hide controls.
    Returns a dict with 'passed', 'failed', and 'issues'.
    """
    script = r"""
    function isAutoRotatingCarousel(el) {
        // Heuristic: data-interval, setInterval, animation, or ARIA roles
        if (el.hasAttribute('data-interval') || el.hasAttribute('data-autoplay')) return true;
        if (el.className.match(/carousel|slider|slideshow|gallery/i)) return true;
        // Check for ARIA roles
        if (el.getAttribute('role') === 'region' && el.getAttribute('aria-label') && el.getAttribute('aria-label').toLowerCase().includes('carousel')) return true;
        return false;
    }
    function hasPauseStopHideControls(el) {
        // Look for buttons/links with pause/stop/hide text or aria-label
        const controls = el.querySelectorAll('button, a');
        for (let c of controls) {
            const label = (c.textContent + ' ' + (c.getAttribute('aria-label') || '')).toLowerCase();
            if (label.includes('pause') || label.includes('stop') || label.includes('hide')) return true;
        }
        return false;
    }
    const scope = arguments[0] ? document.querySelector(arguments[0]) : document;
    if (!scope) return { error: 'Selector not found' };
    const carousels = scope.querySelectorAll('[data-interval], [data-autoplay], .carousel, .slider, .slideshow, .gallery, [aria-label*="carousel"]');
    const results = { passed: [], failed: [], issues: [] };
    carousels.forEach(el => {
        if (!isAutoRotatingCarousel(el)) return;
        const info = {
            tag: el.tagName.toLowerCase(),
            id: el.id || null,
            class: el.className,
            ariaLabel: el.getAttribute('aria-label'),
            hasControls: hasPauseStopHideControls(el)
        };
        if (info.hasControls) {
            results.passed.push(info);
        } else {
            results.failed.push(info);
            results.issues.push({
                element: info,
                issue: 'Missing or inaccessible pause/stop/hide controls',
                wcag: 'WCAG 2.2.2/2.2.3',
                impact: 'serious'
            });
        }
    });
    return results;
    """
    return driver.execute_script(script, selector)


def assert_carousel_controls(driver: WebDriver, selector: Optional[str] = None):
    """
    Assert that all auto-rotating carousels/sliders have accessible pause/stop/hide controls.
    Raises AssertionError if any failures are found.
    """
    results = check_carousel_controls(driver, selector)
    if results.get("error"):
        raise ValueError(f"Selector error: {results['error']}")
    if results["failed"]:
        sample = "\n".join(
            [
                f"  - <{el['tag']}> id={el['id']} class={el['class']} aria-label={el['ariaLabel']}"
                for el in results["failed"][:5]
            ]
        )
        raise AssertionError(
            f"Found {len(results['failed'])} auto-rotating carousels/sliders without accessible controls:\n{sample}"
        )
