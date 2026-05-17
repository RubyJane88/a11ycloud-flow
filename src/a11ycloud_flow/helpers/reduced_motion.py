"""
Reduced Motion Checker - WCAG 2.1/2.2 2.3.3

Detects if the site honors prefers-reduced-motion and flags motion-dependent
cues or animations that do not respect user preference. Checks for accessible
alternatives to motion.
"""

from typing import Dict, Optional

from selenium.webdriver.remote.webdriver import WebDriver

# Reduced Motion Checker - WCAG 2.1/2.2 2.3.3

# Detects if the site honors prefers-reduced-motion and flags motion-dependent cues or animations
# that do not respect user preference. Checks for accessible alternatives to motion.


def check_reduced_motion(driver: WebDriver, selector: Optional[str] = None) -> Dict:
    """
    Checks if the site honors prefers-reduced-motion and flags motion-dependent
    cues/animations. Returns a dict with 'passed', 'failed', and 'issues'.
    """
    script = r"""
    // Check if prefers-reduced-motion is supported and honored
    const prefersReducedMotion = window.matchMedia(
        '(prefers-reduced-motion: reduce)'
    ).matches;
    let foundAnimations = [];
    let ignoredAnimations = [];
    // Find all elements with CSS animation or transition
    document.querySelectorAll('*').forEach(el => {
        const style = window.getComputedStyle(el);
        const anim = style.animationName !== 'none' && style.animationDuration !== '0s';
        const trans = style.transitionDuration !== '0s';
        if (anim || trans) {
            // If reduced motion is requested, check if animation is suppressed
            if (prefersReducedMotion && (anim || trans)) {
                foundAnimations.push({
                    tag: el.tagName.toLowerCase(),
                    id: el.id || null,
                    class: el.className,
                    animation: style.animationName,
                    duration: style.animationDuration,
                    transition: style.transitionDuration
                });
            } else if (!prefersReducedMotion && (anim || trans)) {
                ignoredAnimations.push({
                    tag: el.tagName.toLowerCase(),
                    id: el.id || null,
                    class: el.className,
                    animation: style.animationName,
                    duration: style.animationDuration,
                    transition: style.transitionDuration
                });
            }
        }
    });
    // Check for accessible alternatives (aria-live, reduced-motion class, etc.)
    let hasAlternative = false;
    if (
        document.querySelector('[aria-live], .reduced-motion, [data-reduced-motion]')
    ) {
        hasAlternative = true;
    }
    const results = { passed: [], failed: [], issues: [] };
    if (prefersReducedMotion && foundAnimations.length > 0) {
        foundAnimations.forEach(info => {
            results.failed.push({
                tag: info.tag,
                id: info.id,
                class: info.class,
                animation: info.animation,
                duration: info.duration,
                transition: info.transition
            });
            results.issues.push({
                element: info,
                issue:
                    'Animation/transition not suppressed with prefers-reduced-motion',
                wcag: 'WCAG 2.1/2.2 2.3.3',
                impact: 'serious'
            });
        });
    } else if (prefersReducedMotion && foundAnimations.length === 0) {
        results.passed.push({
            message: 'No motion detected with prefers-reduced-motion enabled.'
        });
    }
    if (!hasAlternative) {
        results.issues.push({
            issue:
                'No accessible alternative to motion detected (e.g., aria-live, reduced-motion class)'
        });
    }
    return results;
    """
    return driver.execute_script(script, selector)


def assert_reduced_motion(driver: WebDriver, selector: Optional[str] = None):
    """
    Assert that the site honors prefers-reduced-motion and provides accessible
    alternatives to motion. Raises AssertionError if any failures are found.
    """
    results = check_reduced_motion(driver, selector)
    if results.get("error"):
        raise ValueError(f"Selector error: {results['error']}")
    if results["failed"] or any(
        "issue" in i and "No accessible alternative" in i["issue"]
        for i in results["issues"]
    ):
        sample = "\n".join(
            [
                f"  - <{el.get('tag', '')}> id={el.get('id', '')} class={el.get('class', '')} "
                f"animation={el.get('animation', '')} duration={el.get('duration', '')} "
                f"transition={el.get('transition', '')}"
                for el in results.get("failed", [])[:5]
            ]
        )
        alt_issue = next(
            (
                i["issue"]
                for i in results["issues"]
                if "No accessible alternative" in i["issue"]
            ),
            None,
        )
        raise AssertionError(
            f"Reduced motion issues detected.\n{sample}\n{alt_issue or ''}"
        )
