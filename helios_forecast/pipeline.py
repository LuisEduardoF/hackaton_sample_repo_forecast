"""Monthly refresh entry point.

    python3 -m helios_forecast.pipeline --as-of 2026-08-03

FR-3 runs this on the 1st business day of the month, consuming every order
through the last day of the prior month. FR-6 says it must also be re-runnable
on demand outside that cadence — which is why `--as-of` is an argument rather
than being read from the clock.
"""

from __future__ import annotations

import argparse
import sys
import time
from datetime import date, datetime
from pathlib import Path

from . import __version__, config
from .aggregate import build_history
from .dates import month_start
from .forecast import generate_forecast
from .market import MarketContext
from .readers import (
    InputError,
    load_contract_overrides,
    load_market_signals,
    load_order_lines,
)
from .validation import Diagnostics, clean_order_lines, validate_market_signals
from .writer import write_forecast

# NFR-2: the full 3-month forecast must be generated within 4 hours of the
# trigger. Tracked so the run summary can say how much of that budget was used.
SLA_SECONDS = 4 * 60 * 60


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="helios_forecast",
        description="Generate the 3-month rolling methanol demand forecast.",
    )
    parser.add_argument(
        "--as-of",
        type=lambda s: datetime.strptime(s, "%Y-%m-%d").date(),
        default=date.today(),
        help="Run date (YYYY-MM-DD). Its month is the first forecast month.",
    )
    parser.add_argument("--input-dir", default=config.DEFAULT_INPUT_DIR)
    parser.add_argument("--output-dir", default=config.DEFAULT_OUTPUT_DIR)
    parser.add_argument(
        "--model-version",
        default=config.MODEL_VERSION,
        help="Stamped on every output row (FR-4).",
    )
    return parser.parse_args(argv)


def print_summary(
    diagnostics: Diagnostics, output_path: Path, elapsed: float
) -> None:
    print(f"\nwrote {output_path}", file=sys.stderr)
    print(f"elapsed {elapsed:.2f}s of the {SLA_SECONDS}s NFR-2 budget", file=sys.stderr)

    if diagnostics.counts:
        print("\nrun counters:", file=sys.stderr)
        for key in sorted(diagnostics.counts):
            print(f"  {key:<45} {diagnostics.counts[key]:>8,}", file=sys.stderr)

    if diagnostics.messages:
        print("\nnotes:", file=sys.stderr)
        for message in diagnostics.messages:
            print(f"  - {message}", file=sys.stderr)


def run(args: argparse.Namespace) -> Path:
    started = time.monotonic()
    diagnostics = Diagnostics()
    as_of_month = month_start(args.as_of)
    input_dir = Path(args.input_dir)

    order_lines, order_failures = load_order_lines(input_dir)
    diagnostics.bump("input.order_lines_read", len(order_lines))
    diagnostics.bump("input.order_lines_unparseable", len(order_failures))
    for failure in order_failures[:5]:
        diagnostics.note(f"unparseable order line — {failure}")

    signals, signal_failures = load_market_signals(
        input_dir / config.MARKET_SIGNAL_FILENAME
    )
    diagnostics.bump("input.market_records_read", len(signals))
    diagnostics.bump("input.market_records_unparseable", len(signal_failures))

    overrides = load_contract_overrides(input_dir / config.CONTRACT_OVERRIDE_FILENAME)
    diagnostics.bump("input.contract_overrides", len(overrides))

    clean_lines = clean_order_lines(order_lines, diagnostics)
    market = MarketContext(validate_market_signals(signals, diagnostics))
    history = build_history(clean_lines)

    rows = generate_forecast(
        history=history,
        market=market,
        as_of_month=as_of_month,
        overrides=overrides,
        diagnostics=diagnostics,
        model_version=args.model_version,
    )

    output_path = write_forecast(rows, args.output_dir, as_of_month)
    print_summary(diagnostics, output_path, time.monotonic() - started)
    return output_path


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    print(
        f"helios_forecast {__version__} — model {args.model_version} — "
        f"as of {args.as_of:%Y-%m-%d}",
        file=sys.stderr,
    )
    try:
        run(args)
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
