# Third-party components

This file lists third-party components used by this repository and their licenses. Modules that are not part of the build do not download or vendor that source.

This file is not a GPL grant for the whole repository.

The default build does not link GPL or other copyleft components and does not curl-reduce the cross field. Calling QuadWild is explicit and brings GPLv3 terms. This repository does not build MIQ, QEx, CoMISo, or libQEx.

| Component | License | Use here | Default |
|---|---|---|---|
| DiffusionNet | Upstream `https://github.com/nmwsharp/diffusion-net` LICENSE | Network backbone in `neural-net/` | **On** |
| Directional | MPL-2.0 | `index_prescription` for trivial connections in `trivial-connection/` | **On** |
| TTK (Topology ToolKit) | Upstream BSD-style license (TTK `LICENSE`) | Morse–Smale extraction in `morse/` | **On**. Install TTK on the machine; it is not vendored |
| libigl | MPL-2.0 for the core; copyleft modules are the next rows | Geodesic and other geometry operators. CMake fetches `https://github.com/libigl/libigl.git` | Python bindings in `supervision-fields/` and `angle-eval/`. Copyleft is off by default |
| geargen | Apache-2.0 | Involute profiles via `pip install geargen`. `gear/` adds the compound-gear extension and does not republish the upstream package | **On** |
| CoMISo / MIQ (libigl copyleft `comiso`) | Copyleft (GPL family / GPLv3; see libigl `LICENSE.GPL`) | Not used. Quad extraction is the `quadwild/` entry, which calls an external QuadWild binary. `quadwild/CMakeLists.txt` does not fetch CoMISo and does not compile MIQ | **Off** |
| libQEx | GPLv3 | Not used. Source is not stored in this repository | **Off** |
| QuadWild | GPLv3 | Quad extraction. The entry writes the cross-field first arm unchanged and calls the binary in `SINGLEARN_BIN_QUADWILD`. The tree is not stored in git. `demo/quadwild-pins.txt` lists upstream URLs and commits. `demo/Dockerfile` clones that list and installs `/usr/local/bin/quadwild` | **Off** until `SINGLEARN_BIN_QUADWILD` is set. **On** in `lss-gear-demo` as `/usr/local/bin/quadwild`; the angle command does not pass `--quad` |

Leaving `SINGLEARN_BIN_QUADWILD` unset does not call QuadWild and does not link CoMISo or libQEx.

The DiffusionNet files under `neural-net/src/lss_nn/diffusion_net/` do not include the upstream LICENSE file. That text is [nmwsharp/diffusion-net LICENSE](https://github.com/nmwsharp/diffusion-net/blob/master/LICENSE).
