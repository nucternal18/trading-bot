"""Contract tests for the strict journal CSV reader."""

from __future__ import annotations

from pathlib import Path

import pytest

from drfx_tools.journal import JournalValidationError, columns, read_journal_csv

from .conftest import CLOSED_FIELDS, OPENED_FIELDS, WriteCsv, row

FIXTURE = Path(__file__).parents[1] / "fixtures" / "journal_v1_example.csv"


def test_example_fixture_parses_with_python_types() -> None:
    rows = read_journal_csv(FIXTURE)
    assert [r.event for r in rows] == ["DETECTED", "ZONE_TOUCH", "OPENED", "CLOSED", "REJECTED"]
    detected, _, opened, closed, rejected = rows
    assert detected.account_login == 10000001
    assert detected.zone_touch_time is None
    assert detected.entry_price is None
    assert opened.entry_price == pytest.approx(1.0842)
    assert opened.ticket == 5
    assert closed.close_reason == "TP1"
    assert rejected.reason_code == "news_block"


def test_empty_fields_become_none(write_csv: WriteCsv) -> None:
    (parsed,) = read_journal_csv(write_csv([row()]))
    assert parsed.ew_context is None
    assert parsed.retr_time_ratio is None


def test_leading_bom_is_accepted(write_csv: WriteCsv) -> None:
    assert len(read_journal_csv(write_csv([row()], bom=True))) == 1


def test_empty_file_is_rejected(tmp_path: Path) -> None:
    path = tmp_path / "empty.csv"
    path.write_text("", encoding="utf-8")
    with pytest.raises(JournalValidationError, match="empty"):
        read_journal_csv(path)


def test_header_out_of_order_names_the_position(write_csv: WriteCsv) -> None:
    header = list(columns())
    header[1], header[2] = header[2], header[1]
    with pytest.raises(JournalValidationError, match="out of order: position 2") as exc:
        read_journal_csv(write_csv([row()], header=header))
    assert exc.value.line == 1


def test_missing_and_unexpected_columns_are_listed(write_csv: WriteCsv) -> None:
    header = [c for c in columns() if c != "equity_before"] + ["balance"]
    with pytest.raises(JournalValidationError) as exc:
        read_journal_csv(write_csv([row()], header=header))
    assert "missing columns ['equity_before']" in str(exc.value)
    assert "unexpected columns ['balance']" in str(exc.value)


def test_wrong_field_count_reports_the_line(write_csv: WriteCsv) -> None:
    path = write_csv([row()])
    with path.open("a", encoding="utf-8") as handle:
        handle.write("1,too,few\n")
    with pytest.raises(JournalValidationError, match="expected 56 fields, got 3") as exc:
        read_journal_csv(path)
    assert exc.value.line == 3


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"ticket": "1.5"}, "ticket: expected an integer"),
        ({"entry_price": "abc"}, "entry_price: expected a number"),
        ({"result_r": "nan"}, "result_r: expected a finite number"),
        ({"schema_version": "2"}, "schema_version"),
        ({"mode": "PAPER"}, "mode"),
        ({"event_time_utc": "2024-03-04T08:00:00"}, "event_time_utc"),
        ({"risk_pct": "2.5"}, "risk_pct"),
        ({"setup_id": "EURUSD"}, "setup_id"),
    ],
)
def test_bad_values_are_rejected(
    write_csv: WriteCsv, overrides: dict[str, str], message: str
) -> None:
    with pytest.raises(JournalValidationError, match=message) as exc:
        read_journal_csv(write_csv([row(), row(**overrides)]))
    assert exc.value.line == 3


@pytest.mark.parametrize("field", ["entry_mode", "ticket", "entry_price", "sl", "volume"])
def test_opened_requires_trade_fields(write_csv: WriteCsv, field: str) -> None:
    good = row(**OPENED_FIELDS)
    read_journal_csv(write_csv([good]))
    with pytest.raises(JournalValidationError, match=field):
        read_journal_csv(write_csv([good | {field: ""}]))


@pytest.mark.parametrize("field", ["close_reason", "result_r", "pnl_account_ccy"])
def test_closed_requires_result_fields(write_csv: WriteCsv, field: str) -> None:
    good = row(**CLOSED_FIELDS)
    read_journal_csv(write_csv([good]))
    with pytest.raises(JournalValidationError, match=field):
        read_journal_csv(write_csv([good | {field: ""}]))


@pytest.mark.parametrize("event", ["REJECTED", "INVALIDATED"])
def test_rejections_require_reason_code(write_csv: WriteCsv, event: str) -> None:
    read_journal_csv(write_csv([row(event=event, reason_code="spread_too_wide")]))
    with pytest.raises(JournalValidationError, match="reason_code"):
        read_journal_csv(write_csv([row(event=event)]))
