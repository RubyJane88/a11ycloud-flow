import pytest
from a11ycloud_flow.helpers.aria_patterns import (
    assert_aria_patterns,
    check_aria_patterns,
)


class DummyDriver:
    def __init__(self, to_return):
        self._ret = to_return

    def execute_script(self, script, *args, **kwargs):
        # ignore script contents in this unit test; return the prepared dict
        return self._ret


def test_check_aria_patterns_finds_missing_dialog_name():
    fake = {
        "passed": [],
        "failed": [
            {"tag": "div", "id": "dlg-1", "outerHTML": '<div role="dialog">...</div>'}
        ],
        "issues": [{"issue": "Dialog missing accessible name", "wcag": "4.1.2"}],
    }
    driver = DummyDriver(fake)
    results = check_aria_patterns(driver)
    assert results["failed"] and results["issues"]


def test_assert_aria_patterns_raises_on_failure():
    fake = {
        "passed": [],
        "failed": [
            {"tag": "div", "id": "dlg-1", "outerHTML": '<div role="dialog">...</div>'}
        ],
        "issues": [{"issue": "Dialog missing accessible name", "wcag": "4.1.2"}],
    }
    driver = DummyDriver(fake)
    with pytest.raises(AssertionError):
        assert_aria_patterns(driver)
