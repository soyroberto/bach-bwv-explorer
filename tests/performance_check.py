#!/usr/bin/env python3
"""Measure Streamlit render performance and catch regressions without a browser.

Examples:
  python3 tests/performance_check.py
  python3 tests/performance_check.py --sections --json
  python3 tests/performance_check.py --max-initial-seconds 5.0
"""

from __future__ import annotations

import argparse
import json
import sys
from contextlib import nullcontext
from pathlib import Path
from time import perf_counter
from unittest.mock import patch

from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).resolve().parents[1]
APP_PATH = ROOT / "app.py"
SECTIONS = [
    "🔍 Search & Detail",
    "📊 Interactive Charts",
    "🔀 Pivot Table",
    "📑 Cross Report",
    "🎧 Listening Tracker",
]


class EmptyMusicResponse:
    """Minimal response used to keep CI performance checks independent of iTunes latency."""

    status_code = 200

    @staticmethod
    def json() -> dict:
        return {"results": []}


def measure_run(app: AppTest, timeout: int) -> dict[str, float | int]:
    """Run the current Streamlit state and return render time plus UI counters."""
    started = perf_counter()
    app.run(timeout=timeout)
    return {
        "seconds": round(perf_counter() - started, 3),
        "exceptions": len(app.exception),
        "plotly_charts": len(app.get("plotly_chart")),
        "dataframes": len(app.dataframe),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sections", action="store_true", help="Also measure each catalog section.")
    parser.add_argument("--json", action="store_true", help="Emit the report as JSON.")
    parser.add_argument(
        "--max-initial-seconds",
        type=float,
        default=None,
        help="Fail if the first render exceeds this duration.",
    )
    parser.add_argument("--timeout", type=int, default=90, help="Maximum seconds per Streamlit run.")
    parser.add_argument(
        "--skip-external-preview",
        action="store_true",
        help="Stub Apple Music requests for deterministic local and CI measurements.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    request_context = (
        patch("requests.get", return_value=EmptyMusicResponse())
        if args.skip_external_preview
        else nullcontext()
    )
    with request_context:
        app = AppTest.from_file(str(APP_PATH))
        report: dict[str, dict[str, float | int]] = {"initial": measure_run(app, args.timeout)}

        if args.sections:
            for section in SECTIONS:
                app.radio[0].set_value(section)
                report[section] = measure_run(app, args.timeout)

    failures: list[str] = []
    for name, metrics in report.items():
        if metrics["exceptions"]:
            failures.append(f"{name}: {metrics['exceptions']} Streamlit exception(s)")
    if args.max_initial_seconds is not None and report["initial"]["seconds"] > args.max_initial_seconds:
        failures.append(
            f"initial: {report['initial']['seconds']}s exceeds {args.max_initial_seconds}s budget"
        )

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for name, metrics in report.items():
            print(
                f"{name}: {metrics['seconds']}s | exceptions={metrics['exceptions']} | "
                f"plotly={metrics['plotly_charts']} | dataframes={metrics['dataframes']}"
            )

    if failures:
        print("Performance check failed: " + "; ".join(failures), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
