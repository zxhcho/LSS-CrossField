# LSS

Public implementation of *Learning Sparse Singularities for Cross Field Design* for compound gears: a network predicts singularities, then trivial connections reconstruct the cross field.

Xiaohu Zhang, Hujun Bao, and Jin Huang. *ACM Transactions on Graphics*, January 2026. DOI: [10.1145/3787520](https://doi.org/10.1145/3787520). The ACM bibliographic record is marked Just Accepted.

Clone this repository on its own. Building and running do not require the OpenSpec CLI.

## Scope

This release covers compound gears only.

## Layout

| Directory | Role | Entry |
|---|---|---|
| `gear/` | Gear geometry and singularity rules A and B | `pip install -e gear/`; `lss-gear-batch --base "$SINGLEARN_DATA_ROOT" --mode train` |
| `supervision-fields/` | Geodesic distance and k-ring index fields | `python supervision-fields/npz_geodesic.py --tri <tri_dir> --sing <sing_dir> --geodesic <out_dir>` |
| `angle-eval/` | Area-weighted cross-field angle error, in degrees | `python angle-eval/measure_angle_loss_vtk.py --gt <gt.vtk> --pred <pred.vtk> --mesh <mesh.npz> --error <prefix>` |
| `file-io/` | VTK I/O used by Morse and trivial connections | `cmake -S file-io -B file-io/build`; link `lss::file_io` |
| `morse/` | Morse–Smale singularity extraction | Install TTK, then `export SINGLEARN_BIN_MORSE=/path/to/morse_min_extraction` and `python morse/cross_singularity_min.py --curl <geodesic_vtk_dir>` |
| `trivial-connection/` | Trivial-connection cross fields | `cmake -S trivial-connection -B trivial-connection/build -DLIBIGL_COPYLEFT_COMISO=OFF`; `python3 trivial-connection/scripts/cross_from_singularity_multi_boundary.py --mesh <tri_dir> --sing <sing_dir> --cross <out_dir>` |
| `quadwild/` | Optional quad extraction. This directory is the entry, not the upstream QuadWild tree. The cross-field arm is copied unchanged | `python3 quadwild/cross_to_quad.py --tri <mesh.obj> --cross <cross.vtk> --quad <quad.obj>`. Requires `SINGLEARN_BIN_QUADWILD`. Does not curl-reduce, scale, or rotate the field. Upstream QuadWild is cloned from the URLs in `demo/quadwild-pins.txt` |
| `neural-net/` | Singularity network | `pip install -e neural-net/`; `lss-nn --config neural-net/configs/gear.yaml --mode train --data-root "$SINGLEARN_DATA_ROOT/pack/geodesic_index_diffusion/hks"` |
| `docs/` | Pipeline commands | `docs/pipeline.md` |
| `demo/` | Docker run from an existing gear evaluate set through angle error | `demo/README.md` |
| `models/gear/` | Where to place public weights | `singularity_index.pt` is not in the repository; see `models/gear/README.md` |
| `results/gear/` | Public result placeholder | No result files yet |

Each directory has its own `README.md`. `models/gear/` records the weight location and does not contain a `.pt` file.

## Steps

Commands and environment variables are in `docs/pipeline.md`. QuadWild stays off unless you set `SINGLEARN_BIN_QUADWILD`.

- Data: `pip install -e gear/`, then `lss-gear-batch --base "$SINGLEARN_DATA_ROOT" --mode train`. Rules A and B are in `gear/README.md`.
- Supervision fields: `python supervision-fields/npz_geodesic.py --tri <tri_dir> --sing <sing_dir> --geodesic <out_dir>` and `python supervision-fields/npz_sing_index.py --tri <tri_dir> --sing <sing_dir> --index <out_dir>`.
- Train: `pip install -e neural-net/`, then `lss-nn --config neural-net/configs/gear.yaml --mode train --data-root "$SINGLEARN_DATA_ROOT/pack/geodesic_index_diffusion/hks"`.
- Infer: `lss-nn --config neural-net/configs/gear.yaml --mode infer --data-root <npz_dir> --weights models/gear/singularity_index.pt --out <out_dir>`.
- Singularities: install TTK, `export SINGLEARN_BIN_MORSE=/path/to/morse_min_extraction`, then `python morse/cross_singularity_min.py --curl <geodesic_vtk_dir>`.
- Cross field: `trivial-connection/README.md`. `export SINGLEARN_BIN_TC="$PWD/trivial-connection/build/bin/index_prescription"` and `export SINGLEARN_BIN_ALIGN="$PWD/trivial-connection/build/bin/cross_align_to_boundary"`.
- Angle error: `python angle-eval/measure_angle_loss_vtk.py --gt <gt.vtk> --pred <pred.vtk> --mesh <mesh.npz> --error <prefix>`.
- Optional quads: `quadwild/README.md`. The demo image clones QuadWild from the URLs in `demo/quadwild-pins.txt` and installs `/usr/local/bin/quadwild`. Pass `--quad` to write `quad.obj`.
- Docker demo: `demo/README.md`.

## Reproduction

Clone-only checks and the 100-sample Gear-A / Gear-B angle tables are in [`docs/reproduce.md`](docs/reproduce.md). The same procedure in Chinese is [`docs/reproduce.zh-CN.md`](docs/reproduce.zh-CN.md). Commands in both files are the English interface of this repository. The per-sample tables are [`docs/reference/gear-a-angles.txt`](docs/reference/gear-a-angles.txt) and [`docs/reference/gear-b-angles.txt`](docs/reference/gear-b-angles.txt). The 100 test inputs and their two checkpoints are not in Git. Download `lss-gear-test.tar` from <https://drive.google.com/file/d/115gzwe1EM1ebaraP0n9I8RoqNy9Dt8PG/view?usp=drive_link>. Checksums are [`data/gear/MD5SUMS`](data/gear/MD5SUMS). The 100-sample angle table is [`docs/reference/gear-ab-angles.tsv`](docs/reference/gear-ab-angles.tsv). Details are [`docs/gear-data.md`](docs/gear-data.md).

## Paths

Scripts take paths from the command line or the variables below. If a required path is missing, the process exits non-zero and prints the missing name. There is no fallback directory.

- `SINGLEARN_DATA_ROOT`
- `SINGLEARN_BIN_MORSE`
- `SINGLEARN_BIN_TC`
- `SINGLEARN_BIN_ALIGN`
- `SINGLEARN_BIN_QUADWILD`

## Citation

```bibtex
@article{10.1145/3787520,
author = {Zhang, Xiaohu and Bao, Hujun and Huang, Jin},
title = {Learning Sparse Singularities for Cross Field Design},
year = {2026},
publisher = {Association for Computing Machinery},
address = {New York, NY, USA},
issn = {0730-0301},
url = {https://doi.org/10.1145/3787520},
doi = {10.1145/3787520},
note = {Just Accepted},
journal = {ACM Trans. Graph.},
month = jan,
keywords = {Neural Network, Cross Field, Quad Mesh, Singularity, Topology, Landmark Detection}
}
```

## License

- Third-party components: `THIRD_PARTY.md` (geargen is Apache-2.0; QuadWild is optional GPLv3 and off by default).
