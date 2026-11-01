#!/usr/bin/env python3
"""Optional quads: write the cross-field first arm unchanged, then call QuadWild.

This entry does not rotate, scale, or curl-reduce the field.
The QuadWild executable comes only from SINGLEARN_BIN_QUADWILD.
If that variable is missing, the process exits 2 and names it.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ENV_QUADWILD = "SINGLEARN_BIN_QUADWILD"

_MISSING_DEP = (
    f"Missing optional QuadWild: unset {ENV_QUADWILD}. "
    "This entry does not fetch or compile QuadWild. "
    "Build it yourself (GPLv3; do not copy its source into this directory) "
    f"and export {ENV_QUADWILD}."
)

SETUP_TEXT = (
    "do_remesh 0\n"
    "sharp_feature_thr 35\n"
    "alpha 0.02\n"
    "scaleFact 1\n"
)


def _is_help(argv: list[str]) -> bool:
    return any(item in ("-h", "--help") for item in argv)


def require_quadwild() -> str:
    raw = os.environ.get(ENV_QUADWILD)
    if raw is None or str(raw).strip() == "":
        print(_MISSING_DEP, file=sys.stderr)
        raise SystemExit(2)
    path = os.path.expanduser(str(raw).strip())
    if os.path.isdir(path):
        path = os.path.join(path, "quadwild")
    if not os.path.isfile(path):
        print(
            f"Missing optional QuadWild: {ENV_QUADWILD} is not a file: {path}",
            file=sys.stderr,
        )
        raise SystemExit(2)
    return path


def load_first_arms(path: str) -> list[tuple[float, float, float]]:
    points: list[tuple[float, float, float]] = []
    with open(path, encoding="utf-8") as handle:
        while True:
            line = handle.readline()
            if line == "":
                break
            parts = line.split()
            if not parts:
                continue
            if parts[0] != "POINTS":
                continue
            count = int(parts[1])
            for _ in range(count):
                row = handle.readline()
                if row == "":
                    raise SystemExit(1)
                xyz = row.split()
                points.append((float(xyz[0]), float(xyz[1]), float(xyz[2])))
            break
    if not points or len(points) % 5 != 0:
        print(
            f"cross-field VTK vertex count is not a multiple of 5: {path}",
            file=sys.stderr,
        )
        raise SystemExit(1)
    arms: list[tuple[float, float, float]] = []
    for index in range(0, len(points), 5):
        base = points[index]
        tip = points[index + 1]
        arms.append((tip[0] - base[0], tip[1] - base[1], tip[2] - base[2]))
    return arms


def obj_face_sizes(path: str) -> list[int]:
    sizes: list[int] = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            if not line.startswith("f "):
                continue
            sizes.append(len(line.split()) - 1)
    return sizes


def quad_face_error(path: str) -> str | None:
    sizes = obj_face_sizes(path)
    if not sizes or any(size != 4 for size in sizes):
        return "non_quad_face"
    return None


def rosy_text(arms: list[tuple[float, float, float]]) -> str:
    lines = [str(len(arms)), "4"]
    for arm in arms:
        lines.append(f"{arm[0]:.17g} {arm[1]:.17g} {arm[2]:.17g}")
    return "\n".join(lines) + "\n"


def _reject_arms(arms: list[tuple[float, float, float]], face_count: int) -> None:
    if len(arms) != face_count:
        print(
            f"face_count cross={len(arms)} mesh={face_count}",
            file=sys.stderr,
        )
        raise SystemExit(1)
    for arm in arms:
        if arm == (0.0, 0.0, 0.0):
            print("zero_arm", file=sys.stderr)
            raise SystemExit(1)


def _run(cmd: list[str], cwd: str) -> None:
    completed = subprocess.run(cmd, cwd=cwd, check=False)
    if completed.returncode != 0:
        print(
            f"QuadWild exit {completed.returncode}: {' '.join(cmd)}",
            file=sys.stderr,
        )
        raise SystemExit(completed.returncode)


def _quadwild_output(mesh_copy: Path) -> Path | None:
    # bimdf writes <stem>_rem_quadrangulation*.obj.
    # The other names are the older QuadWild layout.
    names = [
        mesh_copy.stem + "_quadrangulation_smooth.obj",
        mesh_copy.stem + "_rem_quadrangulation_smooth.obj",
        mesh_copy.stem + "_quadrangulation.obj",
        mesh_copy.stem + "_rem_quadrangulation.obj",
    ]
    for name in names:
        path = mesh_copy.with_name(name)
        if path.is_file():
            return path
    return None


def main(argv: list[str] | None = None) -> None:
    argv = list(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(
        description=(
            "Optional QuadWild quad mesh from a triangle mesh and a cross field. "
            "The first arm of each face is copied unchanged. "
            f"Set {ENV_QUADWILD}."
        )
    )
    parser.add_argument("--tri", required=True, help="Input triangle OBJ")
    parser.add_argument("--cross", required=True, help="Input cross-field VTK (5 points per face)")
    parser.add_argument("--quad", required=True, help="Output quad OBJ")

    if _is_help(argv):
        parser.parse_args(argv)
        return

    quadwild = require_quadwild()
    args = parser.parse_args(argv)
    arms = load_first_arms(args.cross)
    face_count = len(obj_face_sizes(args.tri))
    _reject_arms(arms, face_count)

    quad_path = Path(args.quad)
    work_dir = quad_path.parent if str(quad_path.parent) not in ("", ".") else Path(".")
    work_dir.mkdir(parents=True, exist_ok=True)
    mesh_copy = work_dir / f"{quad_path.stem}_tri.obj"
    rosy_path = work_dir / f"{quad_path.stem}_tri.rosy"
    setup_path = work_dir / f"{quad_path.stem}_setup.txt"
    shutil.copyfile(args.tri, mesh_copy)
    rosy_path.write_text(rosy_text(arms), encoding="utf-8")
    setup_path.write_text(SETUP_TEXT, encoding="utf-8")

    # Argument "3" is the bimdf stop-after step (full quadrangulation).
    _run(
        [quadwild, mesh_copy.name, "3", setup_path.name, rosy_path.name],
        cwd=str(work_dir),
    )
    produced = _quadwild_output(mesh_copy)
    if produced is None:
        print("non_quad_face", file=sys.stderr)
        raise SystemExit(1)
    error = quad_face_error(str(produced))
    if error is not None:
        print(error, file=sys.stderr)
        raise SystemExit(1)
    if produced.resolve() != quad_path.resolve():
        shutil.copyfile(produced, quad_path)


if __name__ == "__main__":
    main()
