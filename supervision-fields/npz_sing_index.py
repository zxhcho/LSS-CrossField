import igl
import os
import numpy as np
import argparse
import vtk_io
import data_root

from tqdm.contrib.concurrent import process_map
from sklearn.neighbors import KDTree


def over_sample_index_k_ring(tri_path, sing_path, index_path, k, files="vtk"):
    verts, faces = igl.read_triangle_mesh(tri_path)
    sing_v, _, sing_id = vtk_io.read_vtk_with_attribute(sing_path)

    nv = verts.shape[0]
    index = np.zeros(nv)

    tree = KDTree(verts)
    neightbors = tree.query(sing_v, k, return_distance=False)
    for i in range(len(sing_id)):
        index[neightbors[i]] = sing_id[i]

    if files == "vtk":
        vtk_io.write_vtk_with_attribute(index_path, verts, faces, index)
    elif files == "npz":
        np.savez_compressed(index_path, index=index)

    return index


def over_sample_index_voronoi(tri_path, sing_path, index_path, files="vtk"):
    verts, faces = igl.read_triangle_mesh(tri_path)
    sing_v, _, sing_id = vtk_io.read_vtk_with_attribute(sing_path)

    nv = verts.shape[0]
    index = np.zeros(nv)

    tree = KDTree(sing_v)
    nearest = tree.query(verts, 1, return_distance=False).flatten()
    index = sing_id[nearest]

    if files == "vtk":
        vtk_io.write_vtk_with_attribute(index_path, verts, faces, index)
    elif files == "npz":
        np.savez_compressed(index_path, index=index)

    return index


def save_index(task):
    fname, tri_dir, sing_dir, index_dir, files, k, algorithm = task
    tri_path = os.path.join(tri_dir, fname)
    sing_path = os.path.join(sing_dir, fname.replace(".obj", ".vtk"))
    index_path = os.path.join(index_dir, fname.replace(".obj", f".{files}"))
    os.makedirs(os.path.dirname(index_path), exist_ok=True)
    if algorithm == "over_sample_index_voronoi":
        over_sample_index_voronoi(tri_path, sing_path, index_path, files)
    else:
        over_sample_index_k_ring(tri_path, sing_path, index_path, k, files)


def main(argv=None):
    args = argparse.ArgumentParser(
        description="Assign each singularity's integer index to the nearest k mesh vertices."
    )
    args.add_argument("--tri", type=str, help="Triangle OBJ directory")
    args.add_argument("--sing", type=str, help="Singularity VTK directory")
    args.add_argument("--index", type=str, help="Index-field output directory")
    args.add_argument("--n", type=int, default=12)
    args.add_argument("--k", type=int, default=1)
    args.add_argument("--files", type=str, default="vtk", choices=["vtk", "npz"])
    args.add_argument(
        "--algorithm",
        type=str,
        default="over_sample_index_k_ring",
        choices=["over_sample_index_k_ring", "over_sample_index_voronoi"],
    )
    args = args.parse_args(argv)

    k = args.k
    files = args.files
    algorithm = args.algorithm
    tri_dir = data_root.resolve_path(args.tri, "--tri", "tri")
    sing_dir = data_root.resolve_path(args.sing, "--sing", "sing")
    index_dir = data_root.resolve_path(args.index, "--index", "index")

    data_root.require_dir(tri_dir, "--tri")
    data_root.require_dir(sing_dir, "--sing")
    os.makedirs(index_dir, exist_ok=True)

    seq_list = sorted(os.listdir(tri_dir))
    tasks = [
        (fname, tri_dir, sing_dir, index_dir, files, k, algorithm)
        for fname in seq_list
    ]
    process_map(save_index, tasks, max_workers=args.n, chunksize=1)


if __name__ == "__main__":
    main()
