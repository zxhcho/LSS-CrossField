# Gear test inputs

This directory does not contain `.obj`, `.npz`, `.vtk`, or `.pth` files.

`MD5SUMS` lists the 602 members of `lss-gear-test.tar`. Those members total 1,812,819,808 bytes. The archive is 1,813,340,160 bytes and its MD5 is `8db84ea9fce08d486ff162cead670956`, also written in `lss-gear-test.tar.md5`. The archive is not in this Git repository. Download it from <https://drive.google.com/file/d/115gzwe1EM1ebaraP0n9I8RoqNy9Dt8PG/view?usp=drive_link>.

The archive root is `lss-gear-test/`. Paths below are relative to that directory.

| Path | Files | Bytes | Demo argument |
|---|---:|---:|---|
| `obj/` | 100 | 74,927,103 | `--obj-dir` and `--evaluate` |
| `cross_align/gear-a/` | 100 | 401,037,792 | `--cross-align` for Gear-A |
| `cross_align/gear-b/` | 100 | 401,039,121 | `--cross-align` for Gear-B |
| `op_cache/` | 100 | 638,644,011 | `--op-cache` |
| `feat/hks/` | 100 | 60,006,824 | `--feat` is `feat/`. That directory contains `hks/` |
| `mesh/` | 100 | 226,532,195 | `--mesh-npz` |
| `weights/gear-a-model_100.pth` | 1 | 5,316,381 | `--weights` for Gear-A |
| `weights/gear-b-model_100.pth` | 1 | 5,316,381 | `--weights` for Gear-B |

The 100 sample names are the names in [`docs/reference/gear-a-angles.txt`](../../docs/reference/gear-a-angles.txt). Each name has one file in every directory above. Train and evaluate meshes are not in the archive.

The recorded angle for each sample is only in [`docs/reference/`](../../docs/reference/). `gear-a-angles.txt` and `gear-b-angles.txt` have 100 lines and no header: sample name, one space, degrees. That is the same order `demo/run_gear_demo.py` writes `angles.txt`. `gear-ab-angles.tsv` has the header `name`, `gear_a_deg`, `gear_b_deg`, then the same 100 rows. Compare `demo/out/gear-A/angles.txt` with `docs/reference/gear-a-angles.txt`, and `demo/out/gear-B/angles.txt` with `docs/reference/gear-b-angles.txt`. The absolute bound is `1e-4` degrees, stated in [`docs/reproduce.md`](../../docs/reproduce.md) section 3.9.

`weights/gear-a-model_100.pth` is a byte copy of the fold-6 `model_100.pth` named in [`docs/reproduce.md`](../../docs/reproduce.md) section 3.4. `weights/gear-b-model_100.pth` is the fold-7 file of the same coefficient triple `1.0_0.0_1.0`.

After extracting the archive:

```bash
cd lss-gear-test
md5sum -c MD5SUMS
```

The run command is [`docs/gear-data.md`](../../docs/gear-data.md).
