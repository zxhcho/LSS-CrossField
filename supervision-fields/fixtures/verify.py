#!/usr/bin/env python3
"""Fixture check: geodesic local minima, and VTK index arrays match npz."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import igl
import numpy as np
from sklearn.neighbors import KDTree

FIXTURE_DIR = Path(__file__).resolve().parent
PKG_DIR = FIXTURE_DIR.parent


def one_ring(faces, nv):
    adj = [set() for _ in range(nv)]
    for f in faces:
        a, b, c = int(f[0]), int(f[1]), int(f[2])
        adj[a].update((b, c))
        adj[b].update((a, c))
        adj[c].update((a, b))
    return adj


def run(cmd, env=None, cwd=None):
    merged = os.environ.copy()
    if env:
        merged.update(env)
    merged.pop("SINGLEARN_DATA_ROOT", None)
    print("+", " ".join(cmd))
    proc = subprocess.run(
        cmd, cwd=cwd, env=merged, capture_output=True, text=True
    )
    if proc.returncode != 0:
        sys.stderr.write(proc.stdout)
        sys.stderr.write(proc.stderr)
        raise SystemExit(proc.returncode)
    return proc


def main():
    sys.path.insert(0, str(PKG_DIR))
    import vtk_io

    tri_dir = FIXTURE_DIR / "tri"
    sing_dir = FIXTURE_DIR / "sing"
    obj_path = tri_dir / "fixture.obj"
    sing_path = sing_dir / "fixture.vtk"

    verts, faces = igl.read_triangle_mesh(str(obj_path))
    sing_v, _, sing_id = vtk_io.read_vtk_with_attribute(str(sing_path))

    with tempfile.TemporaryDirectory(prefix="lss-sf-") as tmp:
        tmp = Path(tmp)
        geo_dir = tmp / "geodesic"
        idx_vtk_dir = tmp / "index_vtk"
        idx_npz_dir = tmp / "index_npz"

        py = sys.executable
        run(
            [
                py, str(PKG_DIR / "npz_geodesic.py"),
                "--tri", str(tri_dir),
                "--sing", str(sing_dir),
                "--geodesic", str(geo_dir),
                "--n", "1",
            ],
            cwd=str(PKG_DIR),
        )
        run(
            [
                py, str(PKG_DIR / "npz_sing_index.py"),
                "--tri", str(tri_dir),
                "--sing", str(sing_dir),
                "--index", str(idx_vtk_dir),
                "--k", "1",
                "--n", "1",
            ],
            cwd=str(PKG_DIR),
        )
        run(
            [
                py, str(PKG_DIR / "npz_sing_index.py"),
                "--tri", str(tri_dir),
                "--sing", str(sing_dir),
                "--index", str(idx_npz_dir),
                "--k", "1",
                "--files", "npz",
                "--n", "1",
            ],
            cwd=str(PKG_DIR),
        )

        _, _, geodesic = vtk_io.read_vtk_with_attribute(str(geo_dir / "fixture.vtk"))
        _, _, index_vtk = vtk_io.read_vtk_with_attribute(str(idx_vtk_dir / "fixture.vtk"))
        index_npz = np.load(idx_npz_dir / "fixture.npz")["index"]

        adj = one_ring(faces, verts.shape[0])
        tree = KDTree(verts)
        nearest = tree.query(sing_v, 1, return_distance=False).reshape(-1)
        for si, vi in enumerate(nearest):
            ring = [vi] + sorted(adj[int(vi)])
            ring_vals = geodesic[np.array(ring, dtype=int)]
            if geodesic[int(vi)] > ring_vals.min() + 1e-12:
                raise SystemExit(
                    f"Singularity {si} nearest vertex {vi} is not a 1-ring geodesic minimum: "
                    f"val={geodesic[int(vi)]} ring={ring_vals}"
                )
            print(
                f"minima ok: singularity {si} -> vertex {vi} "
                f"val={geodesic[int(vi)]} ring_min={ring_vals.min()}"
            )

        if not np.array_equal(index_vtk, index_npz):
            raise SystemExit("VTK and npz index arrays differ")
        print("index vtk/npz ok", index_vtk)

    print("fixture verification passed")


if __name__ == "__main__":
    main()
