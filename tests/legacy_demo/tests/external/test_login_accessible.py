import pytest
from legacy_reference.pages.login_page import LoginPage


@pytest.mark.accessibility
def test_login_accessible_accessibility_only(driver, base_url):
    page = LoginPage(driver, base_url)
    page.load()
    # Accessibility guardrails only; do not submit the form
    page.check_page_accessibility()
    # If you use a modal, uncomment:
    # page.check_modal_focus_trap()
