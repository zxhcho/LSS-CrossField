#!/usr/bin/env python3
"""Batch: singularity VTK, trivial-connection cross field, boundary alignment.

Executable paths come only from SINGLEARN_BIN_TC and SINGLEARN_BIN_ALIGN.
If either is missing, the process exits non-zero and prints both names. There is no default path.

SINGLEARN_BIN_TC is index_prescription or singularity_to_cross_with_multi_boundary.
SINGLEARN_BIN_ALIGN is cross_align_to_boundary.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

ENV_TC = "SINGLEARN_BIN_TC"
ENV_ALIGN = "SINGLEARN_BIN_ALIGN"


def require_bins() -> tuple[str, str]:
    tc = os.environ.get(ENV_TC)
    align = os.environ.get(ENV_ALIGN)
    if not tc or not align:
        print(
            f"Missing executable path: set {ENV_TC} and {ENV_ALIGN}",
            file=sys.stderr,
        )
        raise SystemExit(2)
    return tc, align


def run_one(tc: str, align: str, tri_path: str, sing_path: str, cross_path: str, align_path: str) -> None:
    if not os.path.exists(sing_path):
        return
    os.makedirs(os.path.dirname(cross_path) or ".", exist_ok=True)
    os.makedirs(os.path.dirname(align_path) or ".", exist_ok=True)
    subprocess.run(
        [tc, f"--mesh={tri_path}", f"--sing={sing_path}", f"--cross={cross_path}"],
        check=False,
    )
    if os.path.exists(cross_path):
        subprocess.run(
            [align, f"--tri={tri_path}", f"--cross={cross_path}", f"--align={align_path}"],
            check=False,
        )


def _job(payload: tuple[str, str, str, str, str, str]) -> None:
    run_one(*payload)


def main() -> None:
    parser = argparse.ArgumentParser(description="Batch singularities to boundary-aligned cross fields")
    parser.add_argument("--cross", type=str, required=True, help="Output cross-field directory")
    parser.add_argument("--sing", type=str, required=True, help="Input singularity VTK directory")
    parser.add_argument("--mesh", type=str, required=True, help="Input triangle OBJ directory")
    parser.add_argument("--mode", type=str, default="planer")
    parser.add_argument("--n", type=int, default=1)
    args = parser.parse_args()

    tc, align = require_bins()

    mesh_dir = args.mesh
    sing_dir = args.sing
    cross_dir = args.cross
    align_dir = cross_dir + "_align"

    jobs: list[tuple[str, str, str, str, str, str]] = []
    for fname in sorted(os.listdir(mesh_dir)):
        tri_path = os.path.join(mesh_dir, fname)
        if not os.path.isfile(tri_path):
            continue
        stem_vtk = fname.replace(".obj", ".vtk")
        jobs.append(
            (
                tc,
                align,
                tri_path,
                os.path.join(sing_dir, stem_vtk),
                os.path.join(cross_dir, stem_vtk),
                os.path.join(align_dir, stem_vtk),
            )
        )

    if args.n <= 1:
        for job in jobs:
            _job(job)
        return

    with ProcessPoolExecutor(max_workers=args.n) as pool:
        list(pool.map(_job, jobs))


if __name__ == "__main__":
    main()
