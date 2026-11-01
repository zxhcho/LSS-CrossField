import os
import argparse
import time

import cadquery as cq
import numpy as np

from tqdm.contrib.concurrent import process_map

from lss_gear.compound import create_ring_gear
from lss_gear.paths import resolve_output_root

TEETH_OUTER_TRAIN_VAL = [11, 13, 15]
TEETH_INNER_TRAIN_VAL = [5, 7, 9]
TEETH_OUTER_TEST = [10, 12, 14, 16]
TEETH_INNER_TEST = [4, 6, 8, 10]


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Batch-export compound-gear STEP files. The output root must be --out, --base, or SINGLEARN_DATA_ROOT."
    )
    parser.add_argument("--base", type=str, default=None)
    parser.add_argument("--out", type=str, default=None)
    parser.add_argument("--n", type=int, default=12)
    parser.add_argument("--batch", type=int, default=100)
    parser.add_argument(
        "--mode",
        type=str,
        default="train",
        choices=["train", "val", "test"],
    )
    args = parser.parse_args(argv)

    base_dir = resolve_output_root(args.out, args.base)
    n_batch = args.batch
    mode = args.mode

    module = 1
    pressureAngle = 20
    height = 0.04

    current_time_seed = int(time.time())
    seed = current_time_seed
    np.random.seed(seed)

    step_dir = os.path.join(base_dir, f"step_{seed}")
    os.makedirs(step_dir, exist_ok=True)

    angle_distance = 5
    angle_shreshold = 30
    angle_interval = 360//angle_shreshold
    angle_list = angle_shreshold * \
        np.random.randint(0, angle_interval, size=(n_batch, 2))

    if mode in ("train", "val"):
        teeth_outer_candi = TEETH_OUTER_TRAIN_VAL
        teeth_inner_candi = TEETH_INNER_TRAIN_VAL
        scale_ratio_list = np.random.uniform(0.5, 0.7, size=n_batch)

    elif mode == "test":
        teeth_outer_candi = TEETH_OUTER_TEST
        teeth_inner_candi = TEETH_INNER_TEST
        scale_ratio_list = np.random.uniform(0.7, 0.8, size=n_batch)

        angle_offset = np.random.randint(
            angle_distance, angle_shreshold-angle_distance, size=(n_batch, 2))
        angle_list = angle_list + angle_offset

    teeth_outer_list = np.random.choice(teeth_outer_candi, size=n_batch)
    teeth_inner_list = np.random.choice(teeth_inner_candi, size=n_batch)

    def generate_gear(i: int):
        teeth_outer = teeth_outer_list[i]
        teeth_inner = teeth_inner_list[i]
        rotate_angle_outer = angle_list[i, 0]
        rotate_angle_inner = angle_list[i, 1]
        ratio = scale_ratio_list[i]
        fname = f"{i:05d}_{teeth_outer}_{teeth_inner}_{ratio:.4f}_{rotate_angle_outer}_{rotate_angle_inner}"
        step_path = os.path.join(step_dir, fname + ".step")

        result = create_ring_gear(
            module=module,
            outer_teeth=teeth_outer,
            inner_teeth=teeth_inner,
            height=height,
            pressureAngle=pressureAngle,
            ratio=ratio,
            outer_angle=rotate_angle_outer,
            inner_angle=rotate_angle_inner,
        )
        cq.exporters.export(result, step_path)

    process_map(generate_gear, range(n_batch),
                max_workers=args.n, chunksize=1)


if __name__ == "__main__":
    main()
