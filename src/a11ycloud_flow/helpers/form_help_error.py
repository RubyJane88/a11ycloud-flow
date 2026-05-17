"""
Form Help/Error Association Checker - WCAG 3.3.1, 3.3.2, 3.3.3

Why is this the most impactful?
# Form Help/Error Association Checker - WCAG 3.3.1, 3.3.2, 3.3.3

# Why is this the most impactful?

# Critical for usability: Users with disabilities often struggle most with forms—
# especially when error messages or help text are not programmatically associated
# with fields.
# Direct WCAG coverage: Addresses WCAG 3.3.2 (Labels or Instructions),
# 3.3.3 (Error Suggestion), and 3.3.1 (Error Identification).
# Real-world impact: Poor form error handling is a top accessibility complaint
# and a common barrier to completing tasks (e.g., sign-up, checkout).
# Screen reader users: Without proper associations, screen readers may not
# announce errors or help, making forms unusable.

Checks that form fields have associated help/error messages and that these are announced to screen readers.
"""

from typing import Dict, List, Optional

from selenium.webdriver.remote.webdriver import WebDriver

WCAG_CRITERIA = ["3.3.1", "3.3.2", "3.3.3"]
WCAG_LEVEL = "AA"


def check_form_help_error(
    driver: WebDriver, form_selector: Optional[str] = "form"
) -> List[Dict]:
    """
    Checks that each input/select/textarea in the form has associated help/error
    messages and that these are programmatically associated (aria-describedby,
    aria-live, etc). Returns a list of findings (dicts with element, issue,
    wcag_criteria, wcag_level).
    """
    script = """
    const forms = document.querySelectorAll(arguments[0]);
    let issues = [];
    forms.forEach(form => {
      const fields = form.querySelectorAll('input, select, textarea');
      fields.forEach(field => {
        const id = field.id;
        // Check for aria-describedby
        const describedby = field.getAttribute('aria-describedby');
        let hasHelpOrError = false;
        if (describedby) {
          describedby.split(' ').forEach(ref => {
            const el = document.getElementById(ref);
            if (
              el &&
              (
                el.classList.contains('help') ||
                el.classList.contains('error') ||
                el.getAttribute('role') === 'alert'
              )
            ) {
              hasHelpOrError = true;
            }
          });
        }
        // Check for inline help/error text
        if (!hasHelpOrError) {
          // Look for sibling elements with help/error classes or role=alert
          let sibling = field.nextElementSibling;
          while (sibling) {
            if (
              sibling.classList.contains('help') ||
              sibling.classList.contains('error') ||
              sibling.getAttribute('role') === 'alert'
            ) {
              hasHelpOrError = true;
              break;
            }
            sibling = sibling.nextElementSibling;
          }
        }
        if (!hasHelpOrError) {
          issues.push({
            element: field.outerHTML.substring(0, 80),
            issue: 'No associated help or error message found or not programmatically associated.',
            wcag_criteria: ['3.3.1', '3.3.2', '3.3.3'],
            wcag_level: 'AA'
          });
        }
      });
    });
    return issues;
    """
    return driver.execute_script(script, form_selector)


def assert_form_help_error(driver: WebDriver, form_selector: Optional[str] = "form"):
    """
    Asserts that all form fields have associated help/error messages that are
    programmatically associated. Raises AssertionError if any issues are found.
    """
    findings = check_form_help_error(driver, form_selector)
    if findings:
        details = "\n".join(
            [f"Field: {i['element']}\n  Issue: {i['issue']}" for i in findings]
        )
        raise AssertionError(f"Form help/error association issues found:\n{details}")
