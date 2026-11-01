import os
import argparse

import cadquery as cq

from lss_gear.compound import create_compound_gear
from lss_gear.paths import resolve_output_root


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Export one compound-gear STEP. The output root must be --out, --base, or SINGLEARN_DATA_ROOT."
    )
    parser.add_argument("--out", type=str, default=None)
    parser.add_argument("--base", type=str, default=None)
    parser.add_argument(
        "--gear",
        type=str,
        default=None,
        help="Output STEP file name. A relative path is joined to the output root.",
    )
    args = parser.parse_args(argv)

    root = resolve_output_root(args.out, args.base)
    if args.gear:
        gear_path = args.gear if os.path.isabs(args.gear) else os.path.join(root, args.gear)
    elif args.out and args.out.lower().endswith((".step", ".stp")):
        gear_path = args.out
    else:
        gear_path = os.path.join(root, "compound.step")

    parent = os.path.dirname(os.path.abspath(gear_path))
    if parent:
        os.makedirs(parent, exist_ok=True)

    module = 1
    pressureAngle = 20
    height = 0.3

    result = create_compound_gear(
        module=module,
        outer_teeth=10,
        inner_teeth=6,
        height=height,
        pressureAngle=pressureAngle,
        ratio=0.6,
        outer_angle=0.0,
        inner_angle=0.0,
    )
    cq.exporters.export(result, gear_path)


if __name__ == "__main__":
    main()
