"""Command-line interface for a11ycloud-flow."""

from __future__ import annotations

import argparse


def main() -> int:
    parser = argparse.ArgumentParser(prog="a11ycloud-flow")
    parser.add_argument("--version", action="store_true", help="Show the package version and exit.")
    args = parser.parse_args()

    if args.version:
        from . import __version__

        print(__version__)
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
