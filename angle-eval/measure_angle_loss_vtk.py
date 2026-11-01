import argparse
import numpy as np
import igl
import vtk_io


def separate_ff(verts, k=5):
    bc = verts[::k, :]
    ff0 = verts[1::k, :] - bc
    ff1 = verts[2::k, :] - bc
    return ff0, ff1


def angle_diff(ff0, ff1):
    dot = np.sum(ff0 * ff1, axis=-1) / \
        (np.linalg.norm(ff0, axis=-1) * np.linalg.norm(ff1, axis=-1))
    dot = np.clip(dot, -1, 1)
    angle = np.arccos(dot)
    angle = np.minimum(angle, np.pi - angle) / np.pi
    return angle


def angle_loss(gt, pred, mesh, error):
    mesh_data = np.load(mesh)
    verts = mesh_data["verts"]
    faces = mesh_data["faces"]

    nv = verts.shape[0]
    nf = faces.shape[0]

    gt_v, gt_f = vtk_io.read_vtk(gt)
    pred_v, pred_f = vtk_io.read_vtk(pred)

    gt_0, gt_1 = separate_ff(gt_v, 5)
    pred_0, pred_1 = separate_ff(pred_v, 5)

    diff_0 = (angle_diff(gt_0, pred_0) + angle_diff(gt_1, pred_1))/2
    diff_1 = (angle_diff(gt_0, pred_1) + angle_diff(gt_1, pred_0))/2
    diff = np.minimum(diff_0, diff_1)

    n_ff = len(diff)
    if n_ff == nf:
        face_area = igl.doublearea(verts, faces) / 2
        weights = face_area / np.sum(face_area)
    elif n_ff == nv:
        voronoi_area = igl.massmatrix(verts, faces).diagonal()
        weights = voronoi_area / np.sum(voronoi_area)

    mean = np.sum(diff*weights) * 180
    vtk_io.write_vtk_with_attribute(
        f"{error}_{mean:.4f}.vtk", verts, faces, diff.flatten()*180, "angle_error")

    return mean


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Area-weighted mean angle error (degrees) between GT and predicted cross fields.")
    parser.add_argument("--gt", type=str, required=True,
                        help="Ground-truth cross-field VTK (5 points per face).")
    parser.add_argument("--pred", type=str, required=True,
                        help="Predicted cross-field VTK (5 points per face).")
    parser.add_argument("--mesh", type=str, required=True,
                        help="Triangle mesh npz with fields verts and faces.")
    parser.add_argument("--error", type=str, required=True,
                        help="Output path prefix; writes {prefix}_{mean:.4f}.vtk.")
    args = parser.parse_args(argv)
    mean = angle_loss(args.gt, args.pred, args.mesh, args.error)
    print(mean)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
