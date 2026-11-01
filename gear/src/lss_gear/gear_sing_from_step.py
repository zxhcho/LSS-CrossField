import os
import argparse

from tqdm.contrib.concurrent import process_map

from lss_gear.gear_sing import (
    gear_singularity_pattern_ring_6,
    gear_singularity_pattern_ring_7,
)
from lss_gear.paths import resolve_output_root
from lss_gear.vtk_io import write_vtk_with_attribute

RULE_FUNCS = {
    "A": gear_singularity_pattern_ring_6,
    "B": gear_singularity_pattern_ring_7,
}


def get_paras_from_fname(fname):
    fname = fname.replace(".step", "")
    paras = fname.split("_")
    teeth_outer = int(paras[1])
    teeth_inner = int(paras[2])
    ratio = float(paras[3])
    rotate_angle_outer = int(paras[4])
    rotate_angle_inner = int(paras[5])
    return teeth_outer, teeth_inner, ratio, rotate_angle_outer, rotate_angle_inner


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Parse parameters from STEP file names and write rule A/B singularity VTK. "
        "The output directory must be --sing, --out, --base, or SINGLEARN_DATA_ROOT."
    )
    parser.add_argument("--mesh", type=str, required=True, help="Input STEP directory")
    parser.add_argument("--sing", type=str, default=None)
    parser.add_argument("--out", type=str, default=None)
    parser.add_argument("--base", type=str, default=None)
    parser.add_argument("--n", type=int, default=12)
    parser.add_argument(
        "--rule",
        type=str,
        default="B",
        choices=["A", "B"],
        help="A is ring_6. B is ring_7.",
    )
    args = parser.parse_args(argv)

    step_dir = args.mesh
    sing_dir = resolve_output_root(args.sing, args.out, args.base)
    os.makedirs(sing_dir, exist_ok=True)

    pattern = RULE_FUNCS[args.rule]
    step_file_list = os.listdir(step_dir)
    n_batch = len(step_file_list)

    def generate_gear(i: int):
        fname = step_file_list[i]
        sing_file = os.path.join(sing_dir, fname.replace(".step", ".vtk"))

        teeth_outer, teeth_inner, ratio, rotate_angle_outer, rotate_angle_inner = get_paras_from_fname(
            fname)

        sing_verts, sing_faces, sing_curl = pattern(
            teeth_outer, teeth_inner, ratio, rotate_angle_outer, rotate_angle_inner,
        )
        write_vtk_with_attribute(
            sing_file, sing_verts, sing_faces, sing_curl, "curl")

    process_map(generate_gear, range(n_batch),
                max_workers=args.n, chunksize=1)


if __name__ == "__main__":
    main()
