# Reproducing the compound-gear results

This document is the user procedure for checking the compound-gear results of this repository. Commands, paths, source files, and the module `README.md` files stay English. The same procedure in Chinese is [`reproduce.zh-CN.md`](reproduce.zh-CN.md).

Run every command from the repository root unless a block says otherwise. A path written as `/path/to/...` is a placeholder for a directory you choose. This repository does not set that directory.

## Scope

Two checks are specified below.

| Check | Inputs that must already be on the machine | Recorded result |
|---|---|---|
| Clone-only | This Git tree, plus the build tools named in each subsection | Fixture numbers and exit behavior in section 2 |
| Angle tables, 100 samples | This Git tree, plus `lss-gear-test/` extracted from `lss-gear-test.tar`. Those 602 files are not in the clone. Member MD5 values are [`../data/gear/MD5SUMS`](../data/gear/MD5SUMS) | 100 angles in [`reference/gear-a-angles.txt`](reference/gear-a-angles.txt) and [`reference/gear-b-angles.txt`](reference/gear-b-angles.txt) |

The angle-table check is inference, Morse extraction, a trivial connection, boundary alignment, and an area-weighted angle in degrees. It does not extract quad meshes. It does not call QuadWild. It does not convert STEP to a triangle mesh.

A new `lss-gear-batch` run is not a way to obtain the 100 sample names in the reference files. Section 3.11 states what that command writes.

Building and running this procedure does not use the OpenSpec CLI and does not read `openspec/`.

## 1. What the clone contains

| Path | Present in Git | Role in this procedure |
|---|---|---|
| `gear/`, `supervision-fields/`, `neural-net/`, `file-io/`, `morse/`, `trivial-connection/`, `angle-eval/` | Yes | Pipeline code |
| `quadwild/` | Yes | Optional quad entry `cross_to_quad.py`. The upstream QuadWild source tree is not in this directory |
| `demo/run_gear_demo.py`, `demo/Dockerfile`, `demo/docker-entrypoint.sh` | Yes | Angle-table entry |
| `demo/third_party/` C++ sources (`spdlog`, `CLI11`, `libigl`, `Directional`) | Yes | Inputs of `docker build` |
| `demo/third_party/ttk-1.4.0-ubuntu-22.04.deb`, `demo/third_party/ttk-paraview-v6.1.1-ubuntu-22.04.deb`, `demo/third_party/wheels/*.whl` | Ignored by `.gitignore` | Download before `docker build`. The links are [`demo/third_party/README.md`](../demo/third_party/README.md) |
| `neural-net/configs/gear.yaml` | Yes | Network settings |
| `docs/reference/gear-a-angles.txt`, `docs/reference/gear-b-angles.txt` | Yes | Recorded host angle tables, 100 lines each |
| `docs/reference/gear-ab-angles.tsv` | Yes | The same 100 decimals, Gear-A and Gear-B in one table |
| `data/gear/MD5SUMS`, `data/gear/lss-gear-test.tar.md5`, `data/gear/README.md` | Yes | Checksums and layout for `lss-gear-test.tar`. The `.obj`, `.npz`, `.vtk`, and `.pth` files are not in Git. The 100 recorded angles are `docs/reference/gear-a-angles.txt` and `docs/reference/gear-b-angles.txt` |
| `models/gear/singularity_index.pt` | No | Name used by the generic infer example. The angle tables use the `model_100.pth` files in section 3.4, which are also absent |
| `*.pt`, `*.pth`, `*.ckpt` | Ignored by `.gitignore` | Weights stay outside Git |
| `demo/out/` | Ignored by `.gitignore` | Demo writes here |
| `results/gear/` | Directory and `README.md` only | No result files |
| `lss-gear-test.tar` | Not in this repository. Download <https://drive.google.com/file/d/115gzwe1EM1ebaraP0n9I8RoqNy9Dt8PG/view?usp=drive_link> | 100 test meshes, both ground-truth cross fields, `op_cache`, `feat/hks`, mesh npz, and two `model_100.pth` files. Section 3.12 runs that directory |

The compound-gear extension in `gear/` is Apache-2.0 (`gear/NOTICE`). Upstream `geargen` is Apache-2.0. QuadWild is GPLv3 and is off in this procedure (`THIRD_PARTY.md`). The default build does not link CoMISo or libQEx.

The Docker wheel files are tagged `cp310` and `x86_64`. `demo/Dockerfile` installs them with `pip install --no-index` into the `ubuntu:22.04` image. Those wheel files do not cover another CPU architecture.

## 2. Checks that use only the clone

Install each Python package into an environment with Python ≥ 3.9. The module pages state the dependencies. Expected values below are the values written in the cited test or `README.md`.

### 2.1 Rules A and B

Fixed parameters: 11 outer teeth, 5 inner teeth, ratio 0.6, rotation 0. Absolute tolerance on coordinates and indices: `1e-6`.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e gear/
python gear/scripts/compare_original.py
python gear/tests/test_rules_ab.py
```

A passing `compare_original.py` prints both maximum absolute errors and then `compare_original.py passed`. Both errors are strictly below `1e-6`. The scripts do not write a STEP file.

Rule A (`gear_singularity_pattern_ring_6`) places +2 and −2 at the same angle. +2 lies on the normalized inner base circle. Rule B (`gear_singularity_pattern_ring_7`) uses the same +2 positions and rotates −2 about z by half an inner tooth. Module is 1. Pressure angle is 20°. The outer tip radius is normalized to 1. The −2 radius is `0.6 * rootRadius_outer + 0.4 * tipRadius_inner`.

### 2.2 Geodesic fixture

```bash
pip install -e supervision-fields/
python supervision-fields/npz_geodesic.py \
  --tri supervision-fields/fixtures/tri \
  --sing supervision-fields/fixtures/sing \
  --geodesic ./out/geodesic
```

`--method` defaults to `exact`. The fixture mesh is the regular octahedron in `supervision-fields/fixtures/tri/fixture.obj`. The command writes `./out/geodesic/fixture.vtk`.

### 2.3 Angle fixture

```bash
pip install -e angle-eval/
python angle-eval/measure_angle_loss_vtk.py \
  --gt angle-eval/fixtures/gt.vtk \
  --pred angle-eval/fixtures/pred.vtk \
  --mesh angle-eval/fixtures/mesh.npz \
  --error ./out/angle_eval_fixture
```

`angle-eval/README.md` states that this pair has area-weighted mean 45 degrees. The mesh is a unit square of two equal-area triangles. `pred.vtk` is `gt.vtk` rotated 45° about the face normal. The command prints `44.99999999999998` and writes `./out/angle_eval_fixture_45.0000.vtk`. The file suffix is `{mean:.4f}`, so four digits after the decimal point show `45.0000`. The absolute difference between the printed value and 45 is `2e-14` degrees.

Using `fixtures/gt.vtk` for both `--gt` and `--pred` prints `0.0` and writes a file whose name ends in `_0.0000.vtk`. That absolute mean is below `1e-6` degrees. Omitting `--gt`, `--pred`, or `--mesh` exits non-zero. The VTK layout is five points per face: center, end of arm \(u\), end of arm \(v\), end of \(-u\), end of \(-v\).

### 2.4 VTK round trip

```bash
cmake -S file-io -B file-io/build
cmake --build file-io/build
./file-io/build/lss_file_io_roundtrip
```

`file-io/README.md` states the tolerance: vertex coordinates and scalars differ by at most `1e-9`; cell indices match exactly. Cross-field vector round trip uses the same absolute bound `1e-9`.

### 2.5 Trivial connection

```bash
cmake -S trivial-connection -B trivial-connection/build -DLIBIGL_COPYLEFT_COMISO=OFF
cmake --build trivial-connection/build -j
bash trivial-connection/tests/test_ph_gate.sh \
  trivial-connection/build/bin/index_prescription \
  trivial-connection/fixtures
```

The closed illegal fixture is a tetrahedron with \(\chi = 2\), so \(4\chi = 8\), and index sum 1. The script's passing line has the form `PH gate: exit=<nonzero>, no cross-field file`. The `--cross` file is absent.

On a mesh with boundary the Poincaré–Hopf check is not applied. `trivial-connection/fixtures/disk.obj` is a square of two triangles and one boundary. `disk_legal.vtk` stores index +4 on vertex 0.

```bash
trivial-connection/build/bin/index_prescription \
  --mesh trivial-connection/fixtures/disk.obj \
  --sing trivial-connection/fixtures/disk_legal.vtk \
  --cross ./out/disk_cross.vtk
```

`trivial-connection/README.md` states that a comparison of cross-field vertex coordinates uses absolute error `1e-6`.

### 2.6 Training refuses a missing data root

```bash
pip install -e neural-net/
env -u SINGLEARN_DATA_ROOT lss-nn --config neural-net/configs/gear.yaml --mode train
```

The exit code is non-zero. The message contains `--data-root`, `SINGLEARN_DATA_ROOT`, and `gear.yaml`. `neural-net/configs/gear.yaml` sets `path: ""`. That empty string is not a data root.

### 2.7 QuadWild stays off

```bash
env -u SINGLEARN_BIN_QUADWILD \
  python3 quadwild/cross_to_quad.py --tri mesh.obj --cross field.vtk --quad out.obj
```

The exit code is 2. stderr names `SINGLEARN_BIN_QUADWILD`. The entry is `quadwild/cross_to_quad.py`. It does not curl-reduce, rotate, or scale the cross field. `cmake -S quadwild -B quadwild/build` installs that script and does not fetch or compile QuadWild. The angle-table command in section 3 does not set `SINGLEARN_BIN_QUADWILD`.

## 3. Gear-A and Gear-B angle tables

### 3.1 Reference files

| File | Source of the copy | Lines |
|---|---|---|
| `docs/reference/gear-a-angles.txt` | Host table `demo/out/gear-A/angles.txt` | 100 |
| `docs/reference/gear-b-angles.txt` | Host table `demo/out/gear-B/angles.txt` | 100 |

Each line is one sample name, one space, and one area-weighted mean angle in degrees. There is no header. The two files list the same 100 names in the same order. The angles differ.

These copies are the comparison target. `results/gear/` has no result files. `demo/out/` is gitignored, so a fresh clone does not contain `demo/out/gear-A/` or `demo/out/gear-B/`.

### 3.2 Recorded summary

The mean is the sum of the 100 decimal numbers on the file, divided by 100, in exact decimal arithmetic.

| | Gear-A | Gear-B |
|---|---|---|
| Lines | 100 | 100 |
| First sample | `00000_16_8_0.7388_279_193` | `00000_16_8_0.7388_279_193` |
| First angle (degrees) | `1.010369856309103` | `0.6674454887518048` |
| Last sample | `00099_14_4_0.7351_264_16` | `00099_14_4_0.7351_264_16` |
| Last angle (degrees) | `1.2093857381732678` | `1.1089699690182035` |
| Minimum | `0.2886689129939184` at `00090_12_8_0.7191_338_196` | `0.31344915174006555` at `00064_10_4_0.7380_217_21` |
| Maximum | `21.650810244810696` at `00069_10_10_0.7840_7_45` | `2.779885256394774` at `00043_10_10_0.7236_95_346` |
| Decimal mean | `1.4312816242645118863` | `1.1041173727134987405` |
| Samples with angle ≥ 10 | `00069_10_10_0.7840_7_45` = `21.650810244810696`; `00098_16_10_0.7958_174_111` = `20.025386640984333` | none |

On the same 100 names, a Docker run of Gear-A (`demo/out/docker-gear-A/angles.txt`) matched the Gear-A host table in order. The largest absolute difference was `7.9140471953564884e-11` degrees, at `00023_16_10_0.7968_19_135` (host `1.1759872107127072`, Docker `1.1759872106335667`). A Docker run of Gear-B matched the Gear-B host table in order. The largest absolute difference was `2.9070190699087561e-11` degrees, at `00030_16_6_0.7298_173_98` (host `0.8423036890203809`, Docker `0.8423036889913107`). Both differences are below the acceptance bound of `1e-4` degrees in section 3.9.

The Gear-B container run recorded for 2026-10-25 used the local image `lss-gear-demo:latest` with digest `sha256:4401487dece578191203602a48cfc8eebbf77af9e4333ab7251e096d75fa0da6`. A new `docker build` produces a new image id. The acceptance test is the angle table, not that digest. The digest is not a registry tag.

The angle files do not record whether the host tables were computed on CPU or GPU. `demo/Dockerfile` installs PyTorch from `https://download.pytorch.org/whl/cpu`. `neural-net/configs/gear.yaml` sets `device: "cpu"`.

### 3.3 Sample-name fields

`gear/src/lss_gear/geargen_batch.py` writes this file name:

```text
{index:05d}_{teeth_outer}_{teeth_inner}_{ratio:.4f}_{rotate_angle_outer}_{rotate_angle_inner}
```

`00000_16_8_0.7388_279_193` is index 0, 16 outer teeth, 8 inner teeth, ratio 0.7388, outer rotation 279 degrees, inner rotation 193 degrees. `get_paras_from_fname` in `gear/src/lss_gear/gear_sing_from_step.py` reads the same six fields.

In `geargen_batch.py`, test mode draws outer teeth from {10, 12, 14, 16}, inner teeth from {4, 6, 8, 10}, and the ratio from the uniform interval [0.7, 0.8). Train and validation draw outer teeth from {11, 13, 15} and inner teeth from {5, 7, 9}. The reference names use tooth counts from the test sets, including 16 and 8. The NumPy seed of `lss-gear-batch` is `int(time.time())`, so a later batch does not regenerate this name list.

### 3.4 Files that must be supplied together

`demo/README.md` pairs the inputs as follows. Set `DATA` to the directory that contains both `dataset/` and `train/`. That directory stays outside this Git repository. The published test slice is `lss-gear-test.tar`, described in [`gear-data.md`](gear-data.md). It is not in this Git tree. Train and evaluate meshes are not in that archive.

| | Gear-A | Gear-B |
|---|---|---|
| Weights | `train/2_7/6/diffusion/k_ring/saved_models/SingularityIndexNet_8_128_hks_Cri_GeodesicRel_GeodesicC2Rel_CrossEntropy_1.0_0.0_1.0_Epo_100_Opt_Adam_0.0001_Sche_20_0.5/model_100.pth` | `train/2_7/7/diffusion/k_ring/saved_models/SingularityIndexNet_8_128_hks_Cri_GeodesicRel_GeodesicC2Rel_CrossEntropy_1.0_0.0_1.0_Epo_100_Opt_Adam_0.0001_Sche_20_0.5/model_100.pth` |
| Ground-truth aligned cross field | `dataset/2_7/predict/6/cross_align` | `dataset/2_7/predict/7/cross_align` |
| Triangle OBJ | `dataset/2_7/predict/step_vtk_0.005_0.02_patch_4` | the same OBJ directory |
| `op_cache` | `dataset/2_7/predict/npz/op_cache` | the same directory |
| `feat` | `dataset/2_7/predict/npz/feat` | the same directory |
| Mesh npz | `dataset/2_7/predict/npz/mesh` | the same directory |

The checkpoint file name carries three coefficients, `1.0_0.0_1.0`. `neural-net/configs/gear.yaml` lists two training terms, `GeodesicRel` and `CrossEntropy`, with weights `[1.0, 1.0]`. The file that loads into this network and that corresponds to Gear-A is the fold-6 `1.0_0.0_1.0` file above. The fold-7 file of the same coefficient triple corresponds to Gear-B.

Use one column of the table for one run. Gear-A weights with the directory `predict/7/cross_align` are a different measurement: on `00000_16_8_0.7388_279_193` that pairing produced `10.661829464891074` degrees. The Gear-A reference value for that sample is `1.010369856309103`.

`op_cache`, `feat`, and `mesh` are shared because the recorded HKS and Laplace operators of the fold-6 and fold-7 predict npz files are the same. The ground-truth directory and the checkpoint are not shared.

`--feat` is the directory that contains `hks/`. Mount `.../npz/feat`, not `.../npz/feat/hks`. The preflight looks for `{--feat}/hks`.

Pass `--obj-dir`. If it is omitted, `demo/run_gear_demo.py` looks for a subdirectory named `step_vtk_0.002_0.02_patch_4` under `--evaluate`. The mesh directory in the table above is `step_vtk_0.005_0.02_patch_4`.

Each OBJ stem needs `{stem}.vtk` under the ground-truth directory, `{stem}.npz` under `op_cache`, and `{stem}.npz` under the mesh directory. The mesh npz arrays are `verts` and `faces`.

Fold 6 also contains `model_100.pth` files whose names include the coefficient triples `1.0_1.0_1.0` and `1.0_0.1_1.0`. The reference tables record the `1.0_0.0_1.0` checkpoints: fold 6 for Gear-A and fold 7 for Gear-B. On sample `00000_16_8_0.7388_279_193`, the recorded geodesic-field correlations against the saved Gear-A geodesic field are `0.8955` (`1.0_1.0_1.0`), `0.9830` (`1.0_0.1_1.0`), and `0.5462` (fold-7 `1.0_0.0_1.0`). The fold-6 `1.0_0.0_1.0` geodesic field matched that saved field with maximum absolute difference 0, and the index field matched pointwise. Those correlations are recorded to four digits after the decimal point.

A state dict that does not match `SingularityIndexNet` from `neural-net/configs/gear.yaml` stops before packing. `demo/out/<run>/GAPS.md` then begins with `Weights do not match the current network`.

### 3.5 Settings that the demo applies

`neural-net/configs/gear.yaml`:

| Key | Value |
|---|---|
| `model.diffusion_net.N_block` | 8 |
| `model.diffusion_net.C_width` | 128 |
| `model.in_channels` | 16 (HKS) |
| `model.diffusion_net.n_index_classes` | 3 |
| `model.diffusion_net.outputs_at` | `vertices` |
| `criterion.types` | `GeodesicRel`, `CrossEntropy` |
| `criterion.weights` | `1.0`, `1.0` |
| `criterion.geo_eps` | `0.01` |
| `epoch.n_epoch` | 100 |
| `optimizer` | Adam, `lr` `1.0e-4` |
| `scheduler` | StepLR, `step_size` 20, `gamma` 0.5 |

Index classes used by packing and by the loss: raw −2 or −1 → class 0, weight 100; raw 0 → class 1, weight 1; raw +2 → class 2, weight 100. Inference writes class ids back to raw indices: `0 → −2`, `1 → 0`, `2 → +2`. The loss is \(L = \lambda_{\mathrm{geo}} L_{\mathrm{geo}} + \lambda_{\mathrm{index}} L_{\mathrm{index}}\) with both λ equal to 1. \(L_{\mathrm{geo}} = \mathrm{mean}\,|d / (\hat{d} + \varepsilon) - 1|\) with \(\varepsilon = 10^{-2}\). There is no size term.

Morse persistence for this demo is `1e-3`, passed as `--smooth`. The default inside `morse/cross_singularity_min.py`, when `--smooth` is omitted, is `1e-2`. At persistence `1e-2`, a rerun of the fold-6 case changed the singularity count of `00069_10_10_0.7840_7_45` from the recorded 29 to 20. The other 99 samples kept the recorded singularity count. The demo default is already `1e-3`; the commands below pass it explicitly.

The demo order is: pack with `--train 0` → `lss-nn --mode infer` → copy fields → Morse minima → nearest-neighbor index assignment → `cross_from_singularity_multi_boundary.py` → `measure_angle_loss_vtk.py` for every sample. `--train 0` packs `op_cache` and `feat/hks` and does not read a geodesic directory. The pack is written under `{--out}/pack_src/pack/geodesic_index_diffusion/hks/train/`. `op_cache` and `feat` are symlinked into `{--out}/pack_src/`; the pack directory is a real directory beside those links.

### 3.6 Docker

From the repository root, on an `x86_64` machine:

```bash
docker build -f demo/Dockerfile -t lss-gear-demo .
```

`demo/Dockerfile` runs `sh demo/fetch_quadwild.sh /tmp/quadwild-src` inside the build. That script clones every commit in `demo/quadwild-pins.txt`. The QuadWild tree is not stored in this repository. A host checkout uses the same script with a destination outside the git tree, for example `/tmp/quadwild-src`.

The image base is `ubuntu:22.04`. The build installs the TTK packages `demo/third_party/ttk-paraview-v6.1.1-ubuntu-22.04.deb` and `demo/third_party/ttk-1.4.0-ubuntu-22.04.deb`, then compiles `morse_min_extraction`, `index_prescription`, and `cross_align_to_boundary` into `/usr/local/bin`. Those two packages and `demo/third_party/wheels/*.whl` are not in Git. Download them before `docker build`, as [`demo/third_party/README.md`](../demo/third_party/README.md) states. It does not run `cmake -S quadwild`. It does not install Gmsh or Netgen. `.dockerignore` excludes `*.pth`, `*.obj`, `*.step`, `*.npz`, and `demo/out/`.

The image installs `/usr/local/bin/quadwild` from the clone. The root commit is `e722c7e961982cf61db7c10812329dd0fc7d60df` at `https://github.com/cgg-bern/quadwild-bimdf`. OpenMesh, CoMISo, and cmake-library commits are at `gitlab.vci.rwth-aachen.de:9000`. The Eigen commit is at `https://gitlab.com/libeigen/eigen`. Those remotes are not GitHub. The pin file has seven lines on them: OpenMesh, three cmake-library checkouts, CoMISo, CoMISo Base, and Eigen. CMake is `Release`, `CMAKE_INTERPROCEDURAL_OPTIMIZATION=OFF`, `QUADRETOPOLOGY_WITH_GUROBI=OFF`, `SATSUMA_ENABLE_BLOSSOM5=OFF`. QuadWild's CMake then downloads GMM 5.4.2 from `http://download-mirror.savannah.gnu.org/releases/getfem/stable/gmm-5.4.2.tar.gz`, SHA224 `8f4951901a55a1d1987d8199ed0e0b36ff2da26c870a4c3d55694a14`. The image sets `SINGLEARN_BIN_QUADWILD=/usr/local/bin/quadwild`. QuadWild is GPLv3.

`demo/docker-entrypoint.sh` sets:

| Variable | Value in the image |
|---|---|
| `SINGLEARN_BIN_MORSE` | `/usr/local/bin/morse_min_extraction` |
| `SINGLEARN_BIN_TC` | `/usr/local/bin/index_prescription` |
| `SINGLEARN_BIN_ALIGN` | `/usr/local/bin/cross_align_to_boundary` |
| `SINGLEARN_BIN_QUADWILD` | `/usr/local/bin/quadwild` |

If `--evaluate` or `--weights` is absent, the entry prints `--evaluate and --weights are required` and exits 2. The Gear-A and Gear-B commands below do not pass `--quad`, so they do not run QuadWild.

Gear-A:

```bash
DATA=/path/to/directory-containing-dataset-and-train
mkdir -p demo/out/docker-gear-A

docker run --rm \
  -v "$DATA/dataset/2_7/predict/step_vtk_0.005_0.02_patch_4":/data/obj:ro \
  -v "$DATA/dataset/2_7/predict/6/cross_align":/data/gt:ro \
  -v "$DATA/dataset/2_7/predict/npz/op_cache":/data/op:ro \
  -v "$DATA/dataset/2_7/predict/npz/feat":/data/feat:ro \
  -v "$DATA/dataset/2_7/predict/npz/mesh":/data/mesh:ro \
  -v "$DATA/train/2_7/6/diffusion/k_ring/saved_models/SingularityIndexNet_8_128_hks_Cri_GeodesicRel_GeodesicC2Rel_CrossEntropy_1.0_0.0_1.0_Epo_100_Opt_Adam_0.0001_Sche_20_0.5/model_100.pth":/data/weights.pth:ro \
  -v "$PWD/demo/out/docker-gear-A":/output \
  lss-gear-demo \
  --evaluate /data/obj \
  --weights /data/weights.pth \
  --obj-dir /data/obj \
  --cross-align /data/gt \
  --op-cache /data/op \
  --feat /data/feat \
  --mesh-npz /data/mesh \
  --out /output \
  --smooth 1e-3
```

Gear-B uses the same OBJ, `op_cache`, `feat`, and mesh mounts. Replace the weight mount, the ground-truth mount, and the output directory:

| Flag or mount | Gear-B value |
|---|---|
| Weight file | `.../train/2_7/7/diffusion/k_ring/saved_models/SingularityIndexNet_8_128_hks_Cri_GeodesicRel_GeodesicC2Rel_CrossEntropy_1.0_0.0_1.0_Epo_100_Opt_Adam_0.0001_Sche_20_0.5/model_100.pth` |
| `--cross-align` source | `$DATA/dataset/2_7/predict/7/cross_align` |
| Host output | `demo/out/docker-gear-B` |

Write Gear-B to `demo/out/docker-gear-B`. Leave `demo/out/docker-gear-A` in place. The reference copies in `docs/reference/` are the host tables; this command writes a new table beside them.

`--evaluate /data/obj` satisfies the required argument. The directories that are actually read are the ones passed as `--obj-dir`, `--cross-align`, `--op-cache`, `--feat`, and `--mesh-npz`.

Add `--quad` to the `docker run` command above to write `{--out}/{stem}/quad.obj` after that sample's angle line. The triangle mesh is `geodesic.vtk`. The cross field is `cross_align.vtk`. `quadwild/cross_to_quad.py` copies the first arm unchanged. Setup is `do_remesh 0`, `sharp_feature_thr 35`, `alpha 0.02`, `scaleFact 1`. The kept file is the smooth quadrangulation OBJ.

One existing sample, without rerunning inference:

```bash
docker run --rm --entrypoint python3 \
  -v /path/to/sample:/sample:ro \
  -v /path/to/quad-out:/out \
  lss-gear-demo \
  /opt/lss/demo/quad_from_fields.py \
  --sample /sample \
  --quad /out/quad.obj
```

`/sample` must contain `geodesic.vtk` and `cross_align.vtk`. Mount it read-only. Write `quad.obj` to the separate `/out` directory. On the host, the same script is `python3 demo/quad_from_fields.py` with `SINGLEARN_BIN_QUADWILD` set.

### 3.7 Host process without Docker

Install the Python packages in section 2, install TTK using the Ubuntu 22.04 instructions linked from `morse/README.md`, and build the three binaries:

```bash
cmake -S morse -B morse/build -DLSS_WITH_MORSE=ON
cmake --build morse/build
cmake -S trivial-connection -B trivial-connection/build -DLIBIGL_COPYLEFT_COMISO=OFF
cmake --build trivial-connection/build -j

export SINGLEARN_BIN_MORSE="$PWD/morse/build/bin/morse_min_extraction"
export SINGLEARN_BIN_TC="$PWD/trivial-connection/build/bin/index_prescription"
export SINGLEARN_BIN_ALIGN="$PWD/trivial-connection/build/bin/cross_align_to_boundary"
```

`SINGLEARN_BIN_MORSE` must be the file `morse_min_extraction`, or the preflight reports it missing. A directory path is accepted by `morse/cross_singularity_min.py` and is rejected by this preflight, which calls `os.path.isfile`.

Gear-A:

```bash
DATA=/path/to/directory-containing-dataset-and-train
mkdir -p demo/out/docker-gear-A

python3 demo/run_gear_demo.py \
  --evaluate "$DATA/dataset/2_7/predict/step_vtk_0.005_0.02_patch_4" \
  --weights "$DATA/train/2_7/6/diffusion/k_ring/saved_models/SingularityIndexNet_8_128_hks_Cri_GeodesicRel_GeodesicC2Rel_CrossEntropy_1.0_0.0_1.0_Epo_100_Opt_Adam_0.0001_Sche_20_0.5/model_100.pth" \
  --obj-dir "$DATA/dataset/2_7/predict/step_vtk_0.005_0.02_patch_4" \
  --cross-align "$DATA/dataset/2_7/predict/6/cross_align" \
  --op-cache "$DATA/dataset/2_7/predict/npz/op_cache" \
  --feat "$DATA/dataset/2_7/predict/npz/feat" \
  --mesh-npz "$DATA/dataset/2_7/predict/npz/mesh" \
  --out demo/out/docker-gear-A \
  --smooth 1e-3
```

For Gear-B, use the fold-7 weight file, `--cross-align "$DATA/dataset/2_7/predict/7/cross_align"`, and `--out demo/out/docker-gear-B`.

### 3.8 Files written for each sample

`{--out}/angles.txt` has one line per finished sample: the stem, a space, and the printed mean from `angle-eval/measure_angle_loss_vtk.py`.

`{--out}/{stem}/` receives:

| File | Content |
|---|---|
| `geodesic.vtk` | Predicted geodesic distance |
| `index.vtk` | Predicted index copied from `{stem}_index.vtk` in the infer directory, before the class-id rewrite |
| `singularity.vtk` | Morse minima with nearest-neighbor indices |
| `cross.vtk` | Trivial-connection cross field |
| `cross_align.vtk` | That field after boundary alignment |
| `angle_<mean>.vtk` | Per-face angle error. `<mean>` is the mean formatted by angle-eval |
| `quad.obj` | Quad mesh. Written only when `--quad` is passed |

The class-id index used as Morse input is `{--out}/stages/index/{stem}.vtk`. The file `{--out}/{stem}/index.vtk` is the infer VTK, not that class-id file.

Intermediate directories under `{--out}` are `pack_src/`, `stages/infer/`, `stages/geodesic/`, `stages/index/`, `stages/minima/`, `stages/sing/`, `stages/cross/`, and `stages/cross_align/`.

### 3.9 Acceptance

Compare the new table with the reference. The bound is an absolute difference of `1e-4` degrees on every line. Byte equality is not required.

```bash
python3 - <<'PY'
from pathlib import Path

ref_path = "docs/reference/gear-a-angles.txt"
got_path = "demo/out/docker-gear-A/angles.txt"

def load(path):
    rows = []
    for line in Path(path).read_text().splitlines():
        if line.strip():
            name, value = line.split()
            rows.append((name, float(value)))
    return rows

ref = load(ref_path)
got = load(got_path)
if [name for name, _ in ref] != [name for name, _ in got]:
    raise SystemExit("sample names or order differ")
diffs = [abs(a - b) for (_, a), (_, b) in zip(ref, got)]
worst = max(range(len(diffs)), key=lambda i: diffs[i])
print(f"lines {len(got)}")
print(f"max_abs_diff_degrees {diffs[worst]:.16e}")
print(f"at {ref[worst][0]}")
if diffs[worst] > 1e-4:
    raise SystemExit(1)
PY
```

Change the two paths to `docs/reference/gear-b-angles.txt` and `demo/out/docker-gear-B/angles.txt` for Gear-B.

A run that matches exits 0 and prints `lines 100`. The first Gear-A line is sample `00000_16_8_0.7388_279_193` with absolute difference at most `1e-4` from `1.010369856309103`. The first Gear-B line is the same sample with absolute difference at most `1e-4` from `0.6674454887518048`.

Recompute the decimal mean from the reference file:

```bash
python3 - <<'PY'
from decimal import Decimal, getcontext
from pathlib import Path
getcontext().prec = 50
vals = [Decimal(line.split()[1]) for line in Path("docs/reference/gear-a-angles.txt").read_text().splitlines() if line.strip()]
print(sum(vals) / Decimal(len(vals)))
PY
```

Gear-A prints `1.4312816242645118863`. Replace the path with `docs/reference/gear-b-angles.txt` to print `1.1041173727134987405`.

### 3.10 Retraining is a separate entry

`lss-nn --config neural-net/configs/gear.yaml --mode train` reads `{data-root}/train/*.npz` and writes `{data-root}/saved_models/model_{epoch}.pth`. `gear.yaml` does not record a random seed. This document does not use a newly trained file as a substitute for the `model_100.pth` paths in section 3.4.

The generic infer example in `neural-net/README.md` reads `models/gear/singularity_index.pt`. That file is not the Gear-A or Gear-B checkpoint, and it is not in the clone. The archive copies are `lss-gear-test/weights/gear-a-model_100.pth` and `lss-gear-test/weights/gear-b-model_100.pth`.

### 3.11 STEP export does not produce the angle-table inputs

```bash
export SINGLEARN_DATA_ROOT=/path/to/gear-data
lss-gear-batch --base "$SINGLEARN_DATA_ROOT" --mode test --batch 100
```

This writes STEP files to `$SINGLEARN_DATA_ROOT/step_<seed>/`, where `<seed>` is `int(time.time())` at the start of that process. `lss-gear-sing-from-step` writes singularity VTK for rule A or rule B from those file names. Neither command writes the OBJ directory, `cross_align/`, `op_cache/`, `feat/hks/`, or mesh npz required by section 3.4. The demo image does not install Gmsh or Netgen, and `demo/run_gear_demo.py` does not generate a mesh from STEP.

If `--out`, `--base`, and `SINGLEARN_DATA_ROOT` are all unset, `lss-gear-batch` exits non-zero and names those three items.

### 3.12 Test inputs outside the repository

`lss-gear-test.tar` holds the 100 test meshes, Gear-A and Gear-B ground-truth cross fields, `op_cache`, `feat/hks`, mesh npz, and the two `model_100.pth` files. That is 602 files and 1,812,819,808 bytes. The archive is 1,813,340,160 bytes, MD5 `8db84ea9fce08d486ff162cead670956`. None of those binaries are in this Git tree. Download the archive from <https://drive.google.com/file/d/115gzwe1EM1ebaraP0n9I8RoqNy9Dt8PG/view?usp=drive_link>. The member list is [`../data/gear/MD5SUMS`](../data/gear/MD5SUMS). The layout is [`../data/gear/README.md`](../data/gear/README.md).

The 100-sample record is [`reference/gear-ab-angles.tsv`](reference/gear-ab-angles.tsv).

Set `TEST` to the extracted `lss-gear-test` directory. From that directory, `md5sum -c MD5SUMS` checks the 602 members. Then, from the repository root:

```bash
TEST=/path/to/lss-gear-test
mkdir -p demo/out/gear-A

python3 demo/run_gear_demo.py \
  --evaluate "$TEST/obj" \
  --weights "$TEST/weights/gear-a-model_100.pth" \
  --obj-dir "$TEST/obj" \
  --cross-align "$TEST/cross_align/gear-a" \
  --op-cache "$TEST/op_cache" \
  --feat "$TEST/feat" \
  --mesh-npz "$TEST/mesh" \
  --out demo/out/gear-A \
  --smooth 1e-3
```

Gear-B uses `--weights "$TEST/weights/gear-b-model_100.pth"`, `--cross-align "$TEST/cross_align/gear-b"`, and `--out demo/out/gear-B`.

`demo/run_gear_demo.py` sorts stems lexicographically. Compare `demo/out/gear-A/angles.txt` with `docs/reference/gear-a-angles.txt` by the section 3.9 bound of `1e-4` degrees. The reference file has 100 lines. Gear-B uses `docs/reference/gear-b-angles.txt` and `demo/out/gear-B/angles.txt`. The two Gear columns for one sample are on the same row of `docs/reference/gear-ab-angles.tsv`.

The archive is outside the Git tree, so `docker build` does not copy it. A Docker run mounts the extracted directories. Gear-A:

```bash
TEST=/path/to/lss-gear-test
mkdir -p demo/out/gear-A

docker run --rm \
  -v "$TEST/obj":/data/obj:ro \
  -v "$TEST/cross_align/gear-a":/data/gt:ro \
  -v "$TEST/op_cache":/data/op:ro \
  -v "$TEST/feat":/data/feat:ro \
  -v "$TEST/mesh":/data/mesh:ro \
  -v "$TEST/weights/gear-a-model_100.pth":/data/weights.pth:ro \
  -v "$PWD/demo/out/gear-A":/output \
  lss-gear-demo \
  --evaluate /data/obj \
  --weights /data/weights.pth \
  --obj-dir /data/obj \
  --cross-align /data/gt \
  --op-cache /data/op \
  --feat /data/feat \
  --mesh-npz /data/mesh \
  --out /output \
  --smooth 1e-3
```

Gear-B replaces the ground-truth mount with `$TEST/cross_align/gear-b`, the weight mount with `$TEST/weights/gear-b-model_100.pth`, and the output directory with `demo/out/gear-B`.

## 4. Stop conditions

| Condition | Exit code | Where it is reported |
|---|---|---|
| `--evaluate` or `--weights` omitted | 2 | argparse text, or the entry line `--evaluate and --weights are required` |
| A preflight path is missing, or `SINGLEARN_BIN_MORSE` / `SINGLEARN_BIN_TC` / `SINGLEARN_BIN_ALIGN` is unset or is not a file | 1 | `{--out}/GAPS.md`, headed `Stopped at: preflight` |
| The state dict does not load | 1 | `GAPS.md`, headed `Stopped at: weights`, before `pack_src/` is created |
| A later child process exits non-zero | 1 | `GAPS.md` names the step and appends the tail of that process's stderr |

`GAPS.md` has three labels: `Stopped at`, `Missing`, and `Next`. The demo does not start QuadWild after a failure, and it does not search another directory for a different checkpoint.

## 5. Module pages

Command catalogs that this procedure does not repeat live in the English files below.

| Topic | File |
|---|---|
| Pipeline order | `docs/pipeline.md` |
| Gear geometry | `gear/README.md` |
| Geodesic, index, pack | `supervision-fields/README.md` |
| Network | `neural-net/README.md` |
| Morse and TTK | `morse/README.md` |
| Trivial connection | `trivial-connection/README.md` |
| Angle | `angle-eval/README.md` |
| VTK library | `file-io/README.md` |
| Optional quads | `quadwild/README.md` |
| Docker flags already summarized | `demo/README.md` |
