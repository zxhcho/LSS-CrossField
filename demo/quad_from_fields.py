#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Write one quad mesh from geodesic.vtk and cross_align.vtk.

Uses the QuadWild binary in SINGLEARN_BIN_QUADWILD and quadwild/cross_to_quad.py.
The triangle OBJ is the geodesic VTK. The cross field is the 5-point VTK.
The entry does not rotate, scale, or curl-reduce the field.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ENV_QUADWILD = "SINGLEARN_BIN_QUADWILD"
REPO = Path(__file__).resolve().parents[1]
ENTRY = REPO / "quadwild" / "cross_to_quad.py"


def vtk_triangles_to_obj(src: Path, dst: Path) -> None:
    lines = src.read_text(encoding="utf-8").splitlines()
    index = 0
    while index < len(lines) and not lines[index].startswith("POINTS"):
        index += 1
    if index >= len(lines):
        raise SystemExit(f"POINTS missing: {src}")
    point_count = int(lines[index].split()[1])
    index += 1
    coords: list[str] = []
    while len(coords) < point_count * 3:
        if index >= len(lines):
            raise SystemExit(f"POINTS ended early: {src}")
        coords.extend(lines[index].split())
        index += 1
    while index < len(lines) and not lines[index].startswith("CELLS"):
        index += 1
    if index >= len(lines):
        raise SystemExit(f"CELLS missing: {src}")
    cell_count = int(lines[index].split()[1])
    index += 1
    faces: list[tuple[int, int, int]] = []
    for _ in range(cell_count):
        if index >= len(lines):
            raise SystemExit(f"CELLS ended early: {src}")
        row = lines[index].split()
        index += 1
        if len(row) != 4 or row[0] != "3":
            raise SystemExit(f"non-triangle cell in {src}")
        faces.append((int(row[1]) + 1, int(row[2]) + 1, int(row[3]) + 1))
    with dst.open("w", encoding="utf-8") as handle:
        for vertex in range(point_count):
            handle.write(
                "v %s %s %s\n"
                % (coords[3 * vertex], coords[3 * vertex + 1], coords[3 * vertex + 2])
            )
        for face in faces:
            handle.write("f %d %d %d\n" % face)


def write_quad(sample: Path, quad_path: Path) -> None:
    geodesic = sample / "geodesic.vtk"
    cross = sample / "cross_align.vtk"
    if not geodesic.is_file():
        raise SystemExit(f"missing geodesic.vtk: {geodesic}")
    if not cross.is_file():
        raise SystemExit(f"missing cross_align.vtk: {cross}")
    if not ENTRY.is_file():
        raise SystemExit(f"missing entry: {ENTRY}")
    binary = os.environ.get(ENV_QUADWILD, "").strip()
    if not binary or not os.path.isfile(binary):
        print(
            f"Missing optional QuadWild: unset {ENV_QUADWILD}.",
            file=sys.stderr,
        )
        raise SystemExit(2)
    quad_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="lss-quad-") as temporary:
        work = Path(temporary)
        triangle = work / "geodesic.obj"
        produced = work / "quad.obj"
        vtk_triangles_to_obj(geodesic, triangle)
        completed = subprocess.run(
            [
                sys.executable,
                str(ENTRY),
                "--tri",
                str(triangle),
                "--cross",
                str(cross),
                "--quad",
                str(produced),
            ],
            check=False,
        )
        if completed.returncode != 0:
            raise SystemExit(completed.returncode)
        if not produced.is_file():
            raise SystemExit(f"quad was not written: {produced}")
        shutil.copyfile(produced, quad_path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Quad mesh from one sample directory.")
    parser.add_argument("--sample", required=True, help="Directory with geodesic.vtk and cross_align.vtk")
    parser.add_argument("--quad", default=None, help="Output quad OBJ. Default: <sample>/quad.obj")
    args = parser.parse_args(argv)
    sample = Path(args.sample)
    quad_path = Path(args.quad) if args.quad else sample / "quad.obj"
    write_quad(sample, quad_path)
    print(quad_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
