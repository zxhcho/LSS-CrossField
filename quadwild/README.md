# quadwild

Optional quad extraction. This directory is the entry in this repository. It is not the upstream QuadWild source tree.

The method is [quadwild-bimdf](https://github.com/cgg-bern/quadwild-bimdf) commit `e722c7e961982cf61db7c10812329dd0fc7d60df`. Clone that tree outside this repository:

```bash
sh demo/fetch_quadwild.sh /tmp/quadwild-src
```

`demo/quadwild-pins.txt` lists the URLs and commits. `demo/Dockerfile` runs the same script during the image build. This directory does not fetch or compile that tree.

The Python entry copies each face's first cross-field arm unchanged into a QuadWild `.rosy` file and calls the binary named by `SINGLEARN_BIN_QUADWILD`. It does not rotate, scale, or curl-reduce the field.

**Off unless `SINGLEARN_BIN_QUADWILD` is set.** `cmake -S quadwild -B quadwild/build` only installs `cross_to_quad.py`. Project code in this directory is MIT. Upstream QuadWild is **GPLv3**.

## Default (off)

```bash
python3 quadwild/cross_to_quad.py --tri <mesh.obj> --cross <cross.vtk> --quad <quad.obj>
```

If `SINGLEARN_BIN_QUADWILD` is unset, the exit code is **2** and stderr names that variable.

```bash
env -u SINGLEARN_BIN_QUADWILD \
  python3 quadwild/cross_to_quad.py --tri mesh.obj --cross field.vtk --quad out.obj
```

```bash
cmake -S quadwild -B quadwild/build
```

## Enable QuadWild (GPLv3, external)

Clone the commits in `demo/quadwild-pins.txt` outside this repository, then point `SINGLEARN_BIN_QUADWILD` at the `quadwild` executable:

```bash
sh demo/fetch_quadwild.sh /tmp/quadwild-src
```

The cross field VTK uses 5 points per face: center, center+arm1, center+arm2, center−arm1, center−arm2. The `.rosy` file stores arm1 only, because QuadWild's format is one vector per face and a 4-direction cross. The three components are the stored differences. They are not normalized.

At bimdf commit `e722c7e961982cf61db7c10812329dd0fc7d60df`, a `.rosy` argument makes `remeshAndField` skip `BatchProcess`, which is the function that calls `SmoothField` and remeshes. `Load4ROSY` then sets `PD1` to the stored vector, sets `PD2` to `PD1 × N`, and normalizes both. `OrientDirectionFaceCoherently` only flips the sign of `PD2` when `PD1 × PD2` points against the face normal. It does not rotate `PD1`. Quad size uses the average edge length times `scaleFact`, not the arm length. The gear cross-field VTK stores a display arm: `trivial-connection/apps/singularity_to_cross_with_multi_boundary.cpp` normalizes the computed cross and multiplies both arms by `0.3 * avgEdgeLength`. The kept quad file is the one after `MultiCostraintSmooth`.

The setup file is:

```
do_remesh 0
sharp_feature_thr 35
alpha 0.02
scaleFact 1
```

`do_remesh 0` keeps the input triangulation, so the `.rosy` face count matches the OBJ. If the counts differ, the exit code is 1, stderr contains `face_count`, and QuadWild is not started. A zero arm exits 1 with stderr `zero_arm`, and QuadWild is not started.

```bash
export SINGLEARN_BIN_QUADWILD=/path/to/quadwild
python3 quadwild/cross_to_quad.py \
  --tri <mesh.obj> \
  --cross <cross.vtk> \
  --quad <quad.obj>
```

The entry calls `quadwild <mesh> 3 <setup.txt> <field.rosy>`. The `3` tells bimdf to run through quadrangulation. Build with `-DQUADRETOPOLOGY_WITH_GUROBI=OFF` and `-DSATSUMA_ENABLE_BLOSSOM5=OFF`.

QuadWild's exit code is kept. After a zero exit, the entry copies `<stem>_quadrangulation_smooth.obj` or `<stem>_rem_quadrangulation_smooth.obj` onto `--quad`. Every face must have 4 vertices and the face count must be at least 1. Otherwise the exit code is 1 and stderr contains `non_quad_face`.

Side files (`<quad-stem>_tri.obj`, `.rosy`, `_setup.txt`, and QuadWild's other outputs) are written in the `--quad` directory, not beside the source mesh.

`pip install -e quadwild/` adds `lss-cross-to-quad`, which reads the same variable.

## Flags

| Flag | Role |
|---|---|
| `--tri` | Input triangle OBJ (required) |
| `--cross` | Input cross-field VTK, 5 points per face (required) |
| `--quad` | Output quad OBJ (required) |

## Failure markers

| stderr | When |
|---|---|
| `SINGLEARN_BIN_QUADWILD` | Variable unset or not a file. Exit code 2 |
| `face_count` | VTK face count and OBJ face count differ. QuadWild is not started |
| `zero_arm` | A first arm is `(0, 0, 0)`. QuadWild is not started |
| `non_quad_face` | No QuadWild quad file, or a face does not have 4 vertices |

## Copyleft

- QuadWild is **GPLv3**. Its tree is not stored in this repository. The commits and URLs are `demo/quadwild-pins.txt`. GitHub commits use `github.com`. OpenMesh, three cmake-library checkouts, CoMISo, CoMISo Base, and Eigen are not on GitHub: OpenMesh, CoMISo, and cmake-library are at `gitlab.vci.rwth-aachen.de:9000`, and Eigen is at `https://gitlab.com/libeigen/eigen`.
- This CMake project does not fetch or compile that tree. See `THIRD_PARTY.md`.
