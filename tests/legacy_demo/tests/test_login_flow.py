import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


@pytest.fixture
def driver():
    options = Options()
    options.add_argument("--headless")
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    yield driver
    driver.quit()


# Standard Selenium Functional Test
def test_login_flow(driver):
    """
    Standard functional test:
    Verifies that a user can submit the contact form.
    """
    # 1. Navigate to the page
    driver.get("http://localhost:8000/index.html")

    # 2. Enter Name (was Username)
    name_field = driver.find_element(By.ID, "name")
    name_field.clear()
    name_field.send_keys("Demo User")

    # 3. Enter Email (was Password)
    email_field = driver.find_element(By.ID, "email")
    email_field.clear()
    email_field.send_keys("demo@example.com")

    # 4. Click Submit
    # Finding button by class since it has no ID, or by type
    submit_btn = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
    submit_btn.click()

    # 5. Assert successful submission
    try:
        WebDriverWait(driver, 5).until(EC.alert_is_present())
        alert = driver.switch_to.alert
        assert "Form Submitted" in alert.text
        alert.accept()
    except Exception as e:
        pytest.fail(f"Form submission failed or alert not found: {e}")
