"""Synthesize a 2-triangle mesh and 5-point-per-face cross-field VTK fixtures."""
import os
import sys

import numpy as np

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_PKG_DIR = os.path.dirname(_SCRIPT_DIR)
if _PKG_DIR not in sys.path:
    sys.path.insert(0, _PKG_DIR)

import vtk_io


def write_ff_vtk(path, bc, u, v):
    verts = []
    faces = []
    for i in range(bc.shape[0]):
        verts.append(bc[i, :])
        verts.append(bc[i, :] + u[i, :])
        verts.append(bc[i, :] + v[i, :])
        verts.append(bc[i, :] - u[i, :])
        verts.append(bc[i, :] - v[i, :])
        faces.append([5 * i, 5 * i + 1])
        faces.append([5 * i, 5 * i + 2])
        faces.append([5 * i, 5 * i + 3])
        faces.append([5 * i, 5 * i + 4])
    vtk_io.write_vtk(path, np.array(verts), np.array(faces))


def main():
    out_dir = _SCRIPT_DIR
    batch_gt = os.path.join(out_dir, "batch", "gt")
    batch_pred = os.path.join(out_dir, "batch", "pred")
    batch_mesh = os.path.join(out_dir, "batch", "mesh")
    os.makedirs(batch_gt, exist_ok=True)
    os.makedirs(batch_pred, exist_ok=True)
    os.makedirs(batch_mesh, exist_ok=True)

    verts = np.array(
        [
            [0.0, 0.0, 0.0],
            [1.0, 0.0, 0.0],
            [1.0, 1.0, 0.0],
            [0.0, 1.0, 0.0],
        ],
        dtype=np.float64,
    )
    faces = np.array(
        [
            [0, 1, 2],
            [0, 2, 3],
        ],
        dtype=np.int64,
    )
    np.savez(os.path.join(out_dir, "mesh.npz"), verts=verts, faces=faces)
    np.savez(os.path.join(batch_mesh, "sample.npz"), verts=verts, faces=faces)

    bc = (verts[faces[:, 0]] + verts[faces[:, 1]] + verts[faces[:, 2]]) / 3.0
    nf = faces.shape[0]
    arm = 0.1
    u_gt = np.tile(np.array([arm, 0.0, 0.0]), (nf, 1))
    v_gt = np.tile(np.array([0.0, arm, 0.0]), (nf, 1))
    s = arm / np.sqrt(2.0)
    u_pred = np.tile(np.array([s, s, 0.0]), (nf, 1))
    v_pred = np.tile(np.array([-s, s, 0.0]), (nf, 1))

    gt_path = os.path.join(out_dir, "gt.vtk")
    pred_path = os.path.join(out_dir, "pred.vtk")
    write_ff_vtk(gt_path, bc, u_gt, v_gt)
    write_ff_vtk(pred_path, bc, u_pred, v_pred)
    write_ff_vtk(os.path.join(batch_gt, "sample.vtk"), bc, u_gt, v_gt)
    write_ff_vtk(os.path.join(batch_pred, "sample.vtk"), bc, u_pred, v_pred)
    print(gt_path)
    print(pred_path)


if __name__ == "__main__":
    main()
