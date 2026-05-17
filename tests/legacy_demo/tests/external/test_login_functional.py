from legacy_reference.pages.login_page import LoginPage


def test_login_happy_path(driver, base_url):
    page = LoginPage(driver, base_url)
    page.load()
    page.login("demo_user", "correct_password")
    assert "dashboard" in driver.current_url.lower()
