"""Resolve a data path from the CLI or SINGLEARN_DATA_ROOT."""
import os
import sys

ENV_DATA_ROOT = "SINGLEARN_DATA_ROOT"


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


def resolve_path(cli_value, flag_name, env_subdir=None):
    """Return the CLI path, or $SINGLEARN_DATA_ROOT/<env_subdir>.

    Does not check that the path exists. Output directories may be created later.
    """
    if cli_value:
        return cli_value
    root = data_root_from_env()
    if root is None:
        fail(
            f"Missing {flag_name}, and {ENV_DATA_ROOT} is unset. "
            f"Pass {flag_name} or set {ENV_DATA_ROOT}."
        )
    if env_subdir:
        return os.path.join(root, env_subdir)
    return root


def require_dir(path, what):
    if not os.path.isdir(path):
        fail(f"Missing directory {what}: {path}")
    return path
