# Demo third-party downloads

`docker build -f demo/Dockerfile` reads two TTK packages and the wheels below from this directory. Git ignores those files. The C++ checkouts `spdlog/`, `CLI11/`, `libigl/`, and `Directional/` are in Git.

## TTK packages

Download the Ubuntu Linux 22.04 entries from <https://topology-tool-kit.github.io/downloads.html>:

| File on that page | Path expected by `demo/Dockerfile` |
|---|---|
| `ttk-paraview-v6.1.1-ubuntu-22.04.deb` | `demo/third_party/ttk-paraview-v6.1.1-ubuntu-22.04.deb` |
| `ttk-1.4.0-ubuntu-22.04.deb` | `demo/third_party/ttk-1.4.0-ubuntu-22.04.deb` |

The same two filenames are named in <https://topology-tool-kit.github.io/installation-ubuntu-22.04.html>.

## Wheels

The image installs these with `pip install --no-index` from `demo/third_party/wheels/`. The pins are [`wheel-requirements.txt`](wheel-requirements.txt). On CPython 3.10 for `x86_64` Linux, from the repository root:

```bash
mkdir -p demo/third_party/wheels
python3 -m pip download \
  --python-version 310 \
  --implementation cp \
  --abi cp310 \
  --platform manylinux2014_x86_64 \
  --only-binary=:all: \
  -r demo/third_party/wheel-requirements.txt \
  -d demo/third_party/wheels
```

The packages resolve from PyPI, <https://pypi.org/simple>.

中文：`docker build` 要用的两份 TTK 包和 `demo/third_party/wheels/*.whl` 不在 Git 里。TTK 的 Ubuntu Linux 22.04 两项从 <https://topology-tool-kit.github.io/downloads.html> 下载，文件名保持为 `ttk-paraview-v6.1.1-ubuntu-22.04.deb` 与 `ttk-1.4.0-ubuntu-22.04.deb`，放到 `demo/third_party/`。wheel 用上面的 `pip download` 命令写入 `demo/third_party/wheels/`，版本钉在 `wheel-requirements.txt`，包来自 <https://pypi.org/simple>。
