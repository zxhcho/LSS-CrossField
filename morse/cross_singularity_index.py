"""Assign each Morse minimum the nearest integer index from an index field."""
import argparse
import os
import sys

from morse_env import require_morse_binary

_WORKER_SING_DIR = None
_WORKER_INDEX_DIR = None
_WORKER_OUT_DIR = None
_WORKER_FILES = None

IDX_MAP = {1: 0, 0: -2, 2: 2}


def _assign_one(i: int):
    import numpy as np
    from sklearn.neighbors import KDTree
    import vtk_io

    fname = _WORKER_FILES[i]
    sing_path = os.path.join(_WORKER_SING_DIR, fname)
    index_path = os.path.join(_WORKER_INDEX_DIR, fname)
    out_path = os.path.join(_WORKER_OUT_DIR, fname)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    sing_v, sing_vf, _ = vtk_io.read_vtk_with_attribute(sing_path)
    index_v, _, index = vtk_io.read_vtk_with_attribute(index_path)

    tree = KDTree(index_v)
    neighbors = tree.query(sing_v, 1, return_distance=False).reshape(-1)
    out_index = index[neighbors]
    out_index = np.vectorize(IDX_MAP.get)(out_index, out_index)
    vtk_io.write_vtk_with_attribute(out_path, sing_v, sing_vf, out_index, "index")


def main(argv=None):
    # Exit non-zero and print SINGLEARN_BIN_MORSE when it is unset.
    # This script assigns nearest-neighbor indices and does not call the Morse binary.
    # It still resolves the variable so the path convention matches the other script.
    require_morse_binary("morse_min_extraction_with_index")

    parser = argparse.ArgumentParser(
        description="Assign Morse minima the nearest integer index from an index field."
    )
    parser.add_argument("--sing", type=str, help="Morse-minima VTK directory")
    parser.add_argument("--index", type=str, help="Vertex index-field VTK directory")
    parser.add_argument("--out", type=str, help="Output directory. Default: <sing>_index")
    parser.add_argument("--n", type=int, default=12)
    args = parser.parse_args(argv)

    if args.sing is None or str(args.sing).strip() == "":
        print("--sing", file=sys.stderr)
        sys.exit(1)
    if args.index is None or str(args.index).strip() == "":
        print("--index", file=sys.stderr)
        sys.exit(1)

    sing_dir = args.sing
    index_dir = args.index
    out_dir = args.out if args.out else sing_dir + "_index"

    seq_list = sorted(
        name for name in os.listdir(sing_dir)
        if os.path.isfile(os.path.join(sing_dir, name))
    )

    global _WORKER_SING_DIR, _WORKER_INDEX_DIR, _WORKER_OUT_DIR, _WORKER_FILES
    _WORKER_SING_DIR = sing_dir
    _WORKER_INDEX_DIR = index_dir
    _WORKER_OUT_DIR = out_dir
    _WORKER_FILES = seq_list

    if not seq_list:
        return 0
    from tqdm.contrib.concurrent import process_map
    process_map(_assign_one, range(len(seq_list)), max_workers=args.n, chunksize=1)
    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
