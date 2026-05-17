"""Package-level unit tests for a11ycloud_flow helpers.

All tests use a DummyDriver that returns a prepared dict from execute_script so
they run without a browser or network connection.
"""

from __future__ import annotations

import pytest


class DummyDriver:
    """Minimal WebDriver stand-in: returns a pre-configured dict from execute_script."""

    def __init__(self, payload: dict):
        self._payload = payload

    def execute_script(self, _script, *_args, **_kwargs):
        return self._payload


# ---------------------------------------------------------------------------
# accessible_names
# ---------------------------------------------------------------------------


def _names_driver(*, failed: list | None = None):
    return DummyDriver({"passed": [], "failed": failed or [], "issues": []})


def test_check_accessible_names_passes_when_no_failures():
    from a11ycloud_flow.helpers.accessible_names import check_accessible_names

    driver = _names_driver()
    result = check_accessible_names(driver)
    assert result["failed"] == []


def test_check_accessible_names_returns_failures():
    from a11ycloud_flow.helpers.accessible_names import check_accessible_names

    failing_el = {"tag": "button", "id": None, "accessibleName": "", "outerHTML": "<button></button>"}
    driver = _names_driver(failed=[failing_el])
    result = check_accessible_names(driver)
    assert len(result["failed"]) == 1


def test_assert_accessible_names_raises_on_failure():
    from a11ycloud_flow.helpers.accessible_names import assert_all_interactive_elements_named

    failing_el = {"tag": "a", "id": None, "accessibleName": "", "outerHTML": '<a href="#"></a>'}
    driver = DummyDriver({"passed": [], "failed": [failing_el], "issues": []})
    with pytest.raises(AssertionError, match="1 elements without accessible names"):
        assert_all_interactive_elements_named(driver)


def test_assert_accessible_names_raises_selector_error():
    from a11ycloud_flow.helpers.accessible_names import assert_all_interactive_elements_named

    driver = DummyDriver({"error": "Selector not found"})
    with pytest.raises(ValueError, match="Selector error"):
        assert_all_interactive_elements_named(driver)


# ---------------------------------------------------------------------------
# heading_structure
# ---------------------------------------------------------------------------


def test_check_heading_structure_passes_when_no_failures():
    from a11ycloud_flow.helpers.heading_structure import check_heading_structure

    driver = DummyDriver({"passed": [{"level": 1, "text": "Title", "tag": "h1"}], "failed": [], "issues": []})
    result = check_heading_structure(driver)
    assert result["failed"] == []


def test_check_heading_structure_reports_skipped_level():
    from a11ycloud_flow.helpers.heading_structure import check_heading_structure

    skipped = {"level": 4, "text": "Sub-sub", "tag": "h4"}
    driver = DummyDriver({"passed": [], "failed": [skipped], "issues": [{"issue": "Skipped heading level (2 -> 4)"}]})
    result = check_heading_structure(driver)
    assert result["failed"][0]["level"] == 4


def test_assert_heading_structure_raises_on_failure():
    from a11ycloud_flow.helpers.heading_structure import assert_heading_structure

    skipped = {"level": 4, "text": "Skip", "tag": "h4"}
    driver = DummyDriver({"passed": [], "failed": [skipped], "issues": []})
    with pytest.raises(AssertionError, match="1 heading nesting issues"):
        assert_heading_structure(driver)


# ---------------------------------------------------------------------------
# target_size
# ---------------------------------------------------------------------------


def test_check_target_size_passes_when_no_failures():
    from a11ycloud_flow.helpers.target_size import check_target_size

    driver = DummyDriver({"passed": [{"tag": "button", "width": 48, "height": 48}], "failed": [], "issues": []})
    result = check_target_size(driver)
    assert result["failed"] == []


def test_check_target_size_reports_small_target():
    from a11ycloud_flow.helpers.target_size import check_target_size

    small = {"tag": "button", "id": None, "role": None, "text": "X", "width": 20, "height": 20}
    driver = DummyDriver({"passed": [], "failed": [small], "issues": []})
    result = check_target_size(driver)
    assert result["failed"][0]["width"] == 20


def test_assert_target_size_raises_on_failure():
    from a11ycloud_flow.helpers.target_size import assert_target_size

    small = {"tag": "button", "id": None, "role": None, "text": "X", "width": 20, "height": 20}
    driver = DummyDriver({"passed": [], "failed": [small], "issues": []})
    with pytest.raises(AssertionError, match="1 elements with target size below 44x44px"):
        assert_target_size(driver)


# ---------------------------------------------------------------------------
# CLI — import and basic invocation
# ---------------------------------------------------------------------------


def test_cli_version(capsys):
    from a11ycloud_flow.cli import main

    import sys

    sys.argv = ["a11ycloud-flow", "--version"]
    rc = main()
    assert rc == 0
    captured = capsys.readouterr()
    assert "0.1.0" in captured.out


def test_cli_scan_no_failures(capsys):
    """scan returns 0 and prints the URL when all checks pass (browser mocked)."""
    from unittest.mock import MagicMock, patch

    import sys

    from a11ycloud_flow.cli import main

    clean_payload = {"passed": [{"tag": "button", "text": "OK", "width": 48, "height": 48}], "failed": [], "issues": []}
    mock_driver = MagicMock()
    mock_driver.execute_script.return_value = clean_payload

    with patch("selenium.webdriver.Chrome", return_value=mock_driver):
        sys.argv = ["a11ycloud-flow", "scan", "http://example.com"]
        rc = main()

    assert rc == 0
    captured = capsys.readouterr()
    assert "http://example.com" in captured.out
