"""
Automated Accessibility Helper Runner
Usage:
    python run_accessibility_helpers.py <URL>

- Runs all accessibility helper functions on the given URL.
- Outputs results to console and saves a Markdown report.
"""

import os
import argparse
from datetime import datetime

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager


# Import all helpers
def get_helpers(mode: str = "fast"):
    """Return a list of helpers based on `mode` ('fast' or 'full').

    Fast: small subset for PR/fast feedback.
    Full: all helpers for deep sweep.
    """
    from src.helpers import (
        accessible_names,
        carousel_controls,
        color_contrast,
        focus_appearance,
        focus_manager,
        form_help_error,
        heading_structure,
        keyboard_navigator,
        reduced_motion,
        target_size,
        aria_patterns,
        state_sensitive_contrast,
    )

    FAST = [
        (
            "Accessible Names",
            "A",
            accessible_names.assert_all_interactive_elements_named,
        ),
        ("Color Contrast", "AA", color_contrast.assert_color_contrast),
        ("Keyboard Navigation", "A", keyboard_navigator.assert_keyboard_accessible),
        ("Focus Management", "A", focus_manager.assert_focus_visible),
    ]

    FULL = FAST + [
        ("Heading Structure", "A", heading_structure.assert_heading_structure),
        ("Focus Appearance", "AA", focus_appearance.assert_focus_appearance),
        ("Form Help/Error Association", "A", form_help_error.assert_form_help_error),
        ("Target Size", "AA", target_size.assert_target_size),
        ("Carousel Controls", "A", carousel_controls.assert_carousel_controls),
        ("Reduced Motion", "AAA", reduced_motion.assert_reduced_motion),
        ("ARIA Patterns", "A", aria_patterns.assert_aria_patterns),
        (
            "State-sensitive Contrast",
            "AA",
            state_sensitive_contrast.assert_state_sensitive_contrast,
        ),
    ]

    return FULL if mode == "full" else FAST


def run_helpers(
    driver,
    helpers,
    screenshot_on_fail: bool = False,
    out_dir: str = "reports",
    capture_steps: bool = False,
):
    results = []
    screenshots_dir = os.path.join(out_dir, "screenshots")
    if (screenshot_on_fail or capture_steps) and not os.path.exists(screenshots_dir):
        os.makedirs(screenshots_dir, exist_ok=True)

    seq = 0
    for name, level, func in helpers:
        seq += 1
        screenshot_path = ""
        try:
            if capture_steps:
                safe_pre = f"{seq:03d}_pre_{name.lower().replace(' ', '_')}"
                pre_ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                pre_path = os.path.join(screenshots_dir, f"{pre_ts}_{safe_pre}.png")
                try:
                    driver.save_screenshot(pre_path)
                except Exception:
                    pass
            func(driver)
            if capture_steps:
                safe_post = f"{seq:03d}_post_{name.lower().replace(' ', '_')}"
                post_ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                post_path = os.path.join(screenshots_dir, f"{post_ts}_{safe_post}.png")
                try:
                    driver.save_screenshot(post_path)
                except Exception:
                    pass
            results.append((name, level, "PASS", "", screenshot_path))
        except AssertionError as e:
            if screenshot_on_fail:
                safe = name.lower().replace(" ", "_")
                ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                screenshot_path = os.path.join(screenshots_dir, f"{ts}_{safe}.png")
                try:
                    driver.save_screenshot(screenshot_path)
                except Exception:
                    screenshot_path = ""
            if capture_steps and not screenshot_path:
                safe_fail = f"{seq:03d}_post_{name.lower().replace(' ', '_')}"
                tsf = datetime.now().strftime("%Y%m%d_%H%M%S")
                post_path = os.path.join(screenshots_dir, f"{tsf}_{safe_fail}.png")
                try:
                    driver.save_screenshot(post_path)
                    if not screenshot_path:
                        screenshot_path = post_path
                except Exception:
                    pass
            results.append((name, level, "FAIL", str(e), screenshot_path))
        except Exception as e:
            if screenshot_on_fail:
                safe = name.lower().replace(" ", "_")
                ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                screenshot_path = os.path.join(screenshots_dir, f"{ts}_{safe}.png")
                try:
                    driver.save_screenshot(screenshot_path)
                except Exception:
                    screenshot_path = ""
            if capture_steps and not screenshot_path:
                safe_err = f"{seq:03d}_post_{name.lower().replace(' ', '_')}"
                tse = datetime.now().strftime("%Y%m%d_%H%M%S")
                post_path = os.path.join(screenshots_dir, f"{tse}_{safe_err}.png")
                try:
                    driver.save_screenshot(post_path)
                    if not screenshot_path:
                        screenshot_path = post_path
                except Exception:
                    pass
            results.append((name, level, "ERROR", str(e), screenshot_path))
    return results


def print_and_save_report(url, results, out_dir="reports"):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    # HTML report path
    html_report_name = (
        f"accessibility_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
    )
    html_report_path = os.path.join(out_dir, html_report_name)
    html_report_url = f"file://{os.path.abspath(html_report_path)}"
    # Summarize findings
    # results tuples: (name, level, status, detail, screenshot)
    fail_count = sum(1 for _, _, status, _, _ in results if status == "FAIL")
    pass_count = sum(1 for _, _, status, _, _ in results if status == "PASS")
    error_count = sum(1 for _, _, status, _, _ in results if status == "ERROR")

    # Map WCAG level + helper name to a severity/prioritization label
    def map_severity(wcag_level: str, helper_name: str) -> str:
        # Default mapping by WCAG level
        level_map = {"A": "Critical", "AA": "Major", "AAA": "Minor"}
        severity = level_map.get(wcag_level, "Major")
        # Overrides for especially high-impact checks
        high_impact = {
            "Accessible Names": "Critical",
            "Form Help/Error Association": "Critical",
            "Keyboard Navigation": "Critical",
            "Focus Management": "Major",
        }
        return high_impact.get(helper_name, severity)

    failed_items = [
        (name, level, status, detail)
        for name, level, status, detail, _ in results
        if status == "FAIL"
    ]
    failed_helpers = [name for name, _, _, _ in failed_items]

    # Count failures by severity
    severity_counts = {}
    for name, level, _, _ in failed_items:
        sev = map_severity(level, name)
        severity_counts[sev] = severity_counts.get(sev, 0) + 1

    summary_text = (
        f"**Summary:**\n\n- {pass_count} checks passed\n- {fail_count} checks failed\n"
        f"- {error_count} errors encountered\n"
    )
    if failed_helpers:
        summary_text += f"\n**Failed checks:** {', '.join(failed_helpers)}\n"
        summary_text += "\n**Failures by severity:**\n"
        for sev in ("Critical", "Major", "Minor"):
            if sev in severity_counts:
                summary_text += f"- {sev}: {severity_counts[sev]}\n"
    else:
        summary_text += "\nAll automated accessibility checks passed.\n"

    # WCAG level explanation + prioritization guidance
    wcag_expl = (
        "\n**About WCAG Levels:**\n"
        "- **Level A**: Minimum requirements for basic accessibility.\n"
        "- **Level AA**: Recommended for most sites; required for compliance with most laws and frameworks "
        "(including the EU Accessibility Act and WCAG).\n"
        "- **Level AAA**: Highest standard, not required for most sites.\n"
        "\n**Severity guidance:**\n"
        "- **Critical:** Fix immediately (blocks basic use or legal compliance).\n"
        "- **Major:** High priority but may be scheduled after critical fixes.\n"
        "- **Minor:** Nice-to-have or AAA-level improvements.\n"
        "\nAddress Critical then Major issues to achieve a safe baseline.\n"
    )

    summary = (
        f"# Accessibility Helper Results\n\n- **URL:** {url}\n- **Date:** {now}\n- "
        f"**Full HTML Report:** [{html_report_url}]({html_report_url})\n\n"
        f"{summary_text}{wcag_expl}\n\n| Helper | WCAG Level | Severity | Result | Details |\n"
        f"|--------|------------|----------|--------|---------|\n"
    )
    for name, level, status, detail, screenshot in results:
        details = detail.replace(chr(10), "<br>") if detail else ""
        if screenshot:
            html_path = f"file://{os.path.abspath(screenshot)}"
            details = f"{details}<br>[screenshot]({html_path})"
        sev = map_severity(level, name)
        summary += f"| {name} | {level} | {sev} | {status} | {details} |\n"
    print(summary)
    # Save to file
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)
    fname = os.path.join(
        out_dir,
        f"accessibility_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
    )
    with open(fname, "w", encoding="utf-8") as f:
        f.write(summary)
    print(f"\nReport saved to: {fname}")
    print(f"Full HTML report (for client): {html_report_url}")
    # Optionally, generate a simple HTML report (placeholder)
    with open(html_report_path, "w", encoding="utf-8") as f:
        f.write(
            f"<html><head><title>Accessibility Report</title></head>"
            f"<body><pre>{summary}</pre></body></html>"
        )
    return fname


def main():
    parser = argparse.ArgumentParser(description="Run accessibility helpers on a URL")
    parser.add_argument("url", help="URL to test")
    parser.add_argument(
        "--full", action="store_true", help="Run the full helper sweep (default: fast)"
    )
    parser.add_argument(
        "--screenshot-on-fail",
        action="store_true",
        help="Capture screenshots for failing helpers",
    )
    parser.add_argument(
        "--headful",
        action="store_true",
        help="Run the browser in headful (GUI) mode instead of headless",
    )
    parser.add_argument(
        "--capture-steps",
        action="store_true",
        help="Capture a pre/post screenshot for each helper (useful for making a demo video)",
    )
    parser.add_argument(
        "--outdir", default="reports", help="Directory to write reports and screenshots"
    )
    args = parser.parse_args()

    url = args.url
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    mode = "full" if args.full else "fast"
    helpers = get_helpers(mode=mode)

    # Setup Selenium
    options = Options()
    if not args.headful:
        options.add_argument("--headless")
        options.add_argument("--disable-gpu")
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    try:
        driver.get(url)
        results = run_helpers(
            driver,
            helpers,
            screenshot_on_fail=args.screenshot_on_fail,
            out_dir=args.outdir,
            capture_steps=args.capture_steps,
        )
    finally:
        driver.quit()
    report_path = print_and_save_report(url, results, out_dir=args.outdir)
    # Print file URL for local viewing
    print(f"View report in browser: file://{os.path.abspath(report_path)}")


if __name__ == "__main__":
    main()
