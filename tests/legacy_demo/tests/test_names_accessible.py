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

# Import helpers
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))
from run_accessibility_helpers import get_helpers, run_helpers  # noqa: E402


@pytest.fixture(scope="function")
def driver():
    """Setup Selenium Chrome driver"""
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
# DEMO: Accessible Names (The most common a11y failure)
# ------------------------------------------------------------------


@pytest.mark.accessibility
@pytest.mark.nondestructive
def test_names_failure(driver):
    """
    Demo: The Broken Icon Button
    """
    # 1. Navigate to the BROKEN page
    driver.get("http://localhost:8000/names_broken.html")

    print("\n[Running Checks on UNNAMED Button]...")

    # Run the standard fast checks (includes Accessible Names).
    helpers = get_helpers(mode="fast")

    results = run_helpers(driver, helpers, screenshot_on_fail=True)

    # Verify it FAILED on "Accessible Names"
    # results tuples: (name, level, status, detail, screenshot)
    failures = [r for r in results if r[2] == "FAIL" and "Accessible Names" in r[0]]

    # Pause for audience to see the unlabeled button
    time.sleep(5)

    # Assert that we FOUND the failure (test passes when the broken page fails a11y).
    assert (
        len(failures) > 0
    ), "Expected 'Accessible Names' check to fail, but it passed!"


@pytest.mark.accessibility
@pytest.mark.nondestructive
def test_names_success(driver):
    """
    Demo: The Fixed Icon Button
    """
    driver.get("http://localhost:8000/names_fixed.html")
    print("\n[Running Checks on NAMED Button]...")

    helpers = get_helpers(mode="fast")
    results = run_helpers(driver, helpers, screenshot_on_fail=True)

    # Verify no failures
    failures = [r for r in results if r[2] == "FAIL"]

    # Functional Step: Click the button
    driver.find_element(By.CSS_SELECTOR, ".icon-btn").click()
    WebDriverWait(driver, 5).until(EC.alert_is_present()).accept()

    # Pause for audience victory lap
    time.sleep(5)

    assert not failures, f"Accessibility Failures Found: {[f[0] for f in failures]}"
