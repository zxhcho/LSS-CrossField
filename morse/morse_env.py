"""Resolve the Morse executable. Exit non-zero if SINGLEARN_BIN_MORSE is unset."""
import os
import sys

ENV_BIN_MORSE = "SINGLEARN_BIN_MORSE"
DEFAULT_PERSISTENCE = 1e-2


def require_morse_binary(executable_name: str) -> str:
    raw = os.environ.get(ENV_BIN_MORSE)
    if raw is None or str(raw).strip() == "":
        print(ENV_BIN_MORSE, file=sys.stderr)
        sys.exit(1)
    raw = os.path.expanduser(str(raw).strip())
    if os.path.isdir(raw):
        return os.path.join(raw, executable_name)
    return raw


def persistence_not_overridden(argv) -> bool:
    if argv is None:
        argv = sys.argv[1:]
    for item in argv:
        if item == "--smooth" or item.startswith("--smooth="):
            return False
    return True
