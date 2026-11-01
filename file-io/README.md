# file-io

ASCII VTK 3.0 and cross-field I/O for Morse and trivial connections. Standalone CMake project. Static library `lss::file_io` (alias `zjucad::file_io`). Headers are included as `#include <file_io/...>`. Namespace: `zxh::file_io`. No VTK C++ library. Dependencies are system packages or public HTTPS Git URLs.

## Build

From the repository root:

```bash
cmake -S file-io -B file-io/build
cmake --build file-io/build
./file-io/build/lss_file_io_roundtrip
```

If Eigen is installed, `find_package(Eigen3)` uses it. Otherwise CMake fetches `https://gitlab.com/libeigen/eigen.git` at tag `3.4.0`. No private SSH Git URL is used.

When added as a subdirectory of Morse or trivial connections, tests are off. A top-level configure sets `LSS_FILE_IO_BUILD_TESTS` to ON and builds `lss_file_io_roundtrip`.

## Linking from Morse or trivial connections

If the parent project has not defined `lss::file_io`:

```cmake
if(NOT TARGET lss::file_io)
  add_subdirectory(${CMAKE_CURRENT_LIST_DIR}/../file-io file-io)
endif()
target_link_libraries(your_morse_or_tc_target PRIVATE lss::file_io)
```

Include directories are PUBLIC:

```cpp
#include <file_io/read_vtk.h>
#include <file_io/write_vtk.h>
#include <file_io/ff_io.h>
```

`target_link_libraries(... zjucad::file_io)` is the historical target name.

## Mesh VTK

Read and write ASCII VTK 3.0 `UNSTRUCTURED_GRID`, matching `gear/src/lss_gear/vtk_io.py`:

| Vertices per cell | VTK `CELL_TYPES` |
|---|---|
| 1 | 1 (vertex) |
| 2 | 3 (line) |
| 3 | 5 (triangle) |
| 4 | 9 (quad) |

`write_vtk_with_attribute(path, V, F, P, name)`: `V` is `n×3`, `F` is `cells×k` with `k∈{1,2,3,4}`, `P` is `VectorXd`. `P.size()==n` writes `POINT_DATA`. `P.size()==cells` writes `CELL_DATA`. `read_vtk` / `write_vtk` are meshes without attributes.

After a round trip, vertex coordinates and scalars must differ by at most `1e-9`. Cell indices must match exactly.

## Cross-field VTK (5 points per face)

`save_ff(path, BC, FF1, FF2)` writes 5 vertices and 4 segments per face `i`, the same layout as `write_ff_vtk` in `angle-eval/fixtures/make_fixtures.py`:

```
verts: bc, bc+u, bc+v, bc-u, bc-v
cells: [5i, 5i+1], [5i, 5i+2], [5i, 5i+3], [5i, 5i+4]
```

`load_ff(path, FF1, FF2)` follows `load_ff_vtk` in `angle-eval/vtk_io.py`: `verts[0::5]` is the face center, `u = verts[1::5]-bc`, `v = verts[2::5]-bc`.

Vector round-trip tolerance: absolute difference ≤ `1e-9`.
