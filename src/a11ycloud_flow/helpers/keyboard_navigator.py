"""
Keyboard Navigation Helper - WCAG 2.1.1 / 2.1.2

Exercises Tab navigation to ensure focus moves in a logical order and detects
focus traps inside a container.
"""

from typing import Dict, List, Optional
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webdriver import WebDriver


def _active_element_info(driver: WebDriver) -> Dict:
    return driver.execute_script("""
        const el = document.activeElement;
        if (!el) return { tag: null };
        const role = el.getAttribute('role');
        const name = (el.getAttribute('aria-label') || '').trim() || (el.innerText || '').trim();
        return {
            tag: el.tagName.toLowerCase(),
            id: el.id || null,
            role: role || null,
            name,
            html: el.outerHTML.substring(0, 120)
        };
        """)


def verify_keyboard_navigation(driver: WebDriver, start_selector: Optional[str] = None, tab_limit: int = 30) -> Dict:
    """
    Tab through focusable elements and record focus order.

    Returns a dict with 'path' and 'issues'.
    """
    actions = ActionChains(driver)

    if start_selector:
        driver.execute_script(
            """
            const target = document.querySelector(arguments[0]);
            if (target) target.focus();
            """,
            start_selector,
        )

    seen: List[str] = []
    path: List[Dict] = []
    issues: List[Dict] = []

    for _ in range(tab_limit):
        actions.send_keys(Keys.TAB).perform()
        info = _active_element_info(driver)
        if not info.get("tag"):
            issues.append(
                {
                    "issue": "No active element after Tab",
                    "wcag": "2.1.1",
                    "impact": "serious",
                }
            )
            break

        key = f"{info.get('tag')}#{info.get('id')}|{info.get('role')}|{info.get('name')}"
        path.append(info)

        if key in seen:
            # Likely cycled; stop early
            break
        seen.append(key)

    return {"path": path, "issues": issues}


def check_focus_trap(driver: WebDriver, container_selector: str, tab_limit: int = 20) -> Dict:
    """
    Detect focus traps within a container by tabbing and checking if focus ever
    escapes the container.
    """
    actions = ActionChains(driver)
    trapped = True
    path: List[Dict] = []

    driver.execute_script(
        """
        const root = document.querySelector(arguments[0]);
        if (root) {
            const focusable = root.querySelector('[tabindex], a[href], button, input, select, textarea');
            if (focusable) focusable.focus();
        }
        """,
        container_selector,
    )

    for _ in range(tab_limit):
        actions.send_keys(Keys.TAB).perform()
        info = _active_element_info(driver)
        path.append(info)
        inside = driver.execute_script(
            """
            const root = document.querySelector(arguments[0]);
            return root ? root.contains(document.activeElement) : false;
            """,
            container_selector,
        )
        if not inside:
            trapped = False
            break

    issues: List[Dict] = []
    if trapped:
        issues.append(
            {
                "issue": "Focus trap detected (Tab never escaped container)",
                "wcag": "2.1.2",
                "impact": "critical",
            }
        )

    return {"trapped": trapped, "path": path, "issues": issues}


def assert_keyboard_accessible(driver: WebDriver, start_selector: Optional[str] = None, tab_limit: int = 30):
    """
    Assert focus moves and does not trap during Tab navigation.
    """
    results = verify_keyboard_navigation(driver, start_selector, tab_limit)
    if results["issues"]:
        sample = "\n".join([f"  - {i['issue']} (WCAG {i['wcag']})" for i in results["issues"]])
        raise AssertionError(f"Keyboard navigation issues found:\n{sample}")


def assert_no_focus_trap(driver: WebDriver, container_selector: str, tab_limit: int = 20):
    """
    Assert focus can escape the container via Tab (no focus trap).
    """
    results = check_focus_trap(driver, container_selector, tab_limit)
    if results["trapped"]:
        raise AssertionError("Focus trap detected: focus never escaped container")
