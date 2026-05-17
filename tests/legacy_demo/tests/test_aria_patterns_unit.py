import pathlib
import importlib.util
import pytest

# Ensure demo root is on sys.path so `src` package can be imported when running tests
ROOT = pathlib.Path(__file__).resolve().parents[2]

# Load the aria_patterns module directly from the src/helpers file so imports
# work regardless of pytest's import path handling in various environments.
spec = importlib.util.spec_from_file_location(
    "aria_patterns", str(ROOT / "src" / "helpers" / "aria_patterns.py")
)
aria = importlib.util.module_from_spec(spec)
spec.loader.exec_module(aria)

check_aria_patterns = aria.check_aria_patterns
assert_aria_patterns = aria.assert_aria_patterns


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
