"""Command-line interface for a11ycloud-flow."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any


def _run_checks(driver: Any, fast: bool) -> dict[str, dict]:
    from a11ycloud_flow.helpers.accessible_names import check_accessible_names
    from a11ycloud_flow.helpers.heading_structure import check_heading_structure
    from a11ycloud_flow.helpers.target_size import check_target_size
    from a11ycloud_flow.helpers.aria_patterns import check_aria_patterns

    checks: list[tuple[str, str, Any]] = [
        ("Accessible Names", "WCAG 4.1.2", check_accessible_names),
        ("Heading Structure", "WCAG 2.4.6", check_heading_structure),
        ("Target Size", "WCAG 2.5.5", check_target_size),
    ]
    if not fast:
        checks.append(("ARIA Patterns", "WCAG 4.1.2", check_aria_patterns))

    results: dict[str, dict] = {}
    for name, wcag, fn in checks:
        data = fn(driver)
        results[name] = {"wcag": wcag, **data}
    return results


def _console_report(url: str, fast: bool, results: dict[str, dict]) -> str:
    SEP = "─" * 60
    lines: list[str] = [
        f"a11ycloud-flow scan — {url}",
        f"Mode: {'fast' if fast else 'full'}",
        SEP,
    ]
    total_passed = total_failed = 0
    for check_name, data in results.items():
        passed = data.get("passed") or []
        failed = data.get("failed") or []
        total_passed += len(passed)
        total_failed += len(failed)
        status = "✓" if not failed else "✗"
        lines.append(f"\n{status}  {check_name}  [{data['wcag']}]")
        lines.append(f"   {len(passed)} passed  /  {len(failed)} failed")
        for item in failed[:5]:
            tag = item.get("tag", "?")
            name = item.get("accessibleName") or item.get("text") or ""
            size = f" ({item['width']}×{item['height']}px)" if "width" in item else ""
            el_id = f"#{item['id']}" if item.get("id") else ""
            snippet = (item.get("outerHTML") or "")[:70]
            desc = name or el_id or snippet or "(no details)"
            lines.append(f"   · <{tag}>{size}  {desc}")

    lines += [
        f"\n{SEP}",
        f"Total  {total_passed} passed  /  {total_failed} failed",
    ]
    if total_failed:
        lines.append("Exit: 1  (failures found)")
    else:
        lines.append("Exit: 0  (all checks passed)")
    return "\n".join(lines)


def _cmd_scan(args: argparse.Namespace) -> int:
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
    except ImportError:
        print("Error: selenium is required. Run: pip install selenium", file=sys.stderr)
        return 2

    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--window-size=1280,800")

    print(f"Launching browser → {args.url}", file=sys.stderr)
    driver = webdriver.Chrome(options=opts)
    try:
        driver.get(args.url)
        results = _run_checks(driver, fast=args.fast)
    finally:
        driver.quit()

    if args.format == "json":
        # strip non-serialisable items (outerHTML can be large)
        output = json.dumps(
            {name: {k: v for k, v in data.items()} for name, data in results.items()},
            indent=2,
            default=str,
        )
    else:
        output = _console_report(args.url, args.fast, results)

    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(output)
        print(f"Results written to {args.out}", file=sys.stderr)
    else:
        print(output)

    has_failures = any(data.get("failed") for data in results.values())
    return 1 if has_failures else 0


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="a11ycloud-flow",
        description="Accessibility guardrails for Selenium — CI-native a11y checks.",
    )
    parser.add_argument("--version", action="store_true", help="Show the package version and exit.")

    sub = parser.add_subparsers(dest="command", metavar="COMMAND")

    scan = sub.add_parser("scan", help="Scan a URL for accessibility issues.")
    scan.add_argument("url", help="URL to scan.")
    mode = scan.add_mutually_exclusive_group()
    mode.add_argument("--fast", action="store_true", default=True, help="Quick scan (critical checks only). Default.")
    mode.add_argument("--full", action="store_false", dest="fast", help="Full scan (all checks).")
    scan.add_argument(
        "--format",
        choices=["console", "json"],
        default="console",
        help="Output format (default: console).",
    )
    scan.add_argument("--out", metavar="FILE", help="Write results to FILE instead of stdout.")
    scan.set_defaults(func=_cmd_scan)

    return parser


def main() -> int:
    parser = _build_parser()
    args = parser.parse_args()

    if args.version:
        from . import __version__

        print(__version__)
        return 0

    if args.command is None:
        parser.print_help()
        return 0

    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
