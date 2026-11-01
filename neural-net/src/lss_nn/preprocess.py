# SPDX-License-Identifier: MIT
"""Build op_cache and 16-dimensional HKS from mesh npz for supervision-fields packing."""
import argparse
import os

from tqdm.contrib.concurrent import process_map

from lss_nn.data_root import require_data_root
from lss_nn.diffusion_net import compute_hks_autoscale
from lss_nn.operators import (
    compute_op_cache,
    load_op_cache,
    save_feature_cache,
    save_op_cache,
)


def _one(task):
    mesh_path, op_cache_path, feat_path, k_eig, hks_count = task
    if os.path.exists(op_cache_path):
        data = load_op_cache(op_cache_path, load_feat=False)
    else:
        data = compute_op_cache(mesh_path, k_eig=k_eig)
        save_op_cache(op_cache_path, data)
    if os.path.exists(feat_path):
        return
    feature = compute_hks_autoscale(
        data["evals"], data["evecs"], count=hks_count)
    save_feature_cache(feat_path, feature)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Write op_cache and feat/hks (16-dimensional HKS) from mesh npz."
    )
    parser.add_argument("--config", type=str, default="", help="Unused. Kept so the CLI shape matches lss-nn")
    parser.add_argument(
        "--data-root",
        type=str,
        default=None,
        help="Data root. If omitted, read SINGLEARN_DATA_ROOT",
    )
    parser.add_argument("--n", type=int, default=1)
    parser.add_argument("--k-eig", type=int, default=128)
    parser.add_argument("--hks", type=int, default=16)
    args = parser.parse_args(argv)

    root = require_data_root(args.data_root, args.config)
    mesh_dir = os.path.join(root, "mesh")
    if not os.path.isdir(mesh_dir):
        from lss_nn.data_root import fail
        fail(f"Missing directory mesh: {mesh_dir}")

    names = sorted(n for n in os.listdir(mesh_dir) if n.endswith(".npz"))
    if not names:
        from lss_nn.data_root import fail
        fail(f"No .npz in mesh directory: {mesh_dir}")

    tasks = []
    for name in names:
        mesh_path = os.path.join(mesh_dir, name)
        op_cache_path = os.path.join(root, "op_cache", name)
        feat_path = os.path.join(root, "feat", "hks", name)
        tasks.append((mesh_path, op_cache_path, feat_path, args.k_eig, args.hks))

    process_map(_one, tasks, max_workers=args.n, chunksize=1)


if __name__ == "__main__":
    main()
