# morse

Extract local minima of a predicted geodesic field with a discrete Morse–Smale complex. The persistence threshold defaults to `1e-2`. Integer indices are then assigned by nearest neighbor.

This directory does not train a network, solve a trivial connection, or vendor TTK.

## Dependencies

- **TTK** (Topology ToolKit) and its VTK backend are not shipped here. Ubuntu install: [TTK Install (Ubuntu 22.04)](https://topology-tool-kit.github.io/installation-ubuntu-22.04.html). CMake: [TTK C++ tutorials](https://topology-tool-kit.github.io/tutorials.html#vtkc++).
- `file-io/` writes VTK. If `lss::file_io` / `zjucad::file_io` does not exist yet, CMake runs `add_subdirectory(../file-io file-io)`.
- Eigen3, spdlog, and CLI11: `find_package` first. If missing, CMake fetches Eigen from GitLab `libeigen/eigen`, spdlog from GitHub `gabime/spdlog`, and CLI11 from GitHub `CLIUtils/CLI11`.
- Python batch tools: `numpy`, `scikit-learn`, `tqdm`. No PyTorch.

`LSS_WITH_MORSE` defaults to `ON`. TTK is required. Without TTK, `cmake -S morse -B morse/build` fails at `find_package(TTKBase REQUIRED)` and `find_package(TTKVTK REQUIRED)`. Pass `-DLSS_WITH_MORSE=OFF` to skip the Morse library and executables.

## Build

From the repository root:

```bash
cmake -S morse -B morse/build -DLSS_WITH_MORSE=ON
cmake --build morse/build
```

If conda VTK 9.0 and a system VTK are both installed, and TTK was built against the system VTK:

```bash
cmake -S morse -B morse/build -DLSS_WITH_MORSE=ON -DVTK_DIR=/usr/lib/cmake/vtk
```

Outputs:

- `morse/build/bin/morse_min_extraction`
- `morse/build/bin/morse_min_extraction_with_index`

Both binaries take `--curl`, `--sing`, `--prop` (default `curl`), `--smooth` (default `0.01`, that is `1e-2`), and `--threshold` (default `0.1`). If `--smooth` is omitted, the log contains `persistence 1e-2`.

Index assignment is done by the Python script below.

To skip the Morse targets:

```bash
cmake -S morse -B morse/build -DLSS_WITH_MORSE=OFF
```

## Python batch

If `SINGLEARN_BIN_MORSE` is unset, the scripts exit non-zero and print that name on stderr. The variable is a binary path or a directory containing the two executables. There is no fallback path.

```bash
export SINGLEARN_BIN_MORSE=/path/to/morse/build/bin/morse_min_extraction

python morse/cross_singularity_min.py --curl /path/to/geodesic_vtk_dir
```

If `--smooth` is omitted, stdout contains `persistence 1e-2`. The output directory defaults to `<curl>_sing`. Override it with `--sing`. `--prop` defaults to `geodesic`.

Nearest-neighbor index assignment does not call the Morse binary, but it still reads `SINGLEARN_BIN_MORSE`:

```bash
export SINGLEARN_BIN_MORSE=/path/to/morse/build/bin
python morse/cross_singularity_index.py \
  --sing /path/to/minima_vtk_dir \
  --index /path/to/index_vtk_dir
```

The output directory defaults to `<sing>_index`.

```bash
python -m pip install -e morse/
lss-cross-singularity-min --curl /path/to/geodesic_vtk_dir
```
