# 复合齿轮结果的复现步骤

本文说明如何核对本仓库的复合齿轮结果。仓库的源码、命令行、路径和各模块 `README.md` 保持英文。本文是同一套步骤的中文说明。英文文本在 [`reproduce.md`](reproduce.md)。

除代码块另行写明外，命令都在仓库根目录执行。写成 `/path/to/...` 的路径是调用方自己选定的目录。本仓库不填写这个目录。

## 范围

下面规定两项核对。

| 核对 | 机器上必须已经具备的输入 | 记录结果 |
|---|---|---|
| 只使用克隆 | 本 Git 树，以及各小节点名的构建工具 | 第 2 节的夹具数值与退出行为 |
| 角度表，100 个样本 | 本 Git 树，以及从 `lss-gear-test.tar` 解压出的 `lss-gear-test/`。这 602 个文件不在克隆里。逐文件 MD5 在 [`../data/gear/MD5SUMS`](../data/gear/MD5SUMS) | [`reference/gear-a-angles.txt`](reference/gear-a-angles.txt) 与 [`reference/gear-b-angles.txt`](reference/gear-b-angles.txt) 中的 100 个角度 |

角度表这一路做的是推理、Morse 提取、平凡联络（trivial connection）、边界对齐，以及以度为单位的面积加权角度。这一路不提取四边形网格，不调用 QuadWild，也不把 STEP 变成三角网格。

重新执行 `lss-gear-batch` 得不到参考文件里的那 100 个样本名。第 3.11 节写明该命令实际写出什么。

构建和运行本步骤不使用 OpenSpec CLI，也不读取 `openspec/`。

## 1. 克隆里有什么

| 路径 | Git 中是否存在 | 在本步骤中的作用 |
|---|---|---|
| `gear/`、`supervision-fields/`、`neural-net/`、`file-io/`、`morse/`、`trivial-connection/`、`angle-eval/` | 存在 | 流水线代码 |
| `quadwild/` | 存在 | 可选四边形入口 `cross_to_quad.py`。上游 QuadWild 源码不在这个目录里 |
| `demo/run_gear_demo.py`、`demo/Dockerfile`、`demo/docker-entrypoint.sh` | 存在 | 角度表入口 |
| `demo/third_party/` 下的 C++ 源码（`spdlog`、`CLI11`、`libigl`、`Directional`） | 存在 | `docker build` 的输入 |
| `demo/third_party/ttk-1.4.0-ubuntu-22.04.deb`、`demo/third_party/ttk-paraview-v6.1.1-ubuntu-22.04.deb`、`demo/third_party/wheels/*.whl` | 被 `.gitignore` 忽略 | `docker build` 之前下载。链接在 [`demo/third_party/README.md`](../demo/third_party/README.md) |
| `neural-net/configs/gear.yaml` | 存在 | 网络设置 |
| `docs/reference/gear-a-angles.txt`、`docs/reference/gear-b-angles.txt` | 存在 | 记录下来的宿主机角度表，各 100 行 |
| `docs/reference/gear-ab-angles.tsv` | 存在 | 同一组 100 个十进制数，Gear-A 与 Gear-B 在同一张表 |
| `data/gear/MD5SUMS`、`data/gear/lss-gear-test.tar.md5`、`data/gear/README.md` | 存在 | `lss-gear-test.tar` 的校验和与目录说明。`.obj`、`.npz`、`.vtk`、`.pth` 不在 Git 里。这 100 个样本的记录角度在 `docs/reference/gear-a-angles.txt` 与 `docs/reference/gear-b-angles.txt` |
| `models/gear/singularity_index.pt` | 不存在 | 通用推理示例使用的文件名。角度表使用第 3.4 节的 `model_100.pth`，这些文件同样不在仓库里 |
| `*.pt`、`*.pth`、`*.ckpt` | 被 `.gitignore` 忽略 | 权重留在 Git 之外 |
| `demo/out/` | 被 `.gitignore` 忽略 | demo 写到这里 |
| `results/gear/` | 只有目录和 `README.md` | 没有结果文件 |
| `lss-gear-test.tar` | 不在本仓库。下载 <https://drive.google.com/file/d/115gzwe1EM1ebaraP0n9I8RoqNy9Dt8PG/view?usp=drive_link> | 100 个测试网格、两套真值十字场、`op_cache`、`feat/hks`、网格 npz，以及两份 `model_100.pth`。第 3.12 节运行这个目录 |

`gear/` 中的复合齿轮扩展为 Apache-2.0（`gear/NOTICE`）。上游 `geargen` 为 Apache-2.0。QuadWild 为 GPLv3，本步骤中关闭（`THIRD_PARTY.md`）。默认构建不链接 CoMISo 或 libQEx。

Docker 使用的 wheel 文件带有 `cp310` 与 `x86_64` 标签。`demo/Dockerfile` 在 `ubuntu:22.04` 镜像里用 `pip install --no-index` 安装它们。这些 wheel 不覆盖其他 CPU 架构。

## 2. 只使用克隆就能做的核对

每个 Python 包安装到 Python ≥ 3.9 的环境。依赖写在对应模块页面。下面的期望值来自所引用的测试或 `README.md`。

### 2.1 规则 A 与规则 B

固定参数：外齿 11、内齿 5、比例 0.6、转角 0。坐标与指标的绝对容差为 `1e-6`。

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e gear/
python gear/scripts/compare_original.py
python gear/tests/test_rules_ab.py
```

`compare_original.py` 通过时，会打印两项最大绝对误差，然后打印 `compare_original.py passed`。两项误差都严格小于 `1e-6`。这两个脚本不写 STEP 文件。

规则 A（`gear_singularity_pattern_ring_6`）把 +2 与 −2 放在同一角度。+2 位于归一化后的内齿轮基圆上。规则 B（`gear_singularity_pattern_ring_7`）使用相同的 +2 位置，并把 −2 绕 z 轴旋转半个内齿齿距。模数为 1。压力角为 20°。外齿轮齿顶圆半径归一化为 1。−2 的半径为 `0.6 * rootRadius_outer + 0.4 * tipRadius_inner`。

### 2.2 测地距离夹具

```bash
pip install -e supervision-fields/
python supervision-fields/npz_geodesic.py \
  --tri supervision-fields/fixtures/tri \
  --sing supervision-fields/fixtures/sing \
  --geodesic ./out/geodesic
```

`--method` 的默认值是 `exact`。夹具网格是 `supervision-fields/fixtures/tri/fixture.obj` 中的正八面体。该命令写出 `./out/geodesic/fixture.vtk`。

### 2.3 角度夹具

```bash
pip install -e angle-eval/
python angle-eval/measure_angle_loss_vtk.py \
  --gt angle-eval/fixtures/gt.vtk \
  --pred angle-eval/fixtures/pred.vtk \
  --mesh angle-eval/fixtures/mesh.npz \
  --error ./out/angle_eval_fixture
```

`angle-eval/README.md` 写明这一对场的面积加权平均为 45 度。网格是两个等面积三角形组成的单位正方形。`pred.vtk` 是 `gt.vtk` 绕面法向旋转 45° 的结果。该命令打印 `44.99999999999998`，并写出 `./out/angle_eval_fixture_45.0000.vtk`。文件名后缀是 `{mean:.4f}`，所以小数点后四位显示为 `45.0000`。打印值与 45 的绝对差是 `2e-14` 度。

把 `fixtures/gt.vtk` 同时传给 `--gt` 和 `--pred` 时，打印 `0.0`，写出的文件名以 `_0.0000.vtk` 结尾。该绝对平均低于 `1e-6` 度。省略 `--gt`、`--pred` 或 `--mesh` 时退出码非 0。VTK 布局是每个面 5 个点：中心、臂 \(u\) 的端点、臂 \(v\) 的端点、\(-u\) 的端点、\(-v\) 的端点。

### 2.4 VTK 往返

```bash
cmake -S file-io -B file-io/build
cmake --build file-io/build
./file-io/build/lss_file_io_roundtrip
```

`file-io/README.md` 写明容差：顶点坐标与标量的差别不超过 `1e-9`；单元索引完全一致。十字场向量往返使用同一个绝对界限 `1e-9`。

### 2.5 平凡联络

```bash
cmake -S trivial-connection -B trivial-connection/build -DLIBIGL_COPYLEFT_COMISO=OFF
cmake --build trivial-connection/build -j
bash trivial-connection/tests/test_ph_gate.sh \
  trivial-connection/build/bin/index_prescription \
  trivial-connection/fixtures
```

封闭曲面上的非法夹具是一个四面体，\(\chi = 2\)，因此 \(4\chi = 8\)，指标和为 1。脚本通过时的一行形如 `PH gate: exit=<非零>, no cross-field file`。`--cross` 指定的文件不存在。

网格有边界时，不执行 Poincaré–Hopf 检验。`trivial-connection/fixtures/disk.obj` 是两个三角形、一条边界的正方形。`disk_legal.vtk` 在顶点 0 上存放指标 +4。

```bash
trivial-connection/build/bin/index_prescription \
  --mesh trivial-connection/fixtures/disk.obj \
  --sing trivial-connection/fixtures/disk_legal.vtk \
  --cross ./out/disk_cross.vtk
```

`trivial-connection/README.md` 写明，十字场顶点坐标对照使用的绝对误差是 `1e-6`。

### 2.6 训练在缺少数据根时拒绝启动

```bash
pip install -e neural-net/
env -u SINGLEARN_DATA_ROOT lss-nn --config neural-net/configs/gear.yaml --mode train
```

退出码非 0。消息中含有 `--data-root`、`SINGLEARN_DATA_ROOT` 和 `gear.yaml`。`neural-net/configs/gear.yaml` 里的 `path` 是空字符串 `""`。这个空字符串不是数据根。

### 2.7 QuadWild 保持关闭

```bash
env -u SINGLEARN_BIN_QUADWILD \
  python3 quadwild/cross_to_quad.py --tri mesh.obj --cross field.vtk --quad out.obj
```

退出码为 2。stderr 会写出 `SINGLEARN_BIN_QUADWILD`。入口是 `quadwild/cross_to_quad.py`。它不做 curl reduction，不旋转、不缩放十字场。`cmake -S quadwild -B quadwild/build` 只安装这个脚本，不拉取、也不编译 QuadWild。第 3 节的角度表命令不设置 `SINGLEARN_BIN_QUADWILD`。

## 3. Gear-A 与 Gear-B 角度表

### 3.1 参考文件

| 文件 | 副本来源 | 行数 |
|---|---|---|
| `docs/reference/gear-a-angles.txt` | 宿主机表 `demo/out/gear-A/angles.txt` | 100 |
| `docs/reference/gear-b-angles.txt` | 宿主机表 `demo/out/gear-B/angles.txt` | 100 |

每一行是一个样本名、一个空格、一个以度为单位的面积加权平均角度。没有表头。两个文件以相同顺序列出相同的 100 个名字。角度不同。

这两份副本是对照目标。`results/gear/` 里没有结果文件。`demo/out/` 被 Git 忽略，所以新克隆里没有 `demo/out/gear-A/` 或 `demo/out/gear-B/`。

### 3.2 已记录的汇总

平均值是文件中 100 个十进制数之和除以 100，使用精确十进制运算。

| | Gear-A | Gear-B |
|---|---|---|
| 行数 | 100 | 100 |
| 第一个样本 | `00000_16_8_0.7388_279_193` | `00000_16_8_0.7388_279_193` |
| 第一个角度（度） | `1.010369856309103` | `0.6674454887518048` |
| 最后一个样本 | `00099_14_4_0.7351_264_16` | `00099_14_4_0.7351_264_16` |
| 最后一个角度（度） | `1.2093857381732678` | `1.1089699690182035` |
| 最小值 | `0.2886689129939184`，样本 `00090_12_8_0.7191_338_196` | `0.31344915174006555`，样本 `00064_10_4_0.7380_217_21` |
| 最大值 | `21.650810244810696`，样本 `00069_10_10_0.7840_7_45` | `2.779885256394774`，样本 `00043_10_10_0.7236_95_346` |
| 十进制平均 | `1.4312816242645118863` | `1.1041173727134987405` |
| 角度 ≥ 10 的样本 | `00069_10_10_0.7840_7_45` = `21.650810244810696`；`00098_16_10_0.7958_174_111` = `20.025386640984333` | 无 |

在同样的 100 个名字上，一次 Gear-A 的 Docker 运行（`demo/out/docker-gear-A/angles.txt`）与 Gear-A 宿主机表顺序一致。最大绝对差为 `7.9140471953564884e-11` 度，出现在 `00023_16_10_0.7968_19_135`（宿主机 `1.1759872107127072`，Docker `1.1759872106335667`）。一次 Gear-B 的 Docker 运行与 Gear-B 宿主机表顺序一致。最大绝对差为 `2.9070190699087561e-11` 度，出现在 `00030_16_6_0.7298_173_98`（宿主机 `0.8423036890203809`，Docker `0.8423036889913107`）。两个差值都低于第 3.9 节的接受界限 `1e-4` 度。

2026-10-25 记录的 Gear-B 容器运行使用本地镜像 `lss-gear-demo:latest`，摘要为 `sha256:4401487dece578191203602a48cfc8eebbf77af9e4333ab7251e096d75fa0da6`。新的 `docker build` 会得到新的镜像标识。接受检验看的是角度表，不是这个摘要。该摘要不是镜像仓库标签。

角度文件没有记录宿主机表是在 CPU 还是 GPU 上算出的。`demo/Dockerfile` 从 `https://download.pytorch.org/whl/cpu` 安装 PyTorch。`neural-net/configs/gear.yaml` 把 `device` 设为 `"cpu"`。

### 3.3 样本名的字段

`gear/src/lss_gear/geargen_batch.py` 写出的文件名是：

```text
{index:05d}_{teeth_outer}_{teeth_inner}_{ratio:.4f}_{rotate_angle_outer}_{rotate_angle_inner}
```

`00000_16_8_0.7388_279_193` 表示序号 0、外齿 16、内齿 8、比例 0.7388、外齿转角 279 度、内齿转角 193 度。`gear/src/lss_gear/gear_sing_from_step.py` 中的 `get_paras_from_fname` 读取同样的六个字段。

在 `geargen_batch.py` 中，test 模式的外齿取自 {10, 12, 14, 16}，内齿取自 {4, 6, 8, 10}，比例取自均匀区间 [0.7, 0.8)。train 与 validation 的外齿取自 {11, 13, 15}，内齿取自 {5, 7, 9}。参考文件中的名字使用 test 齿数集合，其中包括 16 与 8。`lss-gear-batch` 的 NumPy 种子是 `int(time.time())`，所以之后再跑一批不会重新生成这份名字列表。

### 3.4 必须一起提供的文件

`demo/README.md` 把输入配成下面这样。把 `DATA` 设为同时包含 `dataset/` 和 `train/` 的目录。这个目录留在本 Git 仓库之外。公开发布的测试切片是 `lss-gear-test.tar`，说明在 [`gear-data.md`](gear-data.md)，不在本 Git 树里。训练集和 evaluate 网格不在这个包里。

| | Gear-A | Gear-B |
|---|---|---|
| 权重 | `train/2_7/6/diffusion/k_ring/saved_models/SingularityIndexNet_8_128_hks_Cri_GeodesicRel_GeodesicC2Rel_CrossEntropy_1.0_0.0_1.0_Epo_100_Opt_Adam_0.0001_Sche_20_0.5/model_100.pth` | `train/2_7/7/diffusion/k_ring/saved_models/SingularityIndexNet_8_128_hks_Cri_GeodesicRel_GeodesicC2Rel_CrossEntropy_1.0_0.0_1.0_Epo_100_Opt_Adam_0.0001_Sche_20_0.5/model_100.pth` |
| 真值对齐十字场 | `dataset/2_7/predict/6/cross_align` | `dataset/2_7/predict/7/cross_align` |
| 三角 OBJ | `dataset/2_7/predict/step_vtk_0.005_0.02_patch_4` | 同一个 OBJ 目录 |
| `op_cache` | `dataset/2_7/predict/npz/op_cache` | 同一个目录 |
| `feat` | `dataset/2_7/predict/npz/feat` | 同一个目录 |
| 网格 npz | `dataset/2_7/predict/npz/mesh` | 同一个目录 |

检查点文件名带有三个系数 `1.0_0.0_1.0`。`neural-net/configs/gear.yaml` 列出两项训练损失，`GeodesicRel` 与 `CrossEntropy`，权重为 `[1.0, 1.0]`。能够装入当前网络、并且对应 Gear-A 的文件，是上表中第 6 折的 `1.0_0.0_1.0` 文件。同一组系数的第 7 折文件对应 Gear-B。

一次运行使用表中的一列。Gear-A 的权重配上目录 `predict/7/cross_align` 是另一次测量：在 `00000_16_8_0.7388_279_193` 上，这一配对得到 `10.661829464891074` 度。该样本的 Gear-A 参考值是 `1.010369856309103`。

`op_cache`、`feat` 和 `mesh` 可以共用，是因为记录中第 6 折与第 7 折 predict npz 的 HKS（热核签名）和 Laplace 算子相同。真值目录和检查点不能共用。

`--feat` 是包含 `hks/` 的那一层目录。挂载 `.../npz/feat`，不要挂载 `.../npz/feat/hks`。开跑前检查找的是 `{--feat}/hks`。

必须传入 `--obj-dir`。若省略，`demo/run_gear_demo.py` 会到 `--evaluate` 下面寻找名为 `step_vtk_0.002_0.02_patch_4` 的子目录。上表中的网格目录是 `step_vtk_0.005_0.02_patch_4`。

每个 OBJ 的主文件名都需要：真值目录中的 `{stem}.vtk`、`op_cache` 中的 `{stem}.npz`、网格目录中的 `{stem}.npz`。网格 npz 的数组名是 `verts` 和 `faces`。

第 6 折目录里还有文件名包含系数三元组 `1.0_1.0_1.0` 和 `1.0_0.1_1.0` 的 `model_100.pth`。两份参考表记录的是系数三元组 `1.0_0.0_1.0`：第 6 折对应 Gear-A，第 7 折对应 Gear-B。在样本 `00000_16_8_0.7388_279_193` 上，相对已保存 Gear-A 测地场的测地场相关系数记录为：`0.8955`（`1.0_1.0_1.0`）、`0.9830`（`1.0_0.1_1.0`）、`0.5462`（第 7 折 `1.0_0.0_1.0`）。第 6 折 `1.0_0.0_1.0` 的测地场与那份已保存场的最大绝对差为 0，指标场逐点一致。这些相关系数记录到小数点后四位。

与 `neural-net/configs/gear.yaml` 所构造的 `SingularityIndexNet` 对不上的 state dict，会在打包之前停止。此时 `demo/out/<run>/GAPS.md` 的开头是 `Weights do not match the current network`。

### 3.5 demo 实际使用的设置

`neural-net/configs/gear.yaml`：

| 键 | 值 |
|---|---|
| `model.diffusion_net.N_block` | 8 |
| `model.diffusion_net.C_width` | 128 |
| `model.in_channels` | 16（HKS） |
| `model.diffusion_net.n_index_classes` | 3 |
| `model.diffusion_net.outputs_at` | `vertices` |
| `criterion.types` | `GeodesicRel`、`CrossEntropy` |
| `criterion.weights` | `1.0`、`1.0` |
| `criterion.geo_eps` | `0.01` |
| `epoch.n_epoch` | 100 |
| `optimizer` | Adam，`lr` 为 `1.0e-4` |
| `scheduler` | StepLR，`step_size` 20，`gamma` 0.5 |

打包和损失使用的指标类别：原始 −2 或 −1 → 类别 0，权重 100；原始 0 → 类别 1，权重 1；原始 +2 → 类别 2，权重 100。推理把类别号写回原始指标：`0 → −2`，`1 → 0`，`2 → +2`。损失为 \(L = \lambda_{\mathrm{geo}} L_{\mathrm{geo}} + \lambda_{\mathrm{index}} L_{\mathrm{index}}\)，两个 λ 都是 1。\(L_{\mathrm{geo}} = \mathrm{mean}\,|d / (\hat{d} + \varepsilon) - 1|\)，\(\varepsilon = 10^{-2}\)。没有尺寸项。

本 demo 的 Morse persistence（持久性阈值）是 `1e-3`，通过 `--smooth` 传入。`morse/cross_singularity_min.py` 在省略 `--smooth` 时的默认值是 `1e-2`。persistence 取 `1e-2` 时，重跑第 6 折会把 `00069_10_10_0.7840_7_45` 的奇点个数从记录的 29 改为 20。其余 99 个样本的奇点个数与记录相同。demo 的默认值已经是 `1e-3`；下面的命令仍显式传入。

demo 的顺序是：以 `--train 0` 打包 → `lss-nn --mode infer` → 复制场 → Morse 极小值 → 最近邻指标赋值 → `cross_from_singularity_multi_boundary.py` → 对每个样本调用 `measure_angle_loss_vtk.py`。`--train 0` 打包 `op_cache` 与 `feat/hks`，不读取测地距离目录。打包结果写在 `{--out}/pack_src/pack/geodesic_index_diffusion/hks/train/`。`op_cache` 与 `feat` 以符号链接放进 `{--out}/pack_src/`；pack 目录是这些链接旁边的真实目录。

### 3.6 Docker

在 `x86_64` 机器上，于仓库根目录执行：

```bash
docker build -f demo/Dockerfile -t lss-gear-demo .
```

`demo/Dockerfile` 在构建中执行 `sh demo/fetch_quadwild.sh /tmp/quadwild-src`。该脚本按 `demo/quadwild-pins.txt` 克隆每个提交。QuadWild 源码树不放进本仓库。宿主机检出使用同一脚本，目标目录放在 git 树之外，例如 `/tmp/quadwild-src`。

镜像基础是 `ubuntu:22.04`。构建安装 TTK 包 `demo/third_party/ttk-paraview-v6.1.1-ubuntu-22.04.deb` 与 `demo/third_party/ttk-1.4.0-ubuntu-22.04.deb`，然后把 `morse_min_extraction`、`index_prescription`、`cross_align_to_boundary` 编译进 `/usr/local/bin`。这两个包和 `demo/third_party/wheels/*.whl` 不在 Git 中。按 [`demo/third_party/README.md`](../demo/third_party/README.md) 的说明，在 `docker build` 之前下载。它不执行 `cmake -S quadwild`，也不安装 Gmsh 或 Netgen。`.dockerignore` 排除 `*.pth`、`*.obj`、`*.step`、`*.npz` 和 `demo/out/`。

镜像把克隆结果安装为 `/usr/local/bin/quadwild`。根提交是 `https://github.com/cgg-bern/quadwild-bimdf` 的 `e722c7e961982cf61db7c10812329dd0fc7d60df`。OpenMesh、CoMISo 和 cmake-library 的提交在 `gitlab.vci.rwth-aachen.de:9000`。Eigen 的提交在 `https://gitlab.com/libeigen/eigen`。这些远端不是 GitHub。pin 文件里对应 7 行：OpenMesh、三份 cmake-library、CoMISo、CoMISo Base，以及 Eigen。CMake 为 `Release`、`CMAKE_INTERPROCEDURAL_OPTIMIZATION=OFF`、`QUADRETOPOLOGY_WITH_GUROBI=OFF`、`SATSUMA_ENABLE_BLOSSOM5=OFF`。随后 QuadWild 的 CMake 从 `http://download-mirror.savannah.gnu.org/releases/getfem/stable/gmm-5.4.2.tar.gz` 下载 GMM 5.4.2，SHA224 为 `8f4951901a55a1d1987d8199ed0e0b36ff2da26c870a4c3d55694a14`。镜像设置 `SINGLEARN_BIN_QUADWILD=/usr/local/bin/quadwild`。QuadWild 是 GPLv3。

`demo/docker-entrypoint.sh` 设置：

| 变量 | 镜像内的值 |
|---|---|
| `SINGLEARN_BIN_MORSE` | `/usr/local/bin/morse_min_extraction` |
| `SINGLEARN_BIN_TC` | `/usr/local/bin/index_prescription` |
| `SINGLEARN_BIN_ALIGN` | `/usr/local/bin/cross_align_to_boundary` |
| `SINGLEARN_BIN_QUADWILD` | `/usr/local/bin/quadwild` |

若缺少 `--evaluate` 或 `--weights`，入口打印 `--evaluate and --weights are required` 并以退出码 2 结束。下面的 Gear-A 与 Gear-B 命令不传 `--quad`，因此不运行 QuadWild。

Gear-A：

```bash
DATA=/path/to/directory-containing-dataset-and-train
mkdir -p demo/out/docker-gear-A

docker run --rm \
  -v "$DATA/dataset/2_7/predict/step_vtk_0.005_0.02_patch_4":/data/obj:ro \
  -v "$DATA/dataset/2_7/predict/6/cross_align":/data/gt:ro \
  -v "$DATA/dataset/2_7/predict/npz/op_cache":/data/op:ro \
  -v "$DATA/dataset/2_7/predict/npz/feat":/data/feat:ro \
  -v "$DATA/dataset/2_7/predict/npz/mesh":/data/mesh:ro \
  -v "$DATA/train/2_7/6/diffusion/k_ring/saved_models/SingularityIndexNet_8_128_hks_Cri_GeodesicRel_GeodesicC2Rel_CrossEntropy_1.0_0.0_1.0_Epo_100_Opt_Adam_0.0001_Sche_20_0.5/model_100.pth":/data/weights.pth:ro \
  -v "$PWD/demo/out/docker-gear-A":/output \
  lss-gear-demo \
  --evaluate /data/obj \
  --weights /data/weights.pth \
  --obj-dir /data/obj \
  --cross-align /data/gt \
  --op-cache /data/op \
  --feat /data/feat \
  --mesh-npz /data/mesh \
  --out /output \
  --smooth 1e-3
```

Gear-B 使用相同的 OBJ、`op_cache`、`feat` 和 mesh 挂载。替换权重挂载、真值挂载和输出目录：

| 参数或挂载 | Gear-B 的值 |
|---|---|
| 权重文件 | `.../train/2_7/7/diffusion/k_ring/saved_models/SingularityIndexNet_8_128_hks_Cri_GeodesicRel_GeodesicC2Rel_CrossEntropy_1.0_0.0_1.0_Epo_100_Opt_Adam_0.0001_Sche_20_0.5/model_100.pth` |
| `--cross-align` 的来源 | `$DATA/dataset/2_7/predict/7/cross_align` |
| 宿主机输出 | `demo/out/docker-gear-B` |

把 Gear-B 写到 `demo/out/docker-gear-B`。保留 `demo/out/docker-gear-A`。`docs/reference/` 里的副本是宿主机表；这条命令在它们旁边写出一张新表。

`--evaluate /data/obj` 用来满足必填参数。实际读取的目录是 `--obj-dir`、`--cross-align`、`--op-cache`、`--feat` 和 `--mesh-npz`。

在上面的 `docker run` 命令末尾加上 `--quad`，会在该样本的角度行写完之后写出 `{--out}/{stem}/quad.obj`。三角网格来自 `geodesic.vtk`。十字场来自 `cross_align.vtk`。`quadwild/cross_to_quad.py` 原样复制第一臂。setup 为 `do_remesh 0`、`sharp_feature_thr 35`、`alpha 0.02`、`scaleFact 1`。保留的文件是平滑后的四边形 OBJ。

对一个已经存在的样本目录，不必重跑推理：

```bash
docker run --rm --entrypoint python3 \
  -v /path/to/sample:/sample:ro \
  -v /path/to/quad-out:/out \
  lss-gear-demo \
  /opt/lss/demo/quad_from_fields.py \
  --sample /sample \
  --quad /out/quad.obj
```

`/sample` 里必须有 `geodesic.vtk` 和 `cross_align.vtk`，并且以只读方式挂载。`quad.obj` 写到单独的 `/out` 目录。在宿主机上，同一脚本是 `python3 demo/quad_from_fields.py`，并设置 `SINGLEARN_BIN_QUADWILD`。

### 3.7 不使用 Docker 的宿主机进程

安装第 2 节中的 Python 包，按 `morse/README.md` 所链的 Ubuntu 22.04 说明安装 TTK，并构建三个二进制：

```bash
cmake -S morse -B morse/build -DLSS_WITH_MORSE=ON
cmake --build morse/build
cmake -S trivial-connection -B trivial-connection/build -DLIBIGL_COPYLEFT_COMISO=OFF
cmake --build trivial-connection/build -j

export SINGLEARN_BIN_MORSE="$PWD/morse/build/bin/morse_min_extraction"
export SINGLEARN_BIN_TC="$PWD/trivial-connection/build/bin/index_prescription"
export SINGLEARN_BIN_ALIGN="$PWD/trivial-connection/build/bin/cross_align_to_boundary"
```

`SINGLEARN_BIN_MORSE` 必须是文件 `morse_min_extraction`，否则开跑前检查会报告缺失。`morse/cross_singularity_min.py` 接受一个目录路径；本 demo 的开跑前检查调用 `os.path.isfile`，因此不接受目录。

Gear-A：

```bash
DATA=/path/to/directory-containing-dataset-and-train
mkdir -p demo/out/docker-gear-A

python3 demo/run_gear_demo.py \
  --evaluate "$DATA/dataset/2_7/predict/step_vtk_0.005_0.02_patch_4" \
  --weights "$DATA/train/2_7/6/diffusion/k_ring/saved_models/SingularityIndexNet_8_128_hks_Cri_GeodesicRel_GeodesicC2Rel_CrossEntropy_1.0_0.0_1.0_Epo_100_Opt_Adam_0.0001_Sche_20_0.5/model_100.pth" \
  --obj-dir "$DATA/dataset/2_7/predict/step_vtk_0.005_0.02_patch_4" \
  --cross-align "$DATA/dataset/2_7/predict/6/cross_align" \
  --op-cache "$DATA/dataset/2_7/predict/npz/op_cache" \
  --feat "$DATA/dataset/2_7/predict/npz/feat" \
  --mesh-npz "$DATA/dataset/2_7/predict/npz/mesh" \
  --out demo/out/docker-gear-A \
  --smooth 1e-3
```

Gear-B 改用第 7 折权重文件、`--cross-align "$DATA/dataset/2_7/predict/7/cross_align"`，以及 `--out demo/out/docker-gear-B`。

### 3.8 每个样本写出的文件

`{--out}/angles.txt` 中，每个已完成样本占一行：主文件名、一个空格、`angle-eval/measure_angle_loss_vtk.py` 打印的平均值。

`{--out}/{stem}/` 收到：

| 文件 | 内容 |
|---|---|
| `geodesic.vtk` | 预测的测地距离 |
| `index.vtk` | 从推理目录中的 `{stem}_index.vtk` 复制的预测指标，发生在类别号改写之前 |
| `singularity.vtk` | 带最近邻指标的 Morse 极小值 |
| `cross.vtk` | 平凡联络得到的十字场 |
| `cross_align.vtk` | 边界对齐之后的十字场 |
| `angle_<mean>.vtk` | 逐面角度误差。`<mean>` 是 angle-eval 格式化后的平均值 |
| `quad.obj` | 四边形网格。只有传入 `--quad` 时才写出 |

作为 Morse 输入的类别号指标在 `{--out}/stages/index/{stem}.vtk`。`{--out}/{stem}/index.vtk` 是推理 VTK，不是那份类别号文件。

`{--out}` 下的中间目录有 `pack_src/`、`stages/infer/`、`stages/geodesic/`、`stages/index/`、`stages/minima/`、`stages/sing/`、`stages/cross/` 和 `stages/cross_align/`。

### 3.9 接受条件

把新表与参考文件比较。界限是每一行的绝对差不超过 `1e-4` 度。不要求字节相同。

```bash
python3 - <<'PY'
from pathlib import Path

ref_path = "docs/reference/gear-a-angles.txt"
got_path = "demo/out/docker-gear-A/angles.txt"

def load(path):
    rows = []
    for line in Path(path).read_text().splitlines():
        if line.strip():
            name, value = line.split()
            rows.append((name, float(value)))
    return rows

ref = load(ref_path)
got = load(got_path)
if [name for name, _ in ref] != [name for name, _ in got]:
    raise SystemExit("sample names or order differ")
diffs = [abs(a - b) for (_, a), (_, b) in zip(ref, got)]
worst = max(range(len(diffs)), key=lambda i: diffs[i])
print(f"lines {len(got)}")
print(f"max_abs_diff_degrees {diffs[worst]:.16e}")
print(f"at {ref[worst][0]}")
if diffs[worst] > 1e-4:
    raise SystemExit(1)
PY
```

核对 Gear-B 时，把两个路径换成 `docs/reference/gear-b-angles.txt` 和 `demo/out/docker-gear-B/angles.txt`。

对得上的运行以退出码 0 结束，并打印 `lines 100`。Gear-A 的第一行是样本 `00000_16_8_0.7388_279_193`，与 `1.010369856309103` 的绝对差不超过 `1e-4`。Gear-B 的第一行是同一个样本，与 `0.6674454887518048` 的绝对差不超过 `1e-4`。

从参考文件重算十进制平均：

```bash
python3 - <<'PY'
from decimal import Decimal, getcontext
from pathlib import Path
getcontext().prec = 50
vals = [Decimal(line.split()[1]) for line in Path("docs/reference/gear-a-angles.txt").read_text().splitlines() if line.strip()]
print(sum(vals) / Decimal(len(vals)))
PY
```

Gear-A 打印 `1.4312816242645118863`。把路径换成 `docs/reference/gear-b-angles.txt` 后，打印 `1.1041173727134987405`。

### 3.10 重新训练是另一条入口

`lss-nn --config neural-net/configs/gear.yaml --mode train` 读取 `{data-root}/train/*.npz`，并把权重写到 `{data-root}/saved_models/model_{epoch}.pth`。`gear.yaml` 没有记录随机种子。本文不用新训练出来的文件代替第 3.4 节的 `model_100.pth` 路径。

`neural-net/README.md` 里的通用推理示例读取 `models/gear/singularity_index.pt`。该文件不是 Gear-A 或 Gear-B 的检查点，也不在克隆里。归档里的副本是 `lss-gear-test/weights/gear-a-model_100.pth` 和 `lss-gear-test/weights/gear-b-model_100.pth`。

### 3.11 导出 STEP 不会产生角度表所需的输入

```bash
export SINGLEARN_DATA_ROOT=/path/to/gear-data
lss-gear-batch --base "$SINGLEARN_DATA_ROOT" --mode test --batch 100
```

这会把 STEP 文件写到 `$SINGLEARN_DATA_ROOT/step_<seed>/`。`<seed>` 是该进程开始时的 `int(time.time())`。`lss-gear-sing-from-step` 根据这些文件名，为规则 A 或规则 B 写出奇点 VTK。这两个命令都不写第 3.4 节所需的 OBJ 目录、`cross_align/`、`op_cache/`、`feat/hks/` 或网格 npz。demo 镜像不安装 Gmsh 或 Netgen，`demo/run_gear_demo.py` 也不从 STEP 生成网格。

若 `--out`、`--base` 和 `SINGLEARN_DATA_ROOT` 都没有设置，`lss-gear-batch` 以非 0 退出，并写出这三个名字。

### 3.12 仓库之外的测试输入

`lss-gear-test.tar` 放 100 个测试网格、Gear-A 与 Gear-B 的真值十字场、`op_cache`、`feat/hks`、网格 npz，以及两份 `model_100.pth`。共 602 个文件、1,812,819,808 字节。tar 文件 1,813,340,160 字节，MD5 为 `8db84ea9fce08d486ff162cead670956`。这些二进制文件都不在本 Git 树里。下载地址是 <https://drive.google.com/file/d/115gzwe1EM1ebaraP0n9I8RoqNy9Dt8PG/view?usp=drive_link>。逐文件清单是 [`../data/gear/MD5SUMS`](../data/gear/MD5SUMS)。目录说明是 [`../data/gear/README.md`](../data/gear/README.md)。

100 个样本的记录表是 [`reference/gear-ab-angles.tsv`](reference/gear-ab-angles.tsv)。

把 `TEST` 设为解压后的 `lss-gear-test` 目录。在该目录执行 `md5sum -c MD5SUMS`，核对这 602 个文件。然后在仓库根目录：

```bash
TEST=/path/to/lss-gear-test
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

Gear-B 改用 `--weights "$TEST/weights/gear-b-model_100.pth"`、`--cross-align "$TEST/cross_align/gear-b"`，以及 `--out demo/out/gear-B`。

`demo/run_gear_demo.py` 按词法顺序排列样本名。用第 3.9 节的绝对界限 `1e-4` 度，把 `demo/out/gear-A/angles.txt` 与 `docs/reference/gear-a-angles.txt` 比较。参考文件有 100 行。Gear-B 使用 `docs/reference/gear-b-angles.txt` 和 `demo/out/gear-B/angles.txt`。同一样本的两列角度在 `docs/reference/gear-ab-angles.tsv` 的同一行。

这个 tar 在 Git 树之外，所以 `docker build` 不会把它复制进镜像。Docker 运行时从宿主机挂载解压后的目录。Gear-A：

```bash
TEST=/path/to/lss-gear-test
mkdir -p demo/out/gear-A

docker run --rm \
  -v "$TEST/obj":/data/obj:ro \
  -v "$TEST/cross_align/gear-a":/data/gt:ro \
  -v "$TEST/op_cache":/data/op:ro \
  -v "$TEST/feat":/data/feat:ro \
  -v "$TEST/mesh":/data/mesh:ro \
  -v "$TEST/weights/gear-a-model_100.pth":/data/weights.pth:ro \
  -v "$PWD/demo/out/gear-A":/output \
  lss-gear-demo \
  --evaluate /data/obj \
  --weights /data/weights.pth \
  --obj-dir /data/obj \
  --cross-align /data/gt \
  --op-cache /data/op \
  --feat /data/feat \
  --mesh-npz /data/mesh \
  --out /output \
  --smooth 1e-3
```

Gear-B 把真值挂载换成 `$TEST/cross_align/gear-b`，把权重挂载换成 `$TEST/weights/gear-b-model_100.pth`，把输出目录换成 `demo/out/gear-B`。

## 4. 停止条件

| 条件 | 退出码 | 报告位置 |
|---|---|---|
| 省略 `--evaluate` 或 `--weights` | 2 | argparse 文本，或入口行 `--evaluate and --weights are required` |
| 某个开跑前路径缺失，或 `SINGLEARN_BIN_MORSE` / `SINGLEARN_BIN_TC` / `SINGLEARN_BIN_ALIGN` 未设置或不是文件 | 1 | `{--out}/GAPS.md`，标题为 `Stopped at: preflight` |
| state dict 无法装入 | 1 | `GAPS.md`，标题为 `Stopped at: weights`，此时尚未创建 `pack_src/` |
| 其后某个子进程退出码非 0 | 1 | `GAPS.md` 写出该步骤，并附上该进程 stderr 的末尾 |

`GAPS.md` 有三个标签：`Stopped at`、`Missing`、`Next`。失败之后 demo 不启动 QuadWild，也不到其他目录寻找另一份检查点。

## 5. 模块页面

本步骤没有重复的命令清单，写在下面这些英文文件里。

| 主题 | 文件 |
|---|---|
| 流水线顺序 | `docs/pipeline.md` |
| 齿轮几何 | `gear/README.md` |
| 测地距离、指标、打包 | `supervision-fields/README.md` |
| 网络 | `neural-net/README.md` |
| Morse 与 TTK | `morse/README.md` |
| 平凡联络 | `trivial-connection/README.md` |
| 角度 | `angle-eval/README.md` |
| VTK 库 | `file-io/README.md` |
| 可选四边形 | `quadwild/README.md` |
| 已经摘要过的 Docker 参数 | `demo/README.md` |
