# SPDX-License-Identifier: MIT
"""Resolve the data path from --data-root or SINGLEARN_DATA_ROOT."""
import os
import sys

ENV_DATA_ROOT = "SINGLEARN_DATA_ROOT"
CLI_DATA_ROOT = "--data-root"


def fail(message, code=1):
    print(message, file=sys.stderr)
    sys.exit(code)


def data_root_from_env():
    root = os.environ.get(ENV_DATA_ROOT)
    if root is None:
        return None
    root = str(root).strip()
    if root == "":
        return None
    return root


def resolve_data_root(cli_value, config_path=""):
    """Return --data-root or $SINGLEARN_DATA_ROOT. None if both are missing."""
    if cli_value:
        return cli_value
    return data_root_from_env()


def require_data_root(cli_value, config_path=""):
    root = resolve_data_root(cli_value, config_path)
    if root is None:
        names = f"{CLI_DATA_ROOT} / {ENV_DATA_ROOT}"
        cfg = f"config: {config_path}" if config_path else ""
        extra = f" {cfg}" if cfg else ""
        fail(f"Missing {names}.{extra}".rstrip())
    return root
