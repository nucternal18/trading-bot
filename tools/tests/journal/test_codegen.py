"""models_v1.py must be exactly what the generator produces from the current schema."""

from __future__ import annotations

from pathlib import Path

from drfx_tools.journal.codegen import generate
from drfx_tools.journal.paths import MODELS_V1


def test_committed_model_is_up_to_date_with_schema(tmp_path: Path) -> None:
    fresh = tmp_path / "models_v1.py"
    generate(fresh)
    assert fresh.read_text(encoding="utf-8") == MODELS_V1.read_text(encoding="utf-8"), (
        "models_v1.py is stale: run `uv run python -m drfx_tools.journal.codegen` in tools/"
    )
