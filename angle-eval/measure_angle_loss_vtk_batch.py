import argparse
import os
import sys
import numpy as np
from tqdm.contrib.concurrent import process_map
from multiprocessing import Array

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

from measure_angle_loss_vtk import angle_loss


def merge_mean(x_size, x_mean, y_size, y_mean):
    return (x_size * x_mean + y_size * y_mean) / (x_size + y_size)


def merge_std(x_size, x_mean, x_var, y_size, y_mean, y_var):
    return (x_size * (x_var + (x_mean ** 2)) + y_size * (y_var + (y_mean ** 2))) / (x_size + y_size) - (((x_size * x_mean + y_size * y_mean) / (x_size + y_size)) ** 2)


pred_dir = None
gt_dir = None
mesh_dir = None
error_dir = None
seq_list = None
mean_list = None


def loss(i):
    fname = seq_list[i]
    pred_path = os.path.join(pred_dir, fname)
    error_path = os.path.join(error_dir, fname)
    gt_path = os.path.join(gt_dir, fname)
    mesh_path = os.path.join(mesh_dir, fname.replace(".vtk", ".npz"))
    os.makedirs(os.path.dirname(error_path), exist_ok=True)

    mean = angle_loss(gt_path, pred_path, mesh_path, error_path)
    mean_list[i] = mean


def main(argv=None):
    global pred_dir, gt_dir, mesh_dir, error_dir, seq_list, mean_list

    parser = argparse.ArgumentParser(
        description="Batch area-weighted mean angle error; output directory is pred directory plus _error.")
    parser.add_argument("--gt", type=str, required=True,
                        help="Directory of ground-truth cross-field VTK files.")
    parser.add_argument("--pred", type=str, required=True,
                        help="Directory of predicted cross-field VTK files.")
    parser.add_argument("--mesh", type=str, required=True,
                        help="Directory of triangle mesh npz files (same basename, .vtk -> .npz).")
    parser.add_argument("--n", type=int, default=12, help="number of threads")
    args = parser.parse_args(argv)

    pred_dir = args.pred
    gt_dir = args.gt
    mesh_dir = args.mesh
    error_dir = pred_dir + "_error"

    seq_list = sorted(os.listdir(pred_dir))

    mean_list = Array('f', [0.0] * len(seq_list), lock=False)

    process_map(loss, range(len(seq_list)),
                max_workers=args.n, chunksize=1)

    print("Mean: ", np.mean(mean_list))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
