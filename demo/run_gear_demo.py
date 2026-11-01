#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Run gear inference through angle error. Intermediate files go to demo/out."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OUT = REPO / "demo" / "out"
OBJ_DIR_NAME = "step_vtk_0.002_0.02_patch_4"
ENV_MORSE = "SINGLEARN_BIN_MORSE"
ENV_TC = "SINGLEARN_BIN_TC"
ENV_ALIGN = "SINGLEARN_BIN_ALIGN"
ENV_QUADWILD = "SINGLEARN_BIN_QUADWILD"


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Gear demo: pack, infer, Morse, trivial connection, angle error."
    )
    parser.add_argument("--evaluate", required=True, help="Directory with cross_align, op_cache, and feat")
    parser.add_argument("--weights", required=True, help="SingularityIndexNet weights, .pth or .pt")
    parser.add_argument("--out", type=str, default=None, help="Output directory. Default: demo/out")
    parser.add_argument("--obj-dir", type=str, default=None, help="Triangle OBJ directory")
    parser.add_argument("--cross-align", type=str, default=None, help="Ground-truth aligned cross-field VTK directory")
    parser.add_argument("--op-cache", type=str, default=None, help="op_cache npz directory")
    parser.add_argument("--feat", type=str, default=None, help="Feature directory containing hks/")
    parser.add_argument("--mesh-npz", type=str, default=None, help="Mesh npz directory with verts and faces")
    parser.add_argument(
        "--smooth",
        type=float,
        default=1e-3,
        help="Morse persistence. Default: 1e-3",
    )
    parser.add_argument(
        "--quad",
        action="store_true",
        help="After the angle table, write quad.obj in each sample directory. Requires SINGLEARN_BIN_QUADWILD.",
    )
    return parser.parse_args(argv)


def write_gap(step: str, missing: str, decision: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    text = (
        f"Stopped at: {step}\n"
        f"Missing: {missing}\n"
        f"Next: {decision}\n"
    )
    (OUT / "GAPS.md").write_text(text, encoding="utf-8")
    print(text, file=sys.stderr)


def child_env() -> dict:
    env = os.environ.copy()
    src = str(REPO / "neural-net" / "src")
    prev = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = src if not prev else src + os.pathsep + prev
    return env


def run_step(step: str, cmd: list[str], env: dict) -> subprocess.CompletedProcess:
    print("RUN " + " ".join(cmd), flush=True)
    proc = subprocess.run(cmd, env=env, text=True, capture_output=True)
    if proc.stdout:
        print(proc.stdout, end="" if proc.stdout.endswith("\n") else "\n")
    if proc.returncode != 0:
        tail = (proc.stderr or proc.stdout or "")[-4000:]
        write_gap(
            step,
            f"exit {proc.returncode}: {' '.join(cmd)}\n{tail}",
            "Read the stderr above, then supply the missing binary, dependency, or input and rerun.",
        )
        raise SystemExit(1)
    if proc.stderr:
        print(proc.stderr, file=sys.stderr, end="" if proc.stderr.endswith("\n") else "\n")
    return proc


def resolved_inputs(args, evaluate: Path):
    return {
        "obj": Path(args.obj_dir).resolve() if args.obj_dir else evaluate / OBJ_DIR_NAME,
        "cross_align": Path(args.cross_align).resolve() if args.cross_align else evaluate / "cross_align",
        "op_cache": Path(args.op_cache).resolve() if args.op_cache else evaluate / "npz" / "op_cache",
        "feat": Path(args.feat).resolve() if args.feat else evaluate / "npz" / "feat",
        "mesh_npz": Path(args.mesh_npz).resolve() if args.mesh_npz else evaluate / "npz" / "mesh",
    }


def require_preflight(evaluate: Path, weights: Path, inputs: dict) -> list[str]:
    checks = [
        ("OBJ directory", inputs["obj"]),
        ("cross_align", inputs["cross_align"]),
        ("op_cache", inputs["op_cache"]),
        ("feat/hks", inputs["feat"] / "hks"),
        ("mesh npz", inputs["mesh_npz"]),
    ]
    missing = []
    for label, path in checks:
        if not path.is_dir():
            missing.append(f"{label}: {path}")
    obj_dir = inputs["obj"]
    stems = []
    if obj_dir.is_dir():
        stems = sorted(p.stem for p in obj_dir.glob("*.obj"))
        if not stems:
            missing.append(f"OBJ directory has no .obj: {obj_dir}")
        else:
            absent = [
                stem for stem in stems
                if not (inputs["cross_align"] / f"{stem}.vtk").is_file()
                or not (inputs["mesh_npz"] / f"{stem}.npz").is_file()
                or not (inputs["op_cache"] / f"{stem}.npz").is_file()
            ]
            if absent:
                missing.append("Missing ground-truth cross field, mesh npz, or op_cache: " + ", ".join(absent[:8]))
    for env_name in (ENV_MORSE, ENV_TC, ENV_ALIGN):
        raw = os.environ.get(env_name, "").strip()
        if not raw or not os.path.isfile(raw):
            missing.append(env_name)
    if not weights.is_file():
        missing.append(f"Weights file not found: {weights}")
    if missing:
        write_gap(
            "preflight",
            "\n".join(missing),
            "Provide the listed directories or the files named by the environment variables, then rerun.",
        )
        raise SystemExit(1)
    return stems


def load_network(weights: Path):
    import scipy.sparse.linalg  # noqa: F401  import before torch; DiffusionNet requires this order
    import torch
    from lss_nn.cli import load_config
    from lss_nn.singularity_net import SingularityIndexNet

    config = load_config(str(REPO / "neural-net" / "configs" / "gear.yaml"))
    model = SingularityIndexNet(config)
    state = torch.load(weights, map_location="cpu")
    if isinstance(state, dict) and "model_state_dict" in state:
        state = state["model_state_dict"]
    model.load_state_dict(state)
    return model


def require_weights(weights: Path) -> None:
    src = str(REPO / "neural-net" / "src")
    if src not in sys.path:
        sys.path.insert(0, src)
    try:
        load_network(weights)
    except ImportError as exc:
        write_gap(
            "weights",
            "Could not import the network: " + str(exc),
            "Install torch, potpourri3d, and robust_laplacian in this Python, then rerun.",
        )
        raise SystemExit(1) from exc
    except Exception as exc:
        write_gap(
            "weights",
            "Weights do not match the current network\n" + str(exc),
            "Use weights that match neural-net/configs/gear.yaml (8 blocks, width 128).",
        )
        raise SystemExit(1) from exc


def ensure_link(link: Path, target: Path) -> None:
    if link.is_symlink() or link.exists():
        if link.is_symlink() and link.resolve() == target.resolve():
            return
        raise SystemExit(
            f"Path exists and is not a symlink to the target: {link}"
        )
    link.symlink_to(target, target_is_directory=True)


def pack(inputs: dict, env: dict) -> Path:
    pack_src = OUT / "pack_src"
    pack_src.mkdir(parents=True, exist_ok=True)
    ensure_link(pack_src / "op_cache", inputs["op_cache"])
    ensure_link(pack_src / "feat", inputs["feat"])
    script = REPO / "supervision-fields" / "npz_all_diffusion_geodesic_index.py"
    run_step(
        "pack",
        [sys.executable, str(script), "--base", str(pack_src), "--train", "0"],
        env,
    )
    train_dir = pack_src / "pack" / "geodesic_index_diffusion" / "hks" / "train"
    if not any(train_dir.glob("*.npz")):
        write_gap("pack", f"No npz in {train_dir}", "Check that op_cache and feat/hks use the same sample names.")
        raise SystemExit(1)
    return train_dir


def infer(train_dir: Path, weights: Path, env: dict) -> None:
    infer_dir = OUT / "stages" / "infer"
    infer_dir.mkdir(parents=True, exist_ok=True)
    exe = shutil.which("lss-nn")
    cmd = [exe] if exe else [sys.executable, "-m", "lss_nn.cli"]
    cmd += [
        "--config", str(REPO / "neural-net" / "configs" / "gear.yaml"),
        "--mode", "infer",
        "--data-root", str(train_dir),
        "--weights", str(weights),
        "--out", str(infer_dir),
    ]
    run_step("infer", cmd, env)


def _raw_index_to_class_ids(index):
    import numpy as np

    values = np.asarray(index).reshape(-1)
    unique = {int(v) for v in np.unique(values)}
    if unique <= {0, 1, 2}:
        return np.asarray(index)
    raw_to_class = {-2: 0, -1: 0, 0: 1, 1: 1, 2: 2}
    mapped = np.empty(values.shape, dtype=np.int64)
    for i, value in enumerate(values):
        key = int(value)
        if key not in raw_to_class:
            raise ValueError(f"Cannot map index value {key} to a class id")
        mapped[i] = raw_to_class[key]
    return mapped.reshape(np.asarray(index).shape)


def copy_fields(stems: list[str]) -> None:
    infer_dir = OUT / "stages" / "infer"
    geo_dir = OUT / "stages" / "geodesic"
    idx_dir = OUT / "stages" / "index"
    geo_dir.mkdir(parents=True, exist_ok=True)
    idx_dir.mkdir(parents=True, exist_ok=True)
    missing = []
    for stem in stems:
        geo = infer_dir / f"{stem}_geodesic.vtk"
        idx = infer_dir / f"{stem}_index.vtk"
        if not geo.is_file() or not idx.is_file():
            missing.append(stem)
            continue
        shutil.copy2(geo, geo_dir / f"{stem}.vtk")
        _write_class_id_index(idx, idx_dir / f"{stem}.vtk")
    if missing:
        write_gap(
            "infer",
            "Missing geodesic or index field: " + ", ".join(missing),
            "Check that inference finished and that sample names match the OBJ stems.",
        )
        raise SystemExit(1)


def morse(env: dict, smooth: float) -> None:
    minima = OUT / "stages" / "minima"
    sing = OUT / "stages" / "sing"
    run_step(
        "Morse",
        [
            sys.executable,
            str(REPO / "morse" / "cross_singularity_min.py"),
            "--curl", str(OUT / "stages" / "geodesic"),
            "--sing", str(minima),
            "--smooth", str(smooth),
        ],
        env,
    )
    run_step(
        "index assignment",
        [
            sys.executable,
            str(REPO / "morse" / "cross_singularity_index.py"),
            "--sing", str(minima),
            "--index", str(OUT / "stages" / "index"),
            "--out", str(sing),
        ],
        env,
    )


def _write_class_id_index(src: Path, dst: Path) -> None:
    io_dir = str(REPO / "supervision-fields")
    if io_dir not in sys.path:
        sys.path.insert(0, io_dir)
    import vtk_io

    verts, faces, index = vtk_io.read_vtk_with_attribute(str(src))
    vtk_io.write_vtk_with_attribute(
        str(dst), verts, faces, _raw_index_to_class_ids(index), "index")


def trivial_connection(inputs: dict, stems: list[str], env: dict) -> None:
    cross = OUT / "stages" / "cross"
    run_step(
        "trivial connection",
        [
            sys.executable,
            str(REPO / "trivial-connection" / "scripts" / "cross_from_singularity_multi_boundary.py"),
            "--mesh", str(inputs["obj"]),
            "--sing", str(OUT / "stages" / "sing"),
            "--cross", str(cross),
        ],
        env,
    )
    align = Path(str(cross) + "_align")
    missing = [stem for stem in stems if not (align / f"{stem}.vtk").is_file()]
    if missing:
        write_gap(
            "trivial connection",
            "Missing aligned cross field: " + ", ".join(missing),
            "Read the trivial-connection stderr. Boundary meshes skip the Poincaré–Hopf check; a closed mesh with an illegal index set fails.",
        )
        raise SystemExit(1)


def angle_and_publish(inputs: dict, stems: list[str], env: dict) -> None:
    align = OUT / "stages" / "cross_align"
    lines = []
    script = REPO / "angle-eval" / "measure_angle_loss_vtk.py"
    for stem in stems:
        sample = OUT / stem
        sample.mkdir(parents=True, exist_ok=True)
        shutil.copy2(OUT / "stages" / "geodesic" / f"{stem}.vtk", sample / "geodesic.vtk")
        shutil.copy2(OUT / "stages" / "infer" / f"{stem}_index.vtk", sample / "index.vtk")
        shutil.copy2(OUT / "stages" / "sing" / f"{stem}.vtk", sample / "singularity.vtk")
        shutil.copy2(OUT / "stages" / "cross" / f"{stem}.vtk", sample / "cross.vtk")
        shutil.copy2(align / f"{stem}.vtk", sample / "cross_align.vtk")
        proc = run_step(
            "angle error",
            [
                sys.executable, str(script),
                "--gt", str(inputs["cross_align"] / f"{stem}.vtk"),
                "--pred", str(align / f"{stem}.vtk"),
                "--mesh", str(inputs["mesh_npz"] / f"{stem}.npz"),
                "--error", str(sample / "angle"),
            ],
            env,
        )
        mean_text = proc.stdout.strip().splitlines()[-1].strip()
        lines.append(f"{stem} {mean_text}")
        (OUT / "angles.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        if not any(sample.glob("angle_*.vtk")):
            write_gap("angle error", f"{stem} did not write an angle-error VTK", "Check angle-eval stdout and the mesh npz.")
            raise SystemExit(1)


def write_quads(stems: list[str], env: dict) -> None:
    raw = env.get(ENV_QUADWILD, "").strip()
    if not raw or not os.path.isfile(raw):
        write_gap(
            "quad",
            ENV_QUADWILD,
            "Point SINGLEARN_BIN_QUADWILD at the quadwild executable, then rerun with --quad.",
        )
        raise SystemExit(1)
    demo_dir = str(Path(__file__).resolve().parent)
    if demo_dir not in sys.path:
        sys.path.insert(0, demo_dir)
    from quad_from_fields import write_quad

    for stem in stems:
        sample = OUT / stem
        print(f"QUAD {sample / 'quad.obj'}", flush=True)
        try:
            write_quad(sample, sample / "quad.obj")
        except SystemExit as exc:
            write_gap(
                "quad",
                f"{stem} exit {exc.code}",
                "Check geodesic.vtk, cross_align.vtk, and the QuadWild stderr above.",
            )
            raise SystemExit(1) from exc


def main(argv=None) -> int:
    global OUT
    args = parse_args(argv)
    if args.out:
        OUT = Path(args.out).resolve()
    evaluate = Path(args.evaluate).resolve()
    weights = Path(args.weights).resolve()
    inputs = resolved_inputs(args, evaluate)
    stems = require_preflight(evaluate, weights, inputs)
    gap = OUT / "GAPS.md"
    if gap.is_file():
        gap.unlink()
    require_weights(weights)
    env = child_env()
    train_dir = pack(inputs, env)
    infer(train_dir, weights, env)
    copy_fields(stems)
    morse(env, args.smooth)
    trivial_connection(inputs, stems, env)
    angle_and_publish(inputs, stems, env)
    if args.quad:
        write_quads(stems, env)
    print(f"Finished {len(stems)} samples. Summary: {OUT / 'angles.txt'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
