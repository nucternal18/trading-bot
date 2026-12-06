"""Locations of the journal contract files in the repository."""

from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
SCHEMA_V1 = REPO_ROOT / "schemas" / "journal_row.v1.json"
MODELS_V1 = Path(__file__).with_name("models_v1.py")
