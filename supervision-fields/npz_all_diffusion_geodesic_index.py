import os
import numpy as np
import argparse
from tqdm.contrib.concurrent import process_map
import vtk_io
import data_root


def save_pack(task):
    fname, op_cache_dir, feat_dir, out_dir, is_train, geodesic_dir, index_dir = task
    op_cache_path = os.path.join(op_cache_dir, fname)
    feat_path = os.path.join(feat_dir, fname)
    out_path = os.path.join(out_dir, fname)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    feat_data = np.load(feat_path)
    op_cache_data = np.load(op_cache_path)

    all_data = {}
    all_data.update(op_cache_data)
    all_data.update(feat_data)
    if is_train:
        geodesic_path = os.path.join(
            geodesic_dir, fname.replace(".npz", ".vtk"))
        _, _, geodesic = vtk_io.read_vtk_with_attribute(geodesic_path)

        index_path = os.path.join(index_dir, fname.replace(".npz", ".vtk"))
        _, _, index = vtk_io.read_vtk_with_attribute(index_path)

        index_map = {
            -2: 0,
            -1: 0,
            0: 1,
            2: 2}
        index = np.vectorize(index_map.get)(index.astype(int))

        ftype = np.float32
        itype = np.int64
        all_data.update({
            "geodesic": geodesic.astype(ftype),
            "index": index.astype(itype),
        })

    np.savez_compressed(out_path, **all_data)


def main(argv=None):
    args = argparse.ArgumentParser(
        description="Pack op_cache, feat, geodesic, and index into training npz."
    )
    args.add_argument(
        "--base",
        type=str,
        default=None,
        help="Data root. If omitted, read SINGLEARN_DATA_ROOT",
    )
    args.add_argument("--n", type=int, default=12)
    args.add_argument("--train", type=int, default=1)
    args = args.parse_args(argv)

    feature_types = ["hks"]
    feat_hash = "_".join(feature_types)

    base_dir = data_root.resolve_path(args.base, "--base", None)
    data_root.require_dir(base_dir, "--base")

    is_train = args.train
    op_cache_rel = "op_cache"
    feat_rel = "feat"
    geodesic_rel = "geodesic"
    index_rel = "index"

    missing = []
    if not os.path.isdir(os.path.join(base_dir, op_cache_rel)):
        missing.append(op_cache_rel)
    if not os.path.isdir(os.path.join(base_dir, feat_rel)):
        missing.append(feat_rel)
    if is_train:
        if not os.path.isdir(os.path.join(base_dir, geodesic_rel)):
            missing.append(geodesic_rel)
        if not os.path.isdir(os.path.join(base_dir, index_rel)):
            missing.append(index_rel)
    if missing:
        data_root.fail("Missing required subdirectory: " + ", ".join(missing))

    op_cache_dir = os.path.join(base_dir, op_cache_rel)
    feat_dir = os.path.join(base_dir, feat_rel, feat_hash)
    if not os.path.isdir(feat_dir):
        data_root.fail(f"Missing required subdirectory: {feat_rel}")

    geodesic_dir = os.path.join(base_dir, geodesic_rel) if is_train else None
    index_dir = os.path.join(base_dir, index_rel) if is_train else None

    out_dir = os.path.join(
        base_dir, "pack", "geodesic_index_diffusion", feat_hash, "train")

    fnames_list = sorted(os.listdir(op_cache_dir))
    tasks = [
        (fname, op_cache_dir, feat_dir, out_dir, is_train, geodesic_dir, index_dir)
        for fname in fnames_list
    ]
    process_map(save_pack, tasks, max_workers=args.n, chunksize=1)


if __name__ == "__main__":
    main()
