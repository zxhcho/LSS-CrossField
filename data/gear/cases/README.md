# Three Gear-A / Gear-B cases

This directory holds the inputs for three samples from the 100-sample angle table. Git LFS stores the `.obj`, `.npz`, `.vtk`, and `.pth` files. `names.txt`, `expected-gear-a.txt`, `expected-gear-b.txt`, and `SHA256SUMS` are ordinary Git text.

The 20 binary files total 64,048,384 bytes. `SHA256SUMS` lists their SHA256 values. From this directory:

```bash
sha256sum -c SHA256SUMS
```

## Selection

The pool is the 98 samples in [`docs/reference/gear-a-angles.txt`](../../../docs/reference/gear-a-angles.txt) whose Gear-A angle is below 10 degrees. The pool excludes:

| Sample | Gear-A degrees |
|---|---|
| `00069_10_10_0.7840_7_45` | `21.650810244810696` |
| `00098_16_10_0.7958_174_111` | `20.025386640984333` |

The pool is sorted by Gear-A angle ascending, then by sample name ascending. For percentage `p` and pool size `N = 98`, the 1-based nearest rank is `ceil(p/100*N)`.

| Percentile | Rank | Sample | Gear-A degrees | Gear-B degrees |
|---|---|---|---|---|
| 25 | 25 | `00002_10_4_0.7488_129_340` | `0.8060393438822793` | `0.6553079561797777` |
| 50 | 49 | `00063_12_4_0.7434_107_73` | `1.0081967527639841` | `0.8805879739731746` |
| 75 | 74 | `00044_14_4_0.7420_186_35` | `1.2491649820023303` | `0.9312456248790958` |

`demo/run_gear_demo.py` sorts OBJ stems lexicographically, so `expected-gear-a.txt` and `expected-gear-b.txt` list `00002`, then `00044`, then `00063`. Those lines are copied from the 100-line reference files.

The three sample names have inner tooth count 4. Outer tooth counts are 10, 12, and 14. That tooth pattern is a consequence of sorting by Gear-A angle. The rule above does not select on tooth count.

The same three meshes are used for Gear-A and Gear-B. The splits differ in `cross_align/` and in the weight file.

## Layout

| Path | Demo argument |
|---|---|
| `obj/` | `--obj-dir` and `--evaluate` |
| `cross_align/gear-a/` | `--cross-align` for Gear-A |
| `cross_align/gear-b/` | `--cross-align` for Gear-B |
| `op_cache/` | `--op-cache` |
| `feat/` | `--feat`. This directory contains `hks/` |
| `mesh/` | `--mesh-npz` |
| `weights/gear-a-model_100.pth` | `--weights` for Gear-A |
| `weights/gear-b-model_100.pth` | `--weights` for Gear-B |

`weights/gear-a-model_100.pth` is a byte copy of `train/2_7/6/diffusion/k_ring/saved_models/SingularityIndexNet_8_128_hks_Cri_GeodesicRel_GeodesicC2Rel_CrossEntropy_1.0_0.0_1.0_Epo_100_Opt_Adam_0.0001_Sche_20_0.5/model_100.pth`. `weights/gear-b-model_100.pth` is the same relative path under `train/2_7/7/`.

The other 97 samples' inputs are not in this repository. The recorded 100-sample table is [`docs/reference/gear-ab-angles.tsv`](../../../docs/reference/gear-ab-angles.tsv). A run writes under `demo/out/`, which `.gitignore` ignores.

The run command is [`docs/gear-data.md`](../../../docs/gear-data.md).
