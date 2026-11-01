# supervision-fields

Geodesic distance and k-ring index fields from a triangle mesh and a singularity VTK, then a training npz when the network feature cache exists.

- Inputs are gear triangle meshes (an OBJ directory) and singularity VTK. Geodesic and index steps do not depend on a face-scan template.
- Those two steps use only the scientific packages in this directory's `pyproject.toml`. They do not need PyTorch or `neural-net/`.
- Packing reads `feat` written later by `neural-net/`. This directory does not create network features. A missing `op_cache` or `feat` exits non-zero.

## Install

```bash
python -m pip install -e .
```

Without `pip install`, run `python npz_geodesic.py`, `python npz_sing_index.py`, or `python npz_all_diffusion_geodesic_index.py` from this directory and add it to `PYTHONPATH`.

Dependencies: `numpy`, `libigl`, `meshio`, `scikit-learn`, `tqdm`. The geodesic and index commands do not fail because PyTorch is absent.

## Paths

If a CLI path is omitted, the script reads `SINGLEARN_DATA_ROOT`. If that variable is also unset, the exit code is non-zero and stderr prints the missing name.

| Script | CLI | Default under `SINGLEARN_DATA_ROOT` |
|---|---|---|
| `npz_geodesic.py` | `--tri` / `--sing` / `--geodesic` | `tri`, `sing`, `geodesic` |
| `npz_sing_index.py` | `--tri` / `--sing` / `--index` | `tri`, `sing`, `index` |
| `npz_all_diffusion_geodesic_index.py` | `--base` | the variable itself |

`--tri` and `--sing` must already exist. `--geodesic` and `--index` are created if missing.

## Geodesic field

Default `--method exact` (libigl exact geodesic). Use `--method heat` on a degenerate mesh. Default output is VTK. `--files npz` writes npz.

```bash
python npz_geodesic.py \
  --tri /path/to/tri \
  --sing /path/to/sing \
  --geodesic /path/to/geodesic
```

```bash
export SINGLEARN_DATA_ROOT=/path/to/data
python npz_geodesic.py
```

Each `*.obj` in `--tri` matches a `.vtk` of the same stem in `--sing`. The default output is `*.vtk`: geodesic distance from each vertex to the nearest singularity.

Fixture (regular octahedron in this directory):

```bash
python npz_geodesic.py \
  --tri fixtures/tri \
  --sing fixtures/sing \
  --geodesic ./out/geodesic
```

## Index field

Default algorithm `over_sample_index_k_ring`, `--k` default `1`. Each singularity's integer index is assigned to the nearest k mesh vertices. Other vertices are regular (index 0). VTK and index npz store the raw integer. The map `{-2,-1,0,2}→{0,0,1,2}` is not applied here.

```bash
python npz_sing_index.py \
  --tri /path/to/tri \
  --sing /path/to/sing \
  --index /path/to/index \
  --k 1
```

```bash
python npz_sing_index.py \
  --tri /path/to/tri \
  --sing /path/to/sing \
  --index /path/to/index \
  --files npz
```

```bash
python npz_sing_index.py \
  --tri fixtures/tri \
  --sing fixtures/sing \
  --index ./out/index
```

## Pack

The packer reads `op_cache/`, `feat/hks/`, `geodesic/`, and `index/` under `--base`. The index map `{-2,-1,0,2}→{0,0,1,2}` runs only during packing.

`feat` comes from `neural-net/`. This directory does not invent features and does not call the network. If `--base` lacks `op_cache` or `feat`, the exit code is non-zero and the missing relative path is printed.

```bash
python npz_all_diffusion_geodesic_index.py --base /path/to/data
```

```bash
export SINGLEARN_DATA_ROOT=/path/to/data
python npz_all_diffusion_geodesic_index.py
```

Success writes `$BASE/pack/geodesic_index_diffusion/hks/train/*.npz`.
