# angle-eval

Area-weighted mean angle, in degrees, between a predicted cross field and a ground-truth cross field on a triangle mesh. The public entry takes gear triangle meshes and cross-field VTK. It does not write a quad mesh.

This directory does not train a network. If you have singularities but no cross-field VTK, reconstruct the field with `trivial-connection/` first.

## Dependencies

```bash
pip install -e .
```

Dependencies: `numpy`, `libigl`, `meshio`, `tqdm`. No PyTorch. Paths come from the command line. Omitting `--gt`, `--pred`, or `--mesh` exits non-zero.

## Inputs

| Input | Format | Layout |
|---|---|---|
| `--mesh` | `.npz` | `verts` and `faces` |
| `--gt` / `--pred` | ASCII VTK | Five points per face: center, end of arm \(u\), end of arm \(v\), end of \(-u\), end of \(-v\). This matches `separate_ff(..., k=5)` |

From a gear OBJ:

```bash
python - <<'PY'
import numpy as np
import igl
verts, faces = igl.read_triangle_mesh("gear.obj")
np.savez("gear.npz", verts=verts, faces=faces)
PY
```

## Measure

1. Take the two arms from VTK vertices with stride 5.
2. Because of 4-fold symmetry, average the angles of both arm pairings and keep the smaller one. Rotations by integer multiples of 90° are not extra error.
3. If the field count equals the face count, weight by `igl.doublearea`. If it equals the vertex count, weight by the Voronoi masses from `igl.massmatrix`.
4. Multiply the weighted mean by 180 to get degrees.
5. Write a VTK with cell or point attribute `angle_error`. The file name is `{--error prefix}_{mean:.4f}.vtk`.

On the fixtures, an identical pair must have absolute mean error below `1e-6` degrees. The 45° rotation must have area-weighted mean 45 degrees.

## One gear field

```bash
python measure_angle_loss_vtk.py \
  --gt /path/to/gear/gt_crossfield.vtk \
  --pred /path/to/gear/pred_crossfield.vtk \
  --mesh /path/to/gear/gear.npz \
  --error /path/to/out/gear_angle_error
```

Stdout prints the mean angle in degrees and the script writes `/path/to/out/gear_angle_error_<mean>.vtk`.

## Directory batch

Error VTK files are written to `PRED_error`. Each `*.vtk` in `PRED` matches a VTK of the same name under `--gt` and an `.npz` of the same stem under `--mesh`.

```bash
python measure_angle_loss_vtk_batch.py \
  --gt /path/to/gear/gt_vtk_dir \
  --pred /path/to/gear/pred_vtk_dir \
  --mesh /path/to/gear/mesh_npz_dir \
  --n 12
```

Stdout includes `Mean` and the directory-wide mean angle in degrees.

## Fixture

`fixtures/` is a unit square split into two triangles. `mesh.npz` has `verts` and `faces`. `gt.vtk` is an in-face orthogonal cross field. `pred.vtk` is that field rotated 45° about the face normal. The two faces have equal area, so the area-weighted mean is 45 degrees.

```bash
python measure_angle_loss_vtk.py \
  --gt fixtures/gt.vtk \
  --pred fixtures/pred.vtk \
  --mesh fixtures/mesh.npz \
  --error ./out/angle_eval_fixture
```

Using `fixtures/gt.vtk` for both `--gt` and `--pred` gives a mean near 0 (absolute difference below `1e-6` degrees).

```bash
python measure_angle_loss_vtk_batch.py \
  --gt fixtures/batch/gt \
  --pred fixtures/batch/pred \
  --mesh fixtures/batch/mesh \
  --n 1
```

This writes VTK files with `angle_error` under `fixtures/batch/pred_error/` and logs `Mean`.

Regenerate the fixtures:

```bash
python fixtures/make_fixtures.py
```
