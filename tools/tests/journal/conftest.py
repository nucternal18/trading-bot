"""Shared builders for journal tests. All values are fake (no real accounts)."""

from __future__ import annotations

import csv
from collections.abc import Callable, Iterable
from pathlib import Path

import pytest

from drfx_tools.journal import columns

T = "2024-03-04T10:00:00"

BASE_ROW: dict[str, str] = {c: "" for c in columns()} | {
    "schema_version": "1",
    "build_id": "example-build-0001",
    "account_login": "10000001",
    "server": "ExampleBroker-Demo",
    "mode": "TESTER",
    "event_time": T,
    "event_time_utc": "2024-03-04T08:00:00Z",
    "event": "DETECTED",
    "setup_id": "10000001-EURUSD-1709294400",
    "symbol": "EURUSD",
    "direction": "LONG",
    "p1_price": "1.07950", "p1_time": "2024-02-14T08:00:00",
    "p2_price": "1.08880", "p2_time": "2024-02-22T12:00:00",
    "p3_price": "1.07960", "p3_time": "2024-02-28T16:00:00",
    "p4_price": "1.09810", "p4_time": "2024-03-01T12:00:00",
    "reanchor_count": "0",
    "fib_0": "1.09810", "fib_1": "1.07960", "fib_05": "1.08885",
    "fib_071": "1.08497", "fib_0786": "1.08356", "fib_0886": "1.08171",
    "tp1": "1.09810", "tp2": "1.10310", "tp3": "1.10953",
    "retr_grade": "PENDING",
    "ew_verdict": "UNKNOWN",
    "ew_rule1": "NA", "ew_rule2": "NA", "ew_rule3": "NA", "ew_rule4": "NA", "ew_rule5": "NA",
}  # fmt: skip

OPENED_FIELDS: dict[str, str] = {
    "event": "OPENED",
    "entry_mode": "A_MARKET",
    "ticket": "5",
    "entry_price": "1.08420",
    "sl": "1.07900",
    "tp": "1.09810",
    "volume": "0.19",
    "risk_pct": "1.0",
    "planned_rr": "2.67",
    "spread_points": "7",
    "equity_before": "10000.00",
}

CLOSED_FIELDS: dict[str, str] = OPENED_FIELDS | {
    "event": "CLOSED",
    "close_reason": "TP1",
    "result_r": "2.61",
    "pnl_account_ccy": "261.00",
}


def row(**overrides: str) -> dict[str, str]:
    """A valid DETECTED row with ``overrides`` applied."""
    unknown = set(overrides) - set(columns())
    assert not unknown, f"unknown columns in test row: {unknown}"
    return BASE_ROW | overrides


WriteCsv = Callable[..., Path]


@pytest.fixture
def write_csv(tmp_path: Path) -> WriteCsv:
    """Write rows (dicts in schema column order) to a CSV and return its path."""

    def _write(
        rows: Iterable[dict[str, str]],
        header: list[str] | None = None,
        name: str = "journal.csv",
        bom: bool = False,
    ) -> Path:
        path = tmp_path / name
        cols = header if header is not None else list(columns())
        with path.open("w", newline="", encoding="utf-8-sig" if bom else "utf-8") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(cols)
            for r in rows:
                writer.writerow([r.get(c, "") for c in cols])
        return path

    return _write
