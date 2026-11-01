"""Run morse_min_extraction on a VTK directory. Default persistence is 1e-2."""
import argparse
import os
import subprocess
import sys

from morse_env import (
    DEFAULT_PERSISTENCE,
    persistence_not_overridden,
    require_morse_binary,
)

_WORKER_BIN = None
_WORKER_CURL_DIR = None
_WORKER_SING_DIR = None
_WORKER_PROP = None
_WORKER_SMOOTH = None
_WORKER_THRESHOLD = None
_WORKER_FILES = None


def _extract_one(i: int):
    fname = _WORKER_FILES[i]
    curl_path = os.path.join(_WORKER_CURL_DIR, fname)
    sing_path = os.path.join(_WORKER_SING_DIR, fname)
    os.makedirs(os.path.dirname(sing_path), exist_ok=True)
    cmd = [
        _WORKER_BIN,
        f"--curl={curl_path}",
        f"--sing={sing_path}",
        f"--prop={_WORKER_PROP}",
        f"--smooth={_WORKER_SMOOTH}",
        f"--threshold={_WORKER_THRESHOLD}",
    ]
    completed = subprocess.run(cmd, check=False)
    if completed.returncode != 0:
        raise RuntimeError(
            f"{_WORKER_BIN} exit {completed.returncode}: {' '.join(cmd)}"
        )


def main(argv=None):
    binary = require_morse_binary("morse_min_extraction")

    parser = argparse.ArgumentParser(
        description="Extract Morse–Smale local minima from a geodesic VTK directory."
    )
    parser.add_argument("--curl", type=str, help="Input VTK directory")
    parser.add_argument("--sing", type=str, help="Output singularity VTK directory. Default: <curl>_sing")
    parser.add_argument(
        "--smooth",
        type=float,
        default=DEFAULT_PERSISTENCE,
        help="Persistence threshold. Default: 1e-2",
    )
    parser.add_argument("--prop", type=str, default="geodesic")
    parser.add_argument("--threshold", type=float, default=0.1)
    parser.add_argument("--n", type=int, default=1)
    args = parser.parse_args(argv)

    if args.curl is None or str(args.curl).strip() == "":
        print("--curl", file=sys.stderr)
        sys.exit(1)
    curl_dir = args.curl
    sing_dir = args.sing if args.sing else curl_dir + "_sing"
    if persistence_not_overridden(argv):
        print("persistence 1e-2", flush=True)

    seq_list = sorted(
        name for name in os.listdir(curl_dir)
        if os.path.isfile(os.path.join(curl_dir, name))
    )

    global _WORKER_BIN, _WORKER_CURL_DIR, _WORKER_SING_DIR
    global _WORKER_PROP, _WORKER_SMOOTH, _WORKER_THRESHOLD, _WORKER_FILES
    _WORKER_BIN = binary
    _WORKER_CURL_DIR = curl_dir
    _WORKER_SING_DIR = sing_dir
    _WORKER_PROP = args.prop
    _WORKER_SMOOTH = args.smooth
    _WORKER_THRESHOLD = args.threshold
    _WORKER_FILES = seq_list

    if not seq_list:
        return 0
    from tqdm.contrib.concurrent import process_map
    process_map(_extract_one, range(len(seq_list)), max_workers=args.n, chunksize=1)
    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
