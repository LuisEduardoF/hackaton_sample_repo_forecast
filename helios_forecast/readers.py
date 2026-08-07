"""Loading the two documented inputs, plus the optional contract overrides.

Readers parse and coerce only. Anything that decides whether a row is
acceptable lives in `validation.py`, so the arrival rules stay in one place.
"""

from __future__ import annotations

import csv
import xml.etree.ElementTree as ET
from datetime import date, datetime
from pathlib import Path

from . import config
from .models import ContractOverride, MarketSignal, OrderLine

TRUE_STRINGS = {"true", "1", "yes", "y"}


class InputError(Exception):
    """An input file is missing or structurally unreadable."""


def _parse_date(raw: str | None) -> date | None:
    raw = (raw or "").strip()
    if not raw:
        return None
    return datetime.strptime(raw, "%Y-%m-%d").date()


def _parse_float(raw: str | None) -> float | None:
    raw = (raw or "").strip()
    if not raw:
        return None
    return float(raw)


def _parse_bool(raw: str | None) -> bool:
    return (raw or "").strip().lower() in TRUE_STRINGS


def load_order_lines(input_dir: str | Path) -> tuple[list[OrderLine], list[str]]:
    """Read every `sales_orders_YYYYMM.csv` in `input_dir`.

    Returns the parsed lines plus a list of parse failures. A single malformed
    line must not abort a monthly run (NFR-1: the refresh has to go out on the
    1st business day), so failures are collected and reported, not raised.
    """
    input_dir = Path(input_dir)
    paths = sorted(input_dir.glob(config.ORDER_FILE_GLOB))
    if not paths:
        raise InputError(
            f"no files matching {config.ORDER_FILE_GLOB} in {input_dir} — "
            f"run scripts/generate_sample_data.py first"
        )

    lines: list[OrderLine] = []
    failures: list[str] = []

    for path in paths:
        with path.open(newline="", encoding="utf-8") as handle:
            for lineno, row in enumerate(csv.DictReader(handle), start=2):
                try:
                    lines.append(
                        OrderLine(
                            order_id=(row["order_id"] or "").strip(),
                            customer_id=(row["customer_id"] or "").strip(),
                            customer_segment=(row["customer_segment"] or "").strip(),
                            sku=(row["sku"] or "").strip(),
                            order_date=_parse_date(row["order_date"]),
                            ship_date=_parse_date(row["ship_date"]),
                            quantity_tonnes=_parse_float(row["quantity_tonnes"]),
                            unit_price_usd=_parse_float(row["unit_price_usd"]),
                            contract_type=(row["contract_type"] or "").strip(),
                            region=(row["region"] or "").strip(),
                            order_status=(row["order_status"] or "").strip(),
                        )
                    )
                except (KeyError, TypeError, ValueError) as exc:
                    failures.append(f"{path.name}:{lineno}: {exc}")

    return lines, failures


def load_market_signals(path: str | Path) -> tuple[list[MarketSignal], list[str]]:
    """Read the monthly market/macro signal records.

    The document is the manually compiled XML described in
    context/data/input/02-market-and-macro-signals.xml; `<record>` elements
    carry the fields as attributes.
    """
    path = Path(path)
    if not path.exists():
        raise InputError(f"market signal file not found: {path}")

    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as exc:
        raise InputError(f"market signal file is not valid XML: {exc}") from exc

    signals: list[MarketSignal] = []
    failures: list[str] = []

    for index, element in enumerate(root.iter("record"), start=1):
        try:
            signals.append(
                MarketSignal(
                    date=_parse_date(element.get("date")),
                    nat_gas_price_usd_mmbtu=_parse_float(
                        element.get("nat_gas_price_usd_mmbtu")
                    ),
                    downstream_industrial_index=_parse_float(
                        element.get("downstream_industrial_index")
                    ),
                    blending_mandate_flag=_parse_bool(
                        element.get("blending_mandate_flag")
                    ),
                    notes=(element.get("notes") or "").strip() or None,
                )
            )
        except (TypeError, ValueError) as exc:
            failures.append(f"{path.name} record #{index}: {exc}")

    return signals, failures


def load_contract_overrides(path: str | Path) -> list[ContractOverride]:
    """Read known term-contract renewals, if the optional file is present.

    Absent file is the normal case and is not an error — see the note on
    `ContractOverride` about why this input exists at all.
    """
    path = Path(path)
    if not path.exists():
        return []

    overrides: list[ContractOverride] = []
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            effective = _parse_date(row["effective_month"])
            overrides.append(
                ContractOverride(
                    sku=row["sku"].strip(),
                    customer_segment=row["customer_segment"].strip(),
                    effective_month=effective.replace(day=1),
                    nominated_tonnes=float(row["nominated_tonnes"]),
                )
            )
    return overrides
