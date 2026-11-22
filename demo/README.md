# Gear demo

Docker reproduction of the gear pipeline: pack, infer, Morse, trivial connection, and area-weighted angle error in degrees. The image contains no dataset and no weights. It copies `quadwild/cross_to_quad.py` and does not run `cmake -S quadwild`. During `docker build` it clones the URLs in `demo/quadwild-pins.txt` and installs that QuadWild at `/usr/local/bin/quadwild`. The QuadWild tree is not stored in this repository. `--quad` writes `quad.obj`. The commands below omit `--quad`.

## Build

From the repository root, after the two TTK packages and the wheels are on disk. Download steps are [`third_party/README.md`](third_party/README.md). Those files are ignored by Git.

```bash
docker build -f demo/Dockerfile -t lss-gear-demo .
```

The build clones `demo/quadwild-pins.txt`. A host checkout, outside this repository:

```bash
sh demo/fetch_quadwild.sh /tmp/quadwild-src
```

## Run

Replace every placeholder with your path. `--evaluate` and `--weights` are required. Omitting either exits 2.

```bash
docker run --rm \
  -v /path/to/obj:/data/obj:ro \
  -v /path/to/cross_align:/data/gt:ro \
  -v /path/to/op_cache:/data/op:ro \
  -v /path/to/feat:/data/feat:ro \
  -v /path/to/mesh:/data/mesh:ro \
  -v /path/to/weights.pth:/data/weights.pth:ro \
  -v /path/to/output:/output \
  lss-gear-demo \
  --evaluate /data/obj \
  --weights /data/weights.pth \
  --obj-dir /data/obj \
  --cross-align /data/gt \
  --op-cache /data/op \
  --feat /data/feat \
  --mesh-npz /data/mesh \
  --out /output
```

`--feat` must contain `hks/`. Morse persistence defaults to `1e-3` (`--smooth`).

`--quad` writes `/output/<sample>/quad.obj` from that sample's `geodesic.vtk` and `cross_align.vtk`. One existing sample:

```bash
docker run --rm --entrypoint python3 \
  -v /path/to/sample:/sample:ro \
  -v /path/to/quad-out:/out \
  lss-gear-demo \
  /opt/lss/demo/quad_from_fields.py \
  --sample /sample \
  --quad /out/quad.obj
```

`/sample` is read-only. Write `quad.obj` to the separate `/out` directory.

Without Docker, point the three binaries at existing executables and call the same script:

```bash
export SINGLEARN_BIN_MORSE=/path/to/morse_min_extraction
export SINGLEARN_BIN_TC=/path/to/index_prescription
export SINGLEARN_BIN_ALIGN=/path/to/cross_align_to_boundary

python demo/run_gear_demo.py \
  --evaluate /path/to/obj \
  --weights /path/to/weights.pth \
  --obj-dir /path/to/obj \
  --cross-align /path/to/cross_align \
  --op-cache /path/to/op_cache \
  --feat /path/to/feat \
  --mesh-npz /path/to/mesh
```

## Inputs

| Split | Weights | Ground-truth cross field | Meshes |
| --- | --- | --- | --- |
| Gear-A | `train/2_7/6/diffusion/k_ring/saved_models/SingularityIndexNet_8_128_hks_Cri_GeodesicRel_GeodesicC2Rel_CrossEntropy_1.0_0.0_1.0_Epo_100_Opt_Adam_0.0001_Sche_20_0.5/model_100.pth` | `dataset/2_7/predict/6/cross_align` | `dataset/2_7/predict/step_vtk_0.005_0.02_patch_4` |
| Gear-B | `train/2_7/7/diffusion/k_ring/saved_models/SingularityIndexNet_8_128_hks_Cri_GeodesicRel_GeodesicC2Rel_CrossEntropy_1.0_0.0_1.0_Epo_100_Opt_Adam_0.0001_Sche_20_0.5/model_100.pth` | `dataset/2_7/predict/7/cross_align` | `dataset/2_7/predict/step_vtk_0.005_0.02_patch_4` |

For both splits, `op_cache`, `feat`, and `mesh` are `dataset/2_7/predict/npz/op_cache`, `dataset/2_7/predict/npz/feat`, and `dataset/2_7/predict/npz/mesh`. Keep the Gear-A weights with the Gear-A ground-truth directory, and the Gear-B weights with the Gear-B ground-truth directory.

The 100 test inputs and the two `model_100.pth` files are in `lss-gear-test.tar`, which is not in this Git repository. Download it from <https://drive.google.com/file/d/115gzwe1EM1ebaraP0n9I8RoqNy9Dt8PG/view?usp=drive_link>. Checksums are [`data/gear/MD5SUMS`](../data/gear/MD5SUMS). The run command is [`docs/gear-data.md`](../docs/gear-data.md).

## Output

`angles.txt` lists one sample name and one angle in degrees per line. Each sample directory contains `geodesic.vtk`, `index.vtk`, `singularity.vtk`, `cross.vtk`, `cross_align.vtk`, and `angle_<degrees>.vtk`. With `--quad`, the sample directory also contains `quad.obj`.
