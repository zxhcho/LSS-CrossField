# gear

Compound-gear sections and singularity rules A and B. This directory installs on its own. It does not depend on `neural-net/` and does not need PyTorch.

## Install

Python ≥ 3.9. Dependencies: `geargen` (involute profile), CadQuery, meshio, numpy, tqdm.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

The compound-gear extension in this directory is under `NOTICE` (Apache-2.0). Upstream: https://github.com/tana/geargen. The involute profile is not vendored. At runtime the code imports `from geargen.profile import involuteProfile`.

## Geometry and rules A and B

Fixed geometry: module 1, pressure angle 20°. The outer tip radius is normalized to 1.

| Rule | Function | Placement |
|---|---|---|
| A | `gear_singularity_pattern_ring_6` | +2 and −2 at the same angle. +2 lies on the normalized inner base circle |
| B | `gear_singularity_pattern_ring_7` | Same as A, except −2 is rotated about z by half a tooth |

- +2 radius: normalized `baseRadius_inner` (base circle).
- −2 radius: `0.6*rootRadius_outer + 0.4*tipRadius_inner`.
- Rules A and B share +2 positions and the same index set. −2 differs by half a tooth angle.

## Tooth counts

| Split | Outer teeth | Inner teeth |
|---|---|---|
| train / val | {11, 13, 15} | {5, 7, 9} |
| test | {10, 12, 14, 16} | {4, 6, 8, 10} |

## Output directory

Provide `--out`, `--base`, or `SINGLEARN_DATA_ROOT`. If all three are missing, the process exits non-zero and prints those names. There is no implicit default path.

```bash
export SINGLEARN_DATA_ROOT=/path/to/gear-data

lss-gear-batch --base "$SINGLEARN_DATA_ROOT" --mode train --batch 100
lss-gear-batch --base "$SINGLEARN_DATA_ROOT" --mode val --batch 100
lss-gear-batch --base "$SINGLEARN_DATA_ROOT" --mode test --batch 100

lss-gear-sing-from-step --mesh "$SINGLEARN_DATA_ROOT/step_<seed>" --sing "$SINGLEARN_DATA_ROOT/sing_A" --rule A
lss-gear-sing-from-step --mesh "$SINGLEARN_DATA_ROOT/step_<seed>" --sing "$SINGLEARN_DATA_ROOT/sing_B" --rule B

lss-gear-compound --out "$SINGLEARN_DATA_ROOT/compound.step"
```

Missing output root:

```bash
env -u SINGLEARN_DATA_ROOT lss-gear-batch
# non-zero exit; stderr names --out / --base / SINGLEARN_DATA_ROOT
```

## Consistency check

Fixed parameters: 11 outer teeth, 5 inner teeth, ratio 0.6, rotation 0. Absolute tolerance on coordinates and indices is **1e-6**. The scripts check that rules A and B agree inside this package (+2 coincides, −2 differs by half a tooth). They do not read files outside this package.

```bash
source .venv/bin/activate
python scripts/compare_original.py
python tests/test_rules_ab.py
```

These scripts do not write a full STEP mesh.

## Commands

| Command | Role |
|---|---|
| `lss-gear-batch` | Batch STEP export through `create_ring_gear` |
| `lss-gear-compound` | One STEP file through `create_compound_gear` |
| `lss-gear-sing-from-step` | Singularity VTK for rule A (`ring_6`) or rule B (`ring_7`) |
