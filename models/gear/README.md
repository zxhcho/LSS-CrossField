# models/gear

Place downloaded or trained gear weights here, then pass the file to `--weights`.

Expected name: `models/gear/singularity_index.pt`.

This directory does not contain a `.pt`, `.pth`, or `.ckpt` file. The root `.gitignore` ignores those suffixes, with one exception: the two `model_100.pth` files for the three stored cases are Git LFS files at `data/gear/cases/weights/`. See [`docs/gear-data.md`](../../docs/gear-data.md).

```bash
lss-nn --config neural-net/configs/gear.yaml --mode infer \
  --data-root /path/to/npz_dir \
  --weights models/gear/singularity_index.pt \
  --out /path/to/pred_out
```
