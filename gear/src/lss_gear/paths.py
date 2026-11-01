"""Resolve the output root from --out, --base, or SINGLEARN_DATA_ROOT."""

from __future__ import annotations

import os
import sys

ENV_DATA_ROOT = "SINGLEARN_DATA_ROOT"
CLI_OUT = "--out"
CLI_BASE = "--base"


def resolve_output_root(*cli_values: str | None, env_name: str = ENV_DATA_ROOT) -> str:
    """Return the first non-empty CLI value, otherwise the environment variable. Exit non-zero if all are missing."""
    for value in cli_values:
        if value:
            return value
    env_value = os.environ.get(env_name)
    if env_value:
        return env_value
    names = f"{CLI_OUT} / {CLI_BASE} / {env_name}"
    print(f"Missing output directory: provide {names}", file=sys.stderr)
    raise SystemExit(2)
