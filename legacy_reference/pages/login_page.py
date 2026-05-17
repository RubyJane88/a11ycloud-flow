from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from .base_page import BasePage
from a11ycloud_flow.helpers import assert_no_focus_trap

class LoginPage(BasePage):
    # Resilient locator sets to handle live-site changes
    USERNAME_LOCATORS = [
        (By.ID, "CustomerEmail"),
        (By.NAME, "customer[email]"),
        (By.CSS_SELECTOR, "input[type='email']"),
        (By.ID, "username"),
        (By.NAME, "username"),
    ]
    PASSWORD_LOCATORS = [
        (By.ID, "CustomerPassword"),
        (By.NAME, "customer[password]"),
        (By.CSS_SELECTOR, "input[type='password']"),
        (By.ID, "password"),
        (By.NAME, "password"),
    ]
    SUBMIT_LOCATORS = [
        (By.CSS_SELECTOR, "button[type='submit']"),
        (By.NAME, "commit"),
        (By.CSS_SELECTOR, "input[type='submit']"),
        (By.CSS_SELECTOR, "form[action*='/account/login'] button[type='submit']"),
        (By.CSS_SELECTOR, "form[action*='/account/login'] input[type='submit']"),
        (By.CSS_SELECTOR, "form[action*='/account/login'] button"),
        (By.CSS_SELECTOR, "form button[type='submit']"),
        (By.CSS_SELECTOR, "form button"),
    ]
    MODAL_ROOT = (By.ID, "modal-root")  # adjust if your app uses a modal

    def __init__(self, driver: WebDriver, base_url: str):
        super().__init__(driver)
        self.base_url = base_url

    def load(self):
        # Shopify-style login lives at /account/login; keep fallback /login if present
        self.open(f"{self.base_url}/account/login")

    def _find_first(self, locators, timeout: int = 10):
        """Return the first locator that resolves on the page."""
        wait = WebDriverWait(self.driver, timeout)
        for by, value in locators:
            elements = self.driver.find_elements(by, value)
            if elements:
                return wait.until(EC.presence_of_element_located((by, value)))
        raise RuntimeError(f"None of the locators matched: {locators}")

    def login(self, username: str, password: str):
        user_el = self._find_first(self.USERNAME_LOCATORS)
        pass_el = self._find_first(self.PASSWORD_LOCATORS)
        submit_el = self._find_first(self.SUBMIT_LOCATORS)

        user_el.clear()
        user_el.send_keys(username)
        pass_el.clear()
        pass_el.send_keys(password)
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", submit_el)
        try:
            submit_el.click()
        except Exception:
            # Fallback if an overlay blocks native click
            self.driver.execute_script("arguments[0].click();", submit_el)

    def check_modal_focus_trap(self):
        # If a modal is present, ensure focus can escape
        assert_no_focus_trap(self.driver, "#modal-root")
