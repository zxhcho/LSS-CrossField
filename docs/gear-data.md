# Gear cases and full angle table

Three samples, plus the two `model_100.pth` checkpoints those samples share, are in [`data/gear/cases/`](../data/gear/cases/). The `.obj`, `.npz`, `.vtk`, and `.pth` files there are Git LFS objects. Their total size is 64,048,384 bytes. The selection rule is [`data/gear/cases/README.md`](../data/gear/cases/README.md).

The recorded result for all 100 samples is [`reference/gear-ab-angles.tsv`](reference/gear-ab-angles.tsv): sample name, Gear-A degrees, Gear-B degrees. [`reference/gear-a-angles.txt`](reference/gear-a-angles.txt) and [`reference/gear-b-angles.txt`](reference/gear-b-angles.txt) contain the same decimals, one split per file and with no header. The inputs for the other 97 samples are not in this repository. `demo/out/` stays outside Git.

After clone, run `git lfs pull` if those 20 files are still LFS pointer text. Then, from the repository root:

```bash
CASES="$PWD/data/gear/cases"
mkdir -p demo/out/cases-gear-A

python3 demo/run_gear_demo.py \
  --evaluate "$CASES/obj" \
  --weights "$CASES/weights/gear-a-model_100.pth" \
  --obj-dir "$CASES/obj" \
  --cross-align "$CASES/cross_align/gear-a" \
  --op-cache "$CASES/op_cache" \
  --feat "$CASES/feat" \
  --mesh-npz "$CASES/mesh" \
  --out demo/out/cases-gear-A \
  --smooth 1e-3
```

Gear-B uses `--weights "$CASES/weights/gear-b-model_100.pth"`, `--cross-align "$CASES/cross_align/gear-b"`, and `--out demo/out/cases-gear-B`.

Compare `demo/out/cases-gear-A/angles.txt` with `data/gear/cases/expected-gear-a.txt` by the absolute bound of `1e-4` degrees in [`reproduce.md`](reproduce.md) section 3.9. The reference side has 3 lines. Gear-B uses `data/gear/cases/expected-gear-b.txt` and `demo/out/cases-gear-B/angles.txt`.

The same directories can be mounted into `lss-gear-demo`. `.dockerignore` excludes `data/gear/cases/`, so the image does not contain these files.

中文：三个样本以及它们共用的两份 `model_100.pth` 在 [`data/gear/cases/`](../data/gear/cases/)。其中 `.obj`、`.npz`、`.vtk`、`.pth` 由 Git LFS 存储，合计 64,048,384 字节。挑选规则在 [`data/gear/cases/README.md`](../data/gear/cases/README.md)。100 个样本的记录表是 [`reference/gear-ab-angles.tsv`](reference/gear-ab-angles.tsv)，列为样本名、Gear-A 角度、Gear-B 角度。[`reference/gear-a-angles.txt`](reference/gear-a-angles.txt) 与 [`reference/gear-b-angles.txt`](reference/gear-b-angles.txt) 是同一组十进制数，每个文件一个分组，没有表头。其余 97 个样本的输入不在本仓库。`demo/out/` 留在 Git 之外。克隆后若这 20 个文件仍是 LFS 指针文本，先执行 `git lfs pull`。上面的命令在仓库根目录运行。Gear-B 改用 `weights/gear-b-model_100.pth`、`cross_align/gear-b` 和 `demo/out/cases-gear-B`。Gear-A 的新表与 `data/gear/cases/expected-gear-a.txt` 比较，绝对界限是 `1e-4` 度；Gear-B 对 `expected-gear-b.txt`。
