import pytest
import os
import sys
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Ensure we can import the helper script from the parent directory
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))
from run_accessibility_helpers import get_helpers, run_helpers  # noqa: E402


@pytest.fixture(scope="function")
def driver():
    """
    Setup a Selenium Chrome driver.
    Supports headless mode via 'HEADLESS' environment variable.
    """
    options = Options()
    if os.environ.get("HEADLESS", "false").lower() == "true":
        options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--window-size=1920,1080")

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    yield driver
    driver.quit()


# ------------------------------------------------------------------
# DEMO VIDEO 1: The "Before" State
# Command: pytest -k "demo_failure" src/tests/test_login_accessible.py
# ------------------------------------------------------------------
@pytest.mark.accessibility
@pytest.mark.nondestructive
def test_demo_failure_mode(driver):
    """
    Demo Part 1: The Broken Site
    Target: contact_broken.html
    Expected Result: Accessibility Check FAILS
    """
    # 1. Navigate to the BROKEN page
    driver.get("http://localhost:8000/contact_broken.html")

    print("\n[Running Accessibility Checks on BROKEN Page]...")
    helpers = get_helpers(mode="fast")
    results = run_helpers(driver, helpers, screenshot_on_fail=True)

    # We EXPECT failures here for the demo
    # results contains tuples: (name, level, status, detail, screenshot_path)
    failures = [r for r in results if r[2] == "FAIL"]

    # Pause for demo observation
    time.sleep(15)

    # Asserting 'not failures' will cause the test to FAIL (RED)
    # This is desired for the "Before" demo video
    assert not failures, f"Accessibility Failures Found: {[f[0] for f in failures]}"


# ------------------------------------------------------------------
# DEMO VIDEO 2: The "After" State (CI/CD Guardrail)
# Command: pytest -k "demo_success" src/tests/test_login_accessible.py
# ------------------------------------------------------------------
@pytest.mark.accessibility
@pytest.mark.nondestructive
def test_demo_success_mode(driver):
    """
    Demo Part 2: The Fixed Site
    Target: contact_fixed.html
    Expected Result: Accessibility Check PASSES
    """
    # 1. Navigate to the FIXED page
    driver.get("http://localhost:8000/contact_fixed.html")

    print("\n[Running Accessibility Checks on FIXED Page]...")
    helpers = get_helpers(mode="fast")
    results = run_helpers(driver, helpers, screenshot_on_fail=True)

    # Verification: Ensure no accessibility failures
    # results contains tuples: (name, level, status, detail, screenshot_path)
    failures = [r for r in results if r[2] == "FAIL"]
    assert not failures, f"Accessibility Failures Found: {[f[0] for f in failures]}"

    # Functional Steps (Only run if a11y passes)
    driver.find_element(By.ID, "name").send_keys("Inclusive User")
    driver.find_element(By.ID, "email").send_keys("inclusive@example.com")
    driver.find_element(By.ID, "message").send_keys("Testing...")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

    # Functional Success Check
    WebDriverWait(driver, 5).until(EC.alert_is_present()).accept()

    # Pause for demo observation
    time.sleep(5)
