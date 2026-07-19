#!/usr/bin/env python3
"""Capture a deterministic browser screenshot for visual validation."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, Optional


def positive_number(value: str) -> float:
    number = float(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("must be greater than zero")
    return number


def to_target(value: str) -> str:
    if value.startswith(("http://", "https://", "file://")):
        return value
    path = Path(value).expanduser().resolve()
    if not path.exists():
        raise SystemExit(f"Target does not exist: {path}")
    return path.as_uri()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Capture a Chromium screenshot for design-to-code validation."
    )
    parser.add_argument("target", help="Local HTML file path, file:// URL, or http(s) URL")
    parser.add_argument("output", help="Screenshot output path, usually .png")
    parser.add_argument("--width", type=positive_number, default=1440, help="Viewport width")
    parser.add_argument("--height", type=positive_number, default=900, help="Viewport height")
    parser.add_argument("--dpr", type=positive_number, default=1, help="Device pixel ratio")
    parser.add_argument(
        "--timeout",
        type=positive_number,
        default=15000,
        help="Navigation and selector timeout in milliseconds",
    )
    parser.add_argument(
        "--wait-until",
        choices=("commit", "domcontentloaded", "load", "networkidle"),
        default="domcontentloaded",
        help="Playwright navigation readiness event",
    )
    parser.add_argument("--wait-for", help="CSS selector that must be visible before capture")
    parser.add_argument(
        "--wait-ms",
        type=positive_number,
        default=0,
        help="Additional delay after readiness, in milliseconds",
    )
    parser.add_argument("--selector", help="Capture only this element instead of the full page")
    parser.add_argument(
        "--disable-animations",
        action="store_true",
        help="Disable CSS animations and transitions before capture",
    )
    parser.add_argument(
        "--full-page",
        action="store_true",
        help="Capture the full scrollable page instead of the viewport",
    )
    parser.add_argument("--report", help="Write capture metadata as a JSON file")
    return parser.parse_args()


def disable_animations(page: Any) -> None:
    page.add_style_tag(
        content=(
            "*,*::before,*::after{animation:none!important;"
            "transition:none!important;caret-color:transparent!important;}"
        )
    )


def write_report(path: Optional[str], report: Dict[str, Any]) -> None:
    if not path:
        return
    output = Path(path).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


def capture(args: argparse.Namespace) -> Dict[str, Any]:
    target = to_target(args.target)
    output = Path(args.output).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    viewport = {"width": int(args.width), "height": int(args.height)}

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print(
            "Python Playwright is not installed. Use an available browser tool, "
            "or ask the user before installing Playwright for this helper.",
            file=sys.stderr,
        )
        raise RuntimeError("playwright-unavailable")

    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            try:
                context = browser.new_context(
                    viewport=viewport,
                    device_scale_factor=args.dpr,
                    reduced_motion="reduce" if args.disable_animations else "no-preference",
                )
                page = context.new_page()
                page.goto(target, wait_until=args.wait_until, timeout=int(args.timeout))
                if args.wait_for:
                    page.locator(args.wait_for).wait_for(state="visible", timeout=int(args.timeout))
                page.evaluate("document.fonts && document.fonts.ready")
                if args.disable_animations:
                    disable_animations(page)
                if args.wait_ms:
                    page.wait_for_timeout(int(args.wait_ms))
                if args.selector:
                    page.locator(args.selector).screenshot(
                        path=str(output),
                        animations="disabled" if args.disable_animations else "allow",
                    )
                else:
                    page.screenshot(
                        path=str(output),
                        full_page=args.full_page,
                        animations="disabled" if args.disable_animations else "allow",
                    )
                context.close()
            finally:
                browser.close()
    except Exception as error:
        print(f"Screenshot capture failed: {error}", file=sys.stderr)
        raise
    report = {
        "target": target,
        "output": str(output),
        "viewport": viewport,
        "dpr": args.dpr,
        "waitUntil": args.wait_until,
        "waitFor": args.wait_for,
        "selector": args.selector,
        "animationsDisabled": args.disable_animations,
    }
    write_report(args.report, report)
    return report


def main() -> int:
    args = parse_args()
    try:
        report = capture(args)
    except (RuntimeError, OSError):
        return 2
    except Exception:
        return 1
    print(f"Screenshot saved: {report['output']}")
    if args.report:
        print(f"Report saved: {Path(args.report).expanduser().resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
