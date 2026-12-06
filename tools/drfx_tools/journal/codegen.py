"""Regenerate ``models_v1.py`` from ``schemas/journal_row.v1.json``.

The schema is the single source of truth for the journal contract. After editing it, run
this from ``tools/``::

    uv run python -m drfx_tools.journal.codegen

``tests/journal/test_codegen.py`` fails if the committed model is out of date with the schema.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from .paths import MODELS_V1, REPO_ROOT, SCHEMA_V1

# Pinned options: changing any of these changes the generated file.
CODEGEN_OPTIONS: tuple[str, ...] = (
    "--input-file-type", "jsonschema",
    "--output-model-type", "pydantic_v2.BaseModel",
    "--target-python-version", "3.12",
    "--class-name", "JournalRow",
    "--disable-timestamp",
    "--use-standard-collections",
    "--use-union-operator",
    "--enum-field-as-literal", "all",
    "--use-schema-description",
    "--use-field-description",
    "--collapse-root-models",
    "--use-annotated",
    "--field-constraints",
    "--formatters", "ruff-format", "ruff-check",
)  # fmt: skip


class CodegenError(RuntimeError):
    """datamodel-codegen failed; the message carries its stderr."""


def generate(output: Path, schema: Path = SCHEMA_V1) -> None:
    """Write the pydantic model generated from ``schema`` to ``output``.

    The generator formats its output with ruff, and ruff takes its settings (line length etc.)
    from the nearest pyproject.toml. To make the result independent of where ``output`` is,
    generate next to ``MODELS_V1`` (so ``tools/pyproject.toml`` always applies), then move it.
    """
    fd, staging_name = tempfile.mkstemp(prefix="_codegen_", suffix=".py", dir=MODELS_V1.parent)
    os.close(fd)
    staging = Path(staging_name)
    try:
        cmd = [
            sys.executable, "-m", "datamodel_code_generator",
            "--input", str(schema),
            "--output", str(staging),
            *CODEGEN_OPTIONS,
        ]  # fmt: skip
        # Fixed argv, no shell, our own interpreter: nothing user-controlled reaches the command.
        result = subprocess.run(cmd, capture_output=True, text=True, check=False)  # noqa: S603
        if result.returncode != 0:
            raise CodegenError(
                f"datamodel-codegen exited with {result.returncode} for {schema}:\n{result.stderr}"
            )
        shutil.move(staging, output)
    finally:
        staging.unlink(missing_ok=True)


def main() -> None:
    generate(MODELS_V1)
    print(f"wrote {MODELS_V1.relative_to(REPO_ROOT)} from {SCHEMA_V1.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
