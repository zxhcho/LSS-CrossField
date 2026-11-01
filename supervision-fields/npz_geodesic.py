import igl
import os
import numpy as np
import argparse
import vtk_io
import data_root

from tqdm.contrib.concurrent import process_map


def calc_distance_heat(verts, faces, landmark_v):
    landmark_v = np.asarray(landmark_v, dtype=float).reshape(-1, 3)
    _, feat_f, _ = igl.signed_distance(landmark_v, verts, faces)
    feat_f = np.atleast_1d(np.asarray(feat_f, dtype=int))
    sourve_v_idx = np.unique(faces[feat_f].reshape(-1))
    ave_len = igl.avg_edge_length(verts, faces)

    geodesic = igl.heat_geodesic(verts, faces, ave_len, sourve_v_idx)
    return geodesic


def calc_distance_exact(verts, faces, landmark_v):
    landmark_v = np.asarray(landmark_v, dtype=float).reshape(-1, 3)
    _, feat_f, _ = igl.signed_distance(landmark_v, verts, faces)
    feat_f = np.atleast_1d(np.asarray(feat_f, dtype=int))
    sourve_v_idx = np.unique(faces[feat_f].reshape(-1))
    vt = np.arange(verts.shape[0])

    geodesic = igl.exact_geodesic(verts, faces, sourve_v_idx, vt)

    return geodesic


def save_geodesic(task):
    fname, tri_dir, sing_dir, npz_dir, files, method = task
    tri_path = os.path.join(tri_dir, fname)
    sing_path = os.path.join(sing_dir, fname.replace(".obj", ".vtk"))
    npz_path = os.path.join(npz_dir, fname.replace(".obj", f".{files}"))
    os.makedirs(os.path.dirname(npz_path), exist_ok=True)

    verts, faces = igl.read_triangle_mesh(tri_path)
    singularity, _, _ = vtk_io.read_vtk_with_attribute(sing_path)

    if method == "heat":
        distance = calc_distance_heat(verts, faces, singularity)
    elif method == "exact":
        distance = calc_distance_exact(verts, faces, singularity)
    else:
        raise ValueError(f"Unknown --method {method}")

    if files == "vtk":
        vtk_io.write_vtk_with_attribute(npz_path, verts, faces, distance)
    elif files == "npz":
        np.savez_compressed(npz_path, geodesic=distance)


def main(argv=None):
    args = argparse.ArgumentParser(
        description="Geodesic distance to singularities on gear triangle meshes."
    )
    args.add_argument("--tri", type=str, help="Triangle OBJ directory")
    args.add_argument("--sing", type=str, help="Singularity VTK directory")
    args.add_argument("--geodesic", type=str, help="Geodesic-field output directory")
    args.add_argument("--n", type=int, default=12)
    args.add_argument("--files", type=str, default="vtk", choices=["vtk", "npz"])
    args.add_argument("--method", type=str, default="exact", choices=["exact", "heat"])
    args = args.parse_args(argv)

    files = args.files
    method = args.method
    tri_dir = data_root.resolve_path(args.tri, "--tri", "tri")
    sing_dir = data_root.resolve_path(args.sing, "--sing", "sing")
    npz_dir = data_root.resolve_path(args.geodesic, "--geodesic", "geodesic")

    data_root.require_dir(tri_dir, "--tri")
    data_root.require_dir(sing_dir, "--sing")
    os.makedirs(npz_dir, exist_ok=True)

    seq_list = sorted(os.listdir(tri_dir))
    tasks = [
        (fname, tri_dir, sing_dir, npz_dir, files, method)
        for fname in seq_list
    ]
    process_map(save_geodesic, tasks, max_workers=args.n, chunksize=1)


if __name__ == "__main__":
    main()
