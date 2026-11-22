# Gear test inputs and the 100-sample angle table

The 100 test meshes, the files `demo/run_gear_demo.py` requires beside each mesh, and the two `model_100.pth` checkpoints are packed as `lss-gear-test.tar`. That archive is not in this Git repository. Download it from <https://drive.google.com/file/d/115gzwe1EM1ebaraP0n9I8RoqNy9Dt8PG/view?usp=drive_link>. Member checksums are [`data/gear/MD5SUMS`](../data/gear/MD5SUMS). The archive checksum is [`data/gear/lss-gear-test.tar.md5`](../data/gear/lss-gear-test.tar.md5). Counts and the directory layout are [`data/gear/README.md`](../data/gear/README.md).

The recorded angle for each of these 100 samples is only in [`reference/gear-ab-angles.tsv`](reference/gear-ab-angles.tsv): sample name, Gear-A degrees, Gear-B degrees. [`reference/gear-a-angles.txt`](reference/gear-a-angles.txt) and [`reference/gear-b-angles.txt`](reference/gear-b-angles.txt) contain the same decimals, one split per file and with no header. Each line is a sample name, one space, and degrees, in the same order `demo/run_gear_demo.py` writes `angles.txt`. `demo/out/` stays outside Git.

Extract the archive, then from the repository root:

```bash
TEST=/path/to/lss-gear-test
cd "$TEST" && md5sum -c MD5SUMS
cd /path/to/LSS
mkdir -p demo/out/gear-A

python3 demo/run_gear_demo.py \
  --evaluate "$TEST/obj" \
  --weights "$TEST/weights/gear-a-model_100.pth" \
  --obj-dir "$TEST/obj" \
  --cross-align "$TEST/cross_align/gear-a" \
  --op-cache "$TEST/op_cache" \
  --feat "$TEST/feat" \
  --mesh-npz "$TEST/mesh" \
  --out demo/out/gear-A \
  --smooth 1e-3
```

Gear-B uses `--weights "$TEST/weights/gear-b-model_100.pth"`, `--cross-align "$TEST/cross_align/gear-b"`, and `--out demo/out/gear-B`.

`demo/run_gear_demo.py` sorts stems lexicographically. The names `00000` through `00099` are already in that order. Compare `demo/out/gear-A/angles.txt` with `docs/reference/gear-a-angles.txt` by the absolute bound of `1e-4` degrees in [`reproduce.md`](reproduce.md) section 3.9. The reference file has 100 lines. Gear-B uses `docs/reference/gear-b-angles.txt` and `demo/out/gear-B/angles.txt`.

The same directories can be mounted into `lss-gear-demo`. The archive is outside the Git tree, so `docker build` does not copy it.

中文：100 个测试网格、`demo/run_gear_demo.py` 对每个网格还要求的 `cross_align`、`op_cache`、`feat/hks`、`mesh`，以及两份 `model_100.pth`，打成 `lss-gear-test.tar`。这个包不在本 Git 仓库里。下载地址是 <https://drive.google.com/file/d/115gzwe1EM1ebaraP0n9I8RoqNy9Dt8PG/view?usp=drive_link>。包内 602 个文件合计 1,812,819,808 字节，清单是 [`data/gear/MD5SUMS`](../data/gear/MD5SUMS)。tar 文件 1,813,340,160 字节，MD5 是 `8db84ea9fce08d486ff162cead670956`，写在 [`data/gear/lss-gear-test.tar.md5`](../data/gear/lss-gear-test.tar.md5)。目录对照在 [`data/gear/README.md`](../data/gear/README.md)。每个样本的记录角度只在 [`reference/gear-ab-angles.tsv`](reference/gear-ab-angles.tsv)，列为样本名、Gear-A 角度、Gear-B 角度。[`reference/gear-a-angles.txt`](reference/gear-a-angles.txt) 与 [`reference/gear-b-angles.txt`](reference/gear-b-angles.txt) 是同一组十进制数，每个文件一个分组，没有表头，每行是样本名、一个空格、度数，顺序与 `angles.txt` 相同。解压后在 `lss-gear-test/` 里执行 `md5sum -c MD5SUMS`。上面的命令把 `TEST` 设为解压目录，在仓库根目录运行。Gear-B 改用 `weights/gear-b-model_100.pth`、`cross_align/gear-b` 和 `demo/out/gear-B`。Gear-A 的新表与 `docs/reference/gear-a-angles.txt` 比较，绝对界限是 `1e-4` 度，参考侧 100 行；Gear-B 对 `gear-b-angles.txt`。训练集和 evaluate 网格不在这个包里。
