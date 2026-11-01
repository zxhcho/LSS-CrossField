# trivial-connection

Trivial-connection cross fields and boundary alignment. Input is a triangle OBJ and a singularity VTK with integer indices. Output is a cross-field VTK with two arms per face.

## Dependencies

- CMake ≥ 3.16 and a C++17 compiler
- `file-io/CMakeLists.txt` in this repository
- FetchContent from public Git: Eigen 3.4.0 (GitLab), libigl v2.4.0 (GitHub), Directional v2.0.0 (GitHub), spdlog, CLI11
- CMake forces `LIBIGL_COPYLEFT_COMISO=OFF`. If target `igl_copyleft::comiso` appears, configure fails

Dependencies are fetched from GitHub or GitLab over HTTPS. Paths come from the CLI or environment variables. There is no default path to one home directory.

## Build

```bash
cmake -S . -B build -DLIBIGL_COPYLEFT_COMISO=OFF
cmake --build build -j
```

Binaries in `build/bin/`:

| Binary | Role | Flags |
|---|---|---|
| `index_prescription` | Least-squares / KKT trivial connection. This is what the Python wrapper calls | `--mesh` `--sing` `--cross`; optional `--planar` (default 1), `--method` (default `ls`) |
| `singularity_to_cross_with_multi_boundary` | `index_prescription_with_multi_boundary_constraint` | `--mesh` `--sing` `--cross` |
| `cross_align_to_boundary` | Global rotation in 0°–89° that aligns boundary edges with field arms | `--tri` `--cross` `--align` |

If neither `lss::file_io` nor `zjucad::file_io` exists, CMake runs `add_subdirectory(${CMAKE_CURRENT_LIST_DIR}/../file-io file-io)`.

## Poincaré–Hopf check

Before the solver, `index_prescription` and `singularity_to_cross_with_multi_boundary` check the vertex index vector.

- **Closed surface** (`n_loops = 0`): require `sum(k) = 4 * chi`, with `chi = V - E + F`. On failure the cross-field file is not written, the process exits 1, and stderr reports the Poincaré–Hopf check.
- **Mesh with boundary** (`n_loops > 0`): no Poincaré–Hopf gate. The solver runs. The relaxation `‖∑k − 4χ‖ ≤ 4 n_loops` is not used.

Closed illegal fixture: `fixtures/tetrahedron.obj` plus `fixtures/tetrahedron_illegal.vtk` (tetrahedron `chi=2`, `4*chi=8`, fixture index sum 1).

```bash
cmake --build build -j
bash tests/test_ph_gate.sh build/bin/index_prescription fixtures
```

Expected: non-zero exit, and the `--cross` file does not exist.

## Comparison

Cross-field vertex coordinates must match within absolute error **1e-6**. The comparison script looks for an external `index_prescription` via `FRAMEFIELD_TO_QUAD_INDEX_PRESCRIPTION` or `SINGLEARN_BIN_TC_ORIGINAL`. If it does not find one, it runs the LSS binary twice.

Fixture: `fixtures/disk.obj` (square, two triangles, one boundary) and `fixtures/disk_legal.vtk` (index +4 on vertex 0). The mesh has a boundary, so the Poincaré–Hopf check is skipped.

```bash
export SINGLEARN_BIN_TC="$PWD/build/bin/index_prescription"
python3 scripts/compare_original.py
```

## Batch

```bash
export SINGLEARN_BIN_TC=/path/to/index_prescription
export SINGLEARN_BIN_ALIGN=/path/to/cross_align_to_boundary

python3 scripts/cross_from_singularity_multi_boundary.py \
  --mesh /path/to/tri_obj_dir \
  --sing /path/to/sing_vtk_dir \
  --cross /path/to/cross_out_dir
```

Aligned fields go to `{--cross}_align/`. If `SINGLEARN_BIN_TC` or `SINGLEARN_BIN_ALIGN` is unset, the exit code is 2 and both names are printed:

```bash
env -u SINGLEARN_BIN_TC -u SINGLEARN_BIN_ALIGN \
  python3 scripts/cross_from_singularity_multi_boundary.py \
  --mesh /path/to/tri --sing /path/to/sing --cross /path/to/cross
```

## One file

```bash
cmake -S trivial-connection -B trivial-connection/build -DLIBIGL_COPYLEFT_COMISO=OFF
cmake --build trivial-connection/build -j

export SINGLEARN_BIN_TC="$PWD/trivial-connection/build/bin/index_prescription"
export SINGLEARN_BIN_ALIGN="$PWD/trivial-connection/build/bin/cross_align_to_boundary"

"$SINGLEARN_BIN_TC" \
  --mesh /path/to/gear.obj \
  --sing /path/to/gear_sing.vtk \
  --cross /path/to/gear_cross.vtk

"$SINGLEARN_BIN_ALIGN" \
  --tri /path/to/gear.obj \
  --cross /path/to/gear_cross.vtk \
  --align /path/to/gear_cross_align.vtk
```

Replace the OBJ and singularity VTK with your mesh and singularities.
