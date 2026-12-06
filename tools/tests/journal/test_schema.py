"""The schema file is valid and internally consistent, and the model matches it."""

from __future__ import annotations

from jsonschema import Draft202012Validator

from drfx_tools.journal import JournalRow, columns
from drfx_tools.journal.reader import _schema


def test_schema_is_valid_draft_2020_12() -> None:
    Draft202012Validator.check_schema(_schema())


def test_csv_columns_required_and_properties_agree_in_order() -> None:
    schema = _schema()
    assert list(columns()) == schema["required"] == list(schema["properties"])
    assert len(set(columns())) == len(columns())


def test_generated_model_fields_follow_csv_column_order() -> None:
    assert tuple(JournalRow.model_fields) == columns()
