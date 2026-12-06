"""Strict reader for EA journal CSV files (schema v1).

A file is accepted only if:

1. its header equals ``x-csv.columns`` from the schema exactly (same names, same order);
2. every row has one value per column;
3. every row, after type conversion, validates against the full JSON Schema, including the
   event-specific rules for OPENED, CLOSED and REJECTED/INVALIDATED that the pydantic model
   doesn't express.

Any failure raises :class:`JournalValidationError` with the file and the 1-based line number.
"""

from __future__ import annotations

import csv
import json
import math
import re
from collections.abc import Iterator
from functools import cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from pydantic import ValidationError

from .models_v1 import JournalRow
from .paths import SCHEMA_V1

_INT_RE = re.compile(r"-?\d+")

Scalar = str | int | float | None


class JournalValidationError(ValueError):
    """A journal file or row breaks the v1 contract."""

    def __init__(self, path: Path, line: int, problems: list[str]) -> None:
        self.path = path
        self.line = line
        self.problems = problems
        super().__init__(f"{path}:{line}: " + "; ".join(problems))


@cache
def _schema() -> dict[str, Any]:
    schema: dict[str, Any] = json.loads(SCHEMA_V1.read_text(encoding="utf-8"))
    return schema


@cache
def _validator() -> Draft202012Validator:
    return Draft202012Validator(_schema())


@cache
def columns() -> tuple[str, ...]:
    """The CSV columns, in the order the EA must write them."""
    return tuple(_schema()["x-csv"]["columns"])


@cache
def _json_types(column: str) -> frozenset[str]:
    """The JSON types allowed for ``column``, with ``$ref`` and ``const`` resolved."""
    prop: dict[str, Any] = _schema()["properties"][column]
    ref = prop.get("$ref")
    if isinstance(ref, str):
        prop = _schema()["$defs"][ref.removeprefix("#/$defs/")]
    if "const" in prop:
        return frozenset({"integer" if isinstance(prop["const"], int) else "string"})
    declared = prop.get("type", "string")
    return frozenset([declared] if isinstance(declared, str) else declared)


def _convert(column: str, text: str) -> Scalar:
    """Turn one CSV field into the Python value the schema expects. Empty means null."""
    if text == "":
        return None
    types = _json_types(column)
    if "integer" in types:
        if not _INT_RE.fullmatch(text):
            raise ValueError(f"{column}: expected an integer, got {text!r}")
        return int(text)
    if "number" in types:
        try:
            value = float(text)
        except ValueError:
            raise ValueError(f"{column}: expected a number, got {text!r}") from None
        if not math.isfinite(value):
            raise ValueError(f"{column}: expected a finite number, got {text!r}")
        return value
    return text


def _describe_header_mismatch(header: list[str]) -> str:
    expected = columns()
    missing = [c for c in expected if c not in header]
    unexpected = [c for c in header if c not in expected]
    if missing or unexpected:
        parts = []
        if missing:
            parts.append(f"missing columns {missing}")
        if unexpected:
            parts.append(f"unexpected columns {unexpected}")
        return "header doesn't match schema v1: " + ", ".join(parts)
    first = next(i for i, (a, b) in enumerate(zip(header, expected, strict=True)) if a != b)
    return (
        f"header columns are out of order: position {first + 1} is {header[first]!r}, "
        f"schema v1 expects {expected[first]!r}"
    )


def parse_row(raw: dict[str, str], *, path: Path, line: int) -> JournalRow:
    """Convert, validate and model one CSV row given as column → text."""
    problems: list[str] = []
    values: dict[str, Scalar] = {}
    for column, text in raw.items():
        try:
            values[column] = _convert(column, text)
        except ValueError as exc:
            problems.append(str(exc))
    if problems:
        raise JournalValidationError(path, line, problems)

    schema_errors = sorted(_validator().iter_errors(values), key=lambda e: list(e.absolute_path))
    if schema_errors:
        raise JournalValidationError(
            path,
            line,
            [
                f"{'.'.join(map(str, e.absolute_path)) or '<row>'}: {e.message}"
                for e in schema_errors
            ],
        )

    try:
        return JournalRow.model_validate(values)
    except ValidationError as exc:  # schema and model disagree: models_v1.py is stale
        raise JournalValidationError(
            path,
            line,
            [f"model: {'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors()],
        ) from exc


def iter_journal_csv(path: Path) -> Iterator[JournalRow]:
    """Yield validated rows from a journal CSV file, failing on the first bad line."""
    # utf-8-sig accepts a leading BOM if the writer adds one.
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.reader(handle)
        header = next(reader, None)
        if header is None:
            raise JournalValidationError(path, 1, ["file is empty, expected a header row"])
        if tuple(header) != columns():
            raise JournalValidationError(path, 1, [_describe_header_mismatch(header)])
        for fields in reader:
            line = reader.line_num
            if len(fields) != len(header):
                raise JournalValidationError(
                    path, line, [f"expected {len(header)} fields, got {len(fields)}"]
                )
            yield parse_row(dict(zip(header, fields, strict=True)), path=path, line=line)


def read_journal_csv(path: Path) -> list[JournalRow]:
    """Read and validate a whole journal CSV file."""
    return list(iter_journal_csv(path))
