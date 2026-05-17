import pytest
from a11ycloud_flow.helpers import (
    check_accessible_names,
    assert_color_contrast,
    verify_keyboard_navigation,
    assert_focus_visible,
    assert_focus_appearance,
    assert_target_size,
)

EXCLUDE_SELECTORS = []  # Add any selectors to skip if needed


def _run_all_accessibility_checks(driver):
    # 1. Accessible names
    names = check_accessible_names(driver, excludes=EXCLUDE_SELECTORS)
    if names.get("failed"):
        sample = "\n".join(
            [
                f"- <{el['tag']}> id={el['id']} name='{el['accessibleName']}' html='{el['outerHTML'][:120]}'"
                for el in names["failed"][:5]
            ]
        )
        raise AssertionError(
            f"Missing accessible names on {len(names['failed'])} elements:\n{sample}"
        )
    # 2. Color contrast
    assert_color_contrast(driver)
    # 3. Keyboard navigation
    kb = verify_keyboard_navigation(driver, tab_limit=20)
    if kb.get("issues"):
        sample = ", ".join([i["issue"] for i in kb["issues"]])
        raise AssertionError(f"Keyboard issues: {sample}")
    # 4. Focus visible
    assert_focus_visible(driver)
    # 5. Focus appearance (new helper)
    assert_focus_appearance(driver)
    # 6. Target size (new helper)
    assert_target_size(driver)


@pytest.mark.accessibility
def test_finn_home_accessibility(driver):
    driver.get("https://www.finn.no")
    _run_all_accessibility_checks(driver)
