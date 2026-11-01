#!/usr/bin/env python3
"""Compare a legal singularity set with a local FramefieldToQuad binary, or run the LSS binary twice if that binary is absent.

Absolute tolerance on cross-field VTK vertices: 1e-6.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TOLERANCE = 1e-6

REPO = Path(__file__).resolve().parents[1]
FIXTURE_MESH = REPO / "fixtures" / "disk.obj"
FIXTURE_SING = REPO / "fixtures" / "disk_legal.vtk"


def parse_vtk_points(path: Path) -> list[list[float]]:
    text = path.read_text().splitlines()
    points: list[list[float]] = []
    i = 0
    while i < len(text):
        parts = text[i].split()
        if parts and parts[0] == "POINTS":
            n = int(parts[1])
            i += 1
            while len(points) < n and i < len(text):
                nums = [float(x) for x in text[i].split()]
                for k in range(0, len(nums), 3):
                    points.append(nums[k : k + 3])
                i += 1
            return points
        i += 1
    raise RuntimeError(f"no POINTS in {path}")


def max_abs_diff(a: list[list[float]], b: list[list[float]]) -> float:
    if len(a) != len(b):
        raise RuntimeError(f"point count {len(a)} != {len(b)}")
    worst = 0.0
    for pa, pb in zip(a, b):
        for xa, xb in zip(pa, pb):
            d = abs(xa - xb)
            if d > worst:
                worst = d
    return worst


def find_original_bin() -> Path | None:
    env_keys = (
        "FRAMEFIELD_TO_QUAD_INDEX_PRESCRIPTION",
        "SINGLEARN_BIN_TC_ORIGINAL",
    )
    for key in env_keys:
        value = os.environ.get(key)
        if value and Path(value).is_file():
            return Path(value)
    candidates = [
        Path.cwd() / "FramefieldToQuad" / "build" / "Release" / "bin" / "index_prescription",
        REPO.parent.parent / "FramefieldToQuad" / "build" / "Release" / "bin" / "index_prescription",
    ]
    for path in candidates:
        if path.is_file():
            return path
    return None


def find_lss_bin() -> Path:
    env = os.environ.get("SINGLEARN_BIN_TC")
    if env and Path(env).is_file():
        return Path(env)
    build_bin = REPO / "build" / "bin" / "index_prescription"
    if build_bin.is_file():
        return build_bin
    print(
        "Missing LSS index_prescription: set SINGLEARN_BIN_TC or run cmake --build trivial-connection/build",
        file=sys.stderr,
    )
    raise SystemExit(2)


def run_tc(binary: Path, out_vtk: Path) -> None:
    cmd = [
        str(binary),
        f"--mesh={FIXTURE_MESH}",
        f"--sing={FIXTURE_SING}",
        f"--cross={out_vtk}",
        "--planar=1",
        "--method=ls",
    ]
    completed = subprocess.run(cmd, check=False)
    if completed.returncode != 0:
        raise RuntimeError(f"{binary} exit {completed.returncode}")
    if not out_vtk.is_file():
        raise RuntimeError(f"{binary} did not write {out_vtk}")


def main() -> None:
    lss_bin = find_lss_bin()
    original = find_original_bin()
    tmp = Path(tempfile.mkdtemp(prefix="lss-tc-"))
    try:
        lss_out = tmp / "lss.vtk"
        run_tc(lss_bin, lss_out)
        if original is None:
            lss_out2 = tmp / "lss_repeat.vtk"
            run_tc(lss_bin, lss_out2)
            diff = max_abs_diff(parse_vtk_points(lss_out), parse_vtk_points(lss_out2))
            print(
                f"Local FramefieldToQuad/index_prescription was not found. "
                f"Ran the LSS binary twice. Vertex absolute error {diff} (tolerance {TOLERANCE})"
            )
            if diff > TOLERANCE:
                raise SystemExit(1)
            return
        orig_out = tmp / "original.vtk"
        run_tc(original, orig_out)
        diff = max_abs_diff(parse_vtk_points(lss_out), parse_vtk_points(orig_out))
        print(
            f"Compared {original} and {lss_bin}. Vertex absolute error {diff} (tolerance {TOLERANCE})"
        )
        if diff > TOLERANCE:
            raise SystemExit(1)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
