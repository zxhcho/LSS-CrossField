# Compound-gear pipeline

Two stages on compound gears: obtain singularities, then reconstruct the cross field with trivial connections.

The clone-only checks, the Gear-A and Gear-B input pairing, and the recorded 100-sample angle tables are in [`reproduce.md`](reproduce.md). The Chinese text of that procedure is [`reproduce.zh-CN.md`](reproduce.zh-CN.md).

Run commands from the repository root unless a section says otherwise. This release covers compound gears only. `models/gear/` has no `.pt` file. `results/gear/` has no result files. `quadwild/` is the optional quad entry and is off by default. It is not the upstream QuadWild source tree.

Requirements: Python ≥ 3.9. Morse also needs Topology ToolKit (TTK) installed locally. Trivial connections need CMake ≥ 3.16. Paths come from arguments or environment variables. A missing path exits non-zero and prints the missing name. There is no fallback directory.

The fixtures below check the entry points. They are not a gear dataset. `gear/` writes STEP files and singularity VTK. It does not convert STEP to OBJ. Geodesic, Morse, and trivial-connection inputs must be an existing `*.obj` directory.

## Steps

Order: gear generation, supervision fields, train or infer, Morse, trivial connections, angle error. Optional QuadWild is not in that order. It does not curl-reduce the cross field.

| Step | Directory | Status |
|---|---|---|
| 1 | `gear/` | Included |
| 2 | `supervision-fields/` | Included |
| 3 | `neural-net/` | Included; no `.pt` weights in the repository |
| 4 | `morse/` | Included; requires TTK |
| 5 | `trivial-connection/` | Included |
| 6 | `angle-eval/` | Included |
| Optional | `quadwild/` | Included; off by default |
| Library | `file-io/` | Included; Morse and trivial connections link `lss::file_io` |
| Asset | `models/gear/` | Placement note only; no binary in the repository |
| Asset | `results/gear/` | Empty |

## Environment variables

| Variable | Role |
|---|---|
| `SINGLEARN_DATA_ROOT` | Gear data root. Read by `gear/` and `supervision-fields/` when CLI paths are omitted |
| `SINGLEARN_BIN_MORSE` | Path to the Morse binary, or a directory that contains `morse_min_extraction` |
| `SINGLEARN_BIN_TC` | `index_prescription` binary |
| `SINGLEARN_BIN_ALIGN` | `cross_align_to_boundary` binary |
| `SINGLEARN_BIN_QUADWILD` | Optional QuadWild binary. If unset, `quadwild/cross_to_quad.py` exits 2. The entry copies the cross-field first arm unchanged |

## Fixtures

`gear/` has no `fixtures/` directory. Generation commands are in `gear/README.md` and step 1 below.

| Path | Role |
|---|---|
| `supervision-fields/fixtures/tri/fixture.obj` | Regular octahedron |
| `supervision-fields/fixtures/sing/fixture.vtk` | Matching singularity VTK |
| `angle-eval/fixtures/gt.vtk` | Orthogonal cross field on two triangles of a square |
| `angle-eval/fixtures/pred.vtk` | The same field rotated 45° about the face normal |
| `angle-eval/fixtures/mesh.npz` | Arrays `verts` and `faces` |
| `trivial-connection/fixtures/disk.obj` | Square, two triangles, one boundary |
| `trivial-connection/fixtures/disk_legal.vtk` | Index +4 on vertex 0 |

## 1. Gear generation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e gear/

export SINGLEARN_DATA_ROOT=/path/to/gear-data

lss-gear-batch --base "$SINGLEARN_DATA_ROOT" --mode train --batch 100
lss-gear-batch --base "$SINGLEARN_DATA_ROOT" --mode val --batch 100
lss-gear-batch --base "$SINGLEARN_DATA_ROOT" --mode test --batch 100

lss-gear-sing-from-step --mesh "$SINGLEARN_DATA_ROOT/step_<seed>" --sing "$SINGLEARN_DATA_ROOT/sing_A" --rule A
lss-gear-sing-from-step --mesh "$SINGLEARN_DATA_ROOT/step_<seed>" --sing "$SINGLEARN_DATA_ROOT/sing_B" --rule B
```

`lss-gear-batch` writes STEP files to `$SINGLEARN_DATA_ROOT/step_<seed>/`. `<seed>` is the integer time seed of that run. If `--out`, `--base`, and `SINGLEARN_DATA_ROOT` are all missing:

```bash
env -u SINGLEARN_DATA_ROOT lss-gear-batch
# non-zero exit; stderr names --out / --base / SINGLEARN_DATA_ROOT
```

Rules A and B, tooth splits, and the consistency test are in `gear/README.md`.

## 2. Supervision fields

`--tri` is an existing `*.obj` directory. `--sing` is a directory of matching `*.vtk` singularities. This repository does not convert STEP to OBJ.

```bash
pip install -e supervision-fields/

python supervision-fields/npz_geodesic.py \
  --tri /path/to/tri \
  --sing /path/to/sing \
  --geodesic /path/to/geodesic

python supervision-fields/npz_sing_index.py \
  --tri /path/to/tri \
  --sing /path/to/sing \
  --index /path/to/index \
  --k 1
```

If the CLI paths are omitted, the scripts read `$SINGLEARN_DATA_ROOT/tri`, `$SINGLEARN_DATA_ROOT/sing`, and `$SINGLEARN_DATA_ROOT/geodesic` or `.../index`.

Fixtures:

```bash
python supervision-fields/npz_geodesic.py \
  --tri supervision-fields/fixtures/tri \
  --sing supervision-fields/fixtures/sing \
  --geodesic ./out/geodesic

python supervision-fields/npz_sing_index.py \
  --tri supervision-fields/fixtures/tri \
  --sing supervision-fields/fixtures/sing \
  --index ./out/index
```

`python supervision-fields/npz_all_diffusion_geodesic_index.py --base /path/to/data` reads `op_cache/` and `feat/hks/` under `--base`. `lss-nn-cache --data-root "$SINGLEARN_DATA_ROOT"` writes those directories. A missing `op_cache` or `feat` makes packing exit non-zero.

## 3. Train and infer

The public entry builds `SingularityIndexNet`. `neural-net/configs/gear.yaml` sets `N_block: 8`, `C_width: 128`, 16-dimensional HKS, `λ_geo = λ_index = 1`, and Adam at `1e-4`. The yaml `path` is an empty string and is not a data root. Put weights at `models/gear/singularity_index.pt` before inference. That file is absent from the repository. The Gear-A and Gear-B `model_100.pth` files for the 100 test meshes are in `lss-gear-test.tar`, which is not in this Git repository. See [`gear-data.md`](gear-data.md).

```bash
pip install -e neural-net/

lss-nn-cache --data-root "$SINGLEARN_DATA_ROOT"
python supervision-fields/npz_all_diffusion_geodesic_index.py --base "$SINGLEARN_DATA_ROOT"

lss-nn --config neural-net/configs/gear.yaml --mode train \
  --data-root "$SINGLEARN_DATA_ROOT/pack/geodesic_index_diffusion/hks"

lss-nn --config neural-net/configs/gear.yaml --mode infer \
  --data-root /path/to/npz_dir \
  --weights models/gear/singularity_index.pt \
  --out /path/to/pred_out
```

If `--data-root` and `SINGLEARN_DATA_ROOT` are both missing, training exits 1 and prints those names. Loss and index mapping are in `neural-net/README.md`.

## 4. Morse singularities

TTK is not vendored. Without TTK, `cmake -S morse -B morse/build` fails at `find_package(TTKBase REQUIRED)` and `find_package(TTKVTK REQUIRED)`. CMake adds `file-io/` when `lss::file_io` does not exist yet.

```bash
cmake -S file-io -B file-io/build
cmake --build file-io/build

cmake -S morse -B morse/build -DLSS_WITH_MORSE=ON
cmake --build morse/build

export SINGLEARN_BIN_MORSE="$PWD/morse/build/bin/morse_min_extraction"

python morse/cross_singularity_min.py --curl /path/to/geodesic_vtk_dir
```

If `SINGLEARN_BIN_MORSE` is unset, the script exits non-zero and prints that name on stderr. If `--smooth` is omitted, stdout contains `persistence 1e-2`. The output directory defaults to `<curl>_sing`. `--prop` defaults to `geodesic`.

Nearest-neighbor index assignment:

```bash
export SINGLEARN_BIN_MORSE="$PWD/morse/build/bin"
python morse/cross_singularity_index.py \
  --sing /path/to/minima_vtk_dir \
  --index /path/to/index_vtk_dir
```

Build options are in `morse/README.md`. The Docker demo passes `--smooth 1e-3`; see `demo/README.md`.

## 5. Trivial-connection cross fields

CMake forces `LIBIGL_COPYLEFT_COMISO=OFF`.

```bash
cmake -S trivial-connection -B trivial-connection/build -DLIBIGL_COPYLEFT_COMISO=OFF
cmake --build trivial-connection/build -j

export SINGLEARN_BIN_TC="$PWD/trivial-connection/build/bin/index_prescription"
export SINGLEARN_BIN_ALIGN="$PWD/trivial-connection/build/bin/cross_align_to_boundary"

python3 trivial-connection/scripts/cross_from_singularity_multi_boundary.py \
  --mesh /path/to/tri_obj_dir \
  --sing /path/to/sing_vtk_dir \
  --cross /path/to/cross_out_dir
```

Aligned fields are written to `{--cross}_align/`. If `SINGLEARN_BIN_TC` or `SINGLEARN_BIN_ALIGN` is unset, the script exits 2 and prints both names.

One file:

```bash
"$SINGLEARN_BIN_TC" \
  --mesh /path/to/gear.obj \
  --sing /path/to/gear_sing.vtk \
  --cross /path/to/gear_cross.vtk

"$SINGLEARN_BIN_ALIGN" \
  --tri /path/to/gear.obj \
  --cross /path/to/gear_cross.vtk \
  --align /path/to/gear_cross_align.vtk
```

Boundary fixture (the Poincaré–Hopf check is skipped):

```bash
"$SINGLEARN_BIN_TC" \
  --mesh trivial-connection/fixtures/disk.obj \
  --sing trivial-connection/fixtures/disk_legal.vtk \
  --cross ./out/disk_cross.vtk
```

The closed-mesh check and the comparison script are in `trivial-connection/README.md`.

## 6. Angle error

Area-weighted mean angle, in degrees, between a predicted cross field and a ground-truth cross field on a triangle mesh. This step does not write a quad mesh. Omitting `--gt`, `--pred`, or `--mesh` exits non-zero.

```bash
pip install -e angle-eval/

python angle-eval/measure_angle_loss_vtk.py \
  --gt /path/to/gear/gt_crossfield.vtk \
  --pred /path/to/gear/pred_crossfield.vtk \
  --mesh /path/to/gear/gear.npz \
  --error /path/to/out/gear_angle_error
```

`--mesh` is an `.npz` with `verts` and `faces`. From a gear OBJ:

```bash
python - <<'PY'
import numpy as np
import igl
verts, faces = igl.read_triangle_mesh("gear.obj")
np.savez("gear.npz", verts=verts, faces=faces)
PY
```

Fixture (the area-weighted mean is 45 degrees):

```bash
python angle-eval/measure_angle_loss_vtk.py \
  --gt angle-eval/fixtures/gt.vtk \
  --pred angle-eval/fixtures/pred.vtk \
  --mesh angle-eval/fixtures/mesh.npz \
  --error ./out/angle_eval_fixture
```

Batch use is in `angle-eval/README.md`.

## 7. Optional QuadWild

`quadwild/` is the entry in this repository. The method is [quadwild-bimdf](https://github.com/cgg-bern/quadwild-bimdf) commit `e722c7e961982cf61db7c10812329dd0fc7d60df` (GPLv3). The upstream tree is not stored here. The entry does not curl-reduce, scale, or rotate the cross field. `cmake -S quadwild -B quadwild/build` installs `cross_to_quad.py` only. It does not fetch or compile QuadWild. If `SINGLEARN_BIN_QUADWILD` is unset, the command below exits 2.

```bash
python3 quadwild/cross_to_quad.py \
  --tri /path/to/gear.obj \
  --cross /path/to/gear_cross.vtk \
  --quad /path/to/gear_quad.obj
```

The demo image clones `demo/quadwild-pins.txt` during `docker build` and does not copy a QuadWild tree from this repository. `demo/Dockerfile` configures `QUADRETOPOLOGY_WITH_GUROBI=OFF` and `SATSUMA_ENABLE_BLOSSOM5=OFF`. `docker run` writes a quad only when `--quad` is passed. One existing sample uses `demo/quad_from_fields.py`, documented in `demo/README.md`. The output path in that command is a separate writable mount.

To enable it outside the image, build [quadwild-bimdf](https://github.com/cgg-bern/quadwild-bimdf) at the root commit in `demo/quadwild-pins.txt`, then:

```bash
export SINGLEARN_BIN_QUADWILD=/path/to/quadwild
python3 quadwild/cross_to_quad.py --tri /path/to/gear.obj --cross /path/to/gear_cross.vtk --quad /path/to/gear_quad.obj
```

The `.rosy` file stores each face's first arm as stored in the 5-point VTK. `do_remesh` is 0. Details are in `quadwild/README.md`.

## Module notes

| Directory | File |
|---|---|
| `gear/` | `gear/README.md` |
| `supervision-fields/` | `supervision-fields/README.md` |
| `file-io/` | `file-io/README.md` |
| `morse/` | `morse/README.md` |
| `trivial-connection/` | `trivial-connection/README.md` |
| `angle-eval/` | `angle-eval/README.md` |
| `neural-net/` | `neural-net/README.md` |
| `quadwild/` | `quadwild/README.md` |
