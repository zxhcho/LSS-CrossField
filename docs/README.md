# docs

Commands for the compound-gear pipeline. This directory is not a build target.

Run the commands in `docs/pipeline.md` from the repository root.

Steps 1–6 are included. Optional QuadWild quad extraction is included and off by default. It does not curl-reduce, rotate, or scale the cross field. `models/gear/` has no `.pt` file. `results/gear/` has no result files.

Executables live in `gear/`, `supervision-fields/`, `neural-net/`, `morse/`, `trivial-connection/`, `angle-eval/`, and `quadwild/`.

## Entry

Step-by-step commands: [`pipeline.md`](pipeline.md).

Reproduction, including the recorded 100-sample angle tables: [`reproduce.md`](reproduce.md). Chinese text of that procedure: [`reproduce.zh-CN.md`](reproduce.zh-CN.md).

The 100 test inputs and the angle table: [`gear-data.md`](gear-data.md). The binaries are not in Git. Checksums are [`../data/gear/MD5SUMS`](../data/gear/MD5SUMS). The per-sample angles are [`reference/gear-ab-angles.tsv`](reference/gear-ab-angles.tsv).

Angle-eval fixture (`pip install -e angle-eval/` first):

```bash
python angle-eval/measure_angle_loss_vtk.py \
  --gt angle-eval/fixtures/gt.vtk \
  --pred angle-eval/fixtures/pred.vtk \
  --mesh angle-eval/fixtures/mesh.npz \
  --error ./out/angle_eval_fixture
```

Geodesic fixture (`pip install -e supervision-fields/` first):

```bash
python supervision-fields/npz_geodesic.py \
  --tri supervision-fields/fixtures/tri \
  --sing supervision-fields/fixtures/sing \
  --geodesic ./out/geodesic
```

`gear/` has no `fixtures/` directory. Gear generation is step 1 of `docs/pipeline.md` and `gear/README.md`.
