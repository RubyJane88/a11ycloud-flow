from selenium.webdriver.remote.webdriver import WebDriver
from a11ycloud_flow.helpers import (
    check_accessible_names,
    assert_color_contrast,
    verify_keyboard_navigation,
    assert_focus_visible,
    check_heading_structure,
    assert_heading_structure,
)

class BasePage:
    def __init__(self, driver: WebDriver):
        self.driver = driver

    def open(self, url: str):
        self.driver.get(url)

    def check_page_accessibility(self):
        """
        Core accessibility checks for any page.
        """
        names = check_accessible_names(self.driver)
        if names.get("failed"):
            raise AssertionError(f"Missing accessible names: {names['failed']}")

        assert_color_contrast(self.driver)

        kb = verify_keyboard_navigation(self.driver, tab_limit=20)
        if kb.get("issues"):
            raise AssertionError(f"Keyboard issues: {kb['issues']}")

        assert_focus_visible(self.driver)
        assert_heading_structure(self.driver)
