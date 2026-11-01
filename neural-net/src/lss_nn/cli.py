# SPDX-License-Identifier: MIT
"""CLI: --config <yaml> and --mode train|infer. Wires SingularityIndexNet only.

The data root is checked before importing torch or PyYAML. A missing data root does not fall back to a fixed directory.
"""
import argparse
import os
import sys

from lss_nn.data_root import require_data_root


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Gear singularity prediction: train or infer. SingularityIndexNet only."
    )
    parser.add_argument("--config", type=str, required=True, help="YAML config")
    parser.add_argument(
        "--mode",
        type=str,
        default="train",
        choices=["train", "infer"],
        help="train or infer",
    )
    parser.add_argument(
        "--data-root",
        type=str,
        default=None,
        help="Data root. If omitted, read SINGLEARN_DATA_ROOT",
    )
    parser.add_argument(
        "--weights",
        type=str,
        default=None,
        help="Inference weights, .pt or .pth. Documented location: models/gear/",
    )
    parser.add_argument("--device", type=str, default=None)
    parser.add_argument("--out", type=str, default=None, help="Inference output directory")
    return parser.parse_args(argv)


def load_config(path):
    import yaml
    from lss_nn.config import Config

    with open(path, "r", encoding="utf-8") as handle:
        node = yaml.safe_load(handle)
    if node is None:
        node = {}
    return Config(**node)


def resolve_device(cli_device, config):
    if cli_device:
        return cli_device
    yaml_device = getattr(config, "device", None)
    if yaml_device in (None, "", "auto"):
        import torch
        return "cuda:0" if torch.cuda.is_available() else "cpu"
    return yaml_device


def main(argv=None):
    args = parse_args(argv)
    data_root = require_data_root(args.data_root, args.config)
    if not os.path.isfile(args.config):
        print(f"Config file not found: {args.config}", file=sys.stderr)
        sys.exit(1)

    config = load_config(args.config)
    device = resolve_device(args.device, config)

    if args.mode == "train":
        from lss_nn.trainer import SingularityIndexTrainer
        n_epoch = int(config.epoch.n_epoch)
        trainer = SingularityIndexTrainer(config, data_root, device)
        trainer.train(total_epoch=n_epoch)
    else:
        from lss_nn.infer import SingularityIndexInfer
        infer = SingularityIndexInfer(
            config,
            data_root,
            device,
            weights_path=args.weights,
            out_dir=args.out,
        )
        infer.infer()


if __name__ == "__main__":
    main()
