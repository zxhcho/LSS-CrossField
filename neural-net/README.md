# neural-net

Singularity network for compound gears: 16-dimensional heat-kernel signature (HKS), eight DiffusionNet blocks of width 128, and separate heads for vertex geodesic distance and oversampled index logits. The public train config, inference entry, and weight location cover gears only.

The DiffusionNet backbone is from [nmwsharp/diffusion-net](https://github.com/nmwsharp/diffusion-net); its license is that repository's LICENSE. It is listed in `THIRD_PARTY.md`.

This package does not install the PointOps CUDA extension and does not ship train configs for Teeth3DS, MetricNet, dFAUST, or ConnectionNet.

## Install

Python ≥ 3.9.

```bash
python3 -m pip install -e .
```

Dependencies: `torch`, `numpy`, `scipy`, `pyyaml`, `tqdm`, `potpourri3d`, `robust_laplacian`. No PointOps CUDA extension.

## Paths

The data root must be `--data-root` or `SINGLEARN_DATA_ROOT`. The yaml `path` is an empty string and is not a data root. If neither is set, the exit code is non-zero and stderr prints `--data-root`, `SINGLEARN_DATA_ROOT`, and the config file named by `--config`. There is no fallback directory.

```bash
export SINGLEARN_DATA_ROOT=/path/to/gear-data
```

## Input npz

Training reads the pack produced by `supervision-fields`. Point `--data-root` at:

```text
$SINGLEARN_DATA_ROOT/pack/geodesic_index_diffusion/hks
```

That directory should contain `train/*.npz`. If `evaluate/*.npz` exists, it is evaluated every `evaluate_every_epoch`. If `--data-root` itself contains `*.npz`, that directory is the training set.

Each training npz uses `feature` (16-dimensional HKS), `geodesic`, `index`, and the Laplace cache (`massvec`, `evals`, `evecs`, `L_*`, `gradX_*`, `gradY_*`, `verts`, `faces`). If an inference npz has no `feature`, DiffusionNet `compute_hks_autoscale` builds 16-dimensional HKS from the eigenvalues and eigenvectors.

### Index classes

Packing maps raw integer indices to class labels, matching `npz_all_diffusion_geodesic_index.py`:

| Raw index | Class id | Cross-entropy weight |
|---|---|---|
| −2 or −1 | 0 | 100 |
| 0 (regular) | 1 | 1 |
| +2 | 2 | 100 |

Training loss: `L = λ_geo L_geo + λ_index L_index`, with `λ_geo = λ_index = 1`. There is no size term (`λ_size = 0`). `L_geo = mean |d / (d̂ + ε) − 1|`, `ε = 1e-2`. Inference writes class ids back to raw indices: `0 → −2`, `1 → 0`, `2 → +2`.

## op_cache and HKS

Packing reads `op_cache/` and `feat/hks/`. This package writes them:

```bash
lss-nn-cache --data-root "$SINGLEARN_DATA_ROOT"
```

It reads `$SINGLEARN_DATA_ROOT/mesh/*.npz` (`verts`, `faces`) and writes:

- `$SINGLEARN_DATA_ROOT/op_cache/*.npz`
- `$SINGLEARN_DATA_ROOT/feat/hks/*.npz` (16-dimensional HKS)

Then:

```bash
python supervision-fields/npz_all_diffusion_geodesic_index.py --base "$SINGLEARN_DATA_ROOT"
```

## Train

```bash
lss-nn --config neural-net/configs/gear.yaml --mode train --data-root "$SINGLEARN_DATA_ROOT/pack/geodesic_index_diffusion/hks"
```

```bash
export SINGLEARN_DATA_ROOT=/path/to/pack/geodesic_index_diffusion/hks
lss-nn --config neural-net/configs/gear.yaml --mode train
```

Public hyperparameters in `neural-net/configs/gear.yaml`: `N_block: 8`, `C_width: 128`, HKS with `in_channels: 16`, `λ_geo = λ_index = 1`, Adam `1e-4`. Weights are written to `--data-root/saved_models/model_{epoch}.pth`.

```bash
lss-nn --config neural-net/configs/gear.yaml --mode train --data-root "$SINGLEARN_DATA_ROOT/pack/geodesic_index_diffusion/hks" --device cuda:0
```

```bash
env -u SINGLEARN_DATA_ROOT lss-nn --config neural-net/configs/gear.yaml --mode train
# non-zero exit; stderr contains --data-root, SINGLEARN_DATA_ROOT, and gear.yaml
```

## Infer

Place a trained or downloaded gear weight in `models/gear/`. The expected name is `models/gear/singularity_index.pt`. That file is absent from the repository; `.gitignore` ignores `*.pt`. The Gear-A and Gear-B `model_100.pth` files for the 100 test meshes are `lss-gear-test/weights/gear-a-model_100.pth` and `lss-gear-test/weights/gear-b-model_100.pth` inside `lss-gear-test.tar`. That archive is not in this Git repository. See [`docs/gear-data.md`](../docs/gear-data.md).

```bash
lss-nn --config neural-net/configs/gear.yaml --mode infer \
  --data-root /path/to/npz_dir \
  --weights models/gear/singularity_index.pt \
  --out /path/to/pred_out
```

`--data-root` is a directory of `*.npz`, or a directory that contains `predict/`. Outputs:

- `{out}/{stem}_geodesic.vtk` with point attribute `geodesic`
- `{out}/{stem}_index.vtk` with point attribute `index` (raw index)

## Check

```bash
PYTHONPATH=neural-net/src python neural-net/tests/test_missing_data_root.py
```
