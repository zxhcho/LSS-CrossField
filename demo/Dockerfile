# Gear demo image. TTK packages match
# https://topology-tool-kit.github.io/installation-ubuntu-22.04.html
# ttk-paraview-v6.1.1-ubuntu-22.04.deb and ttk-1.4.0-ubuntu-22.04.deb.
FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    CMAKE_PREFIX_PATH=/usr/local

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        ca-certificates \
        curl \
        cmake \
        g++ \
        make \
        git \
        pkg-config \
        python3 \
        python3-pip \
        python3-dev \
        libboost-dev \
        libboost-system-dev \
        libomp-dev \
        libcgal-dev \
        libeigen3-dev \
        libgraphviz-dev \
        libsqlite3-dev \
        libtbb-dev \
        libwebsocketpp-dev \
        graphviz \
        python3-sklearn \
        zlib1g-dev \
        libqhull-dev \
        libgl1-mesa-dev \
    && rm -rf /var/lib/apt/lists/*

# Official debs are downloaded into demo/third_party/ before this build.
# They are not in Git. See demo/third_party/README.md.
# apt installs their shared-library dependencies.
COPY demo/third_party/ttk-paraview-v6.1.1-ubuntu-22.04.deb /tmp/ttk-paraview.deb
COPY demo/third_party/ttk-1.4.0-ubuntu-22.04.deb /tmp/ttk.deb

RUN apt-get update \
    && apt-get install -y /tmp/ttk-paraview.deb /tmp/ttk.deb \
    && rm -f /tmp/ttk-paraview.deb /tmp/ttk.deb \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /opt/lss

COPY file-io /opt/lss/file-io
COPY morse /opt/lss/morse
COPY trivial-connection /opt/lss/trivial-connection
COPY neural-net /opt/lss/neural-net
COPY supervision-fields /opt/lss/supervision-fields
COPY angle-eval /opt/lss/angle-eval
COPY demo/run_gear_demo.py /opt/lss/demo/run_gear_demo.py
COPY demo/quad_from_fields.py /opt/lss/demo/quad_from_fields.py
COPY demo/docker-entrypoint.sh /opt/lss/demo/docker-entrypoint.sh
COPY quadwild/cross_to_quad.py /opt/lss/quadwild/cross_to_quad.py

RUN python3 -m pip install --retries 10 --timeout 300 --no-cache-dir numpy scikit-learn tqdm \
    && python3 -m pip install --retries 10 --timeout 300 --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu \
    && python3 -m pip install --retries 10 --timeout 300 --no-cache-dir /opt/lss/neural-net \
    && python3 -m pip install --retries 10 --timeout 300 --no-cache-dir /opt/lss/supervision-fields \
    && python3 -m pip install --retries 10 --timeout 300 --no-cache-dir /opt/lss/angle-eval

# pip on Ubuntu 22.04 does not install dependencies of these local projects.
# Runtime imports are installed offline from demo/third_party/wheels.
# Those wheels are not in Git. See demo/third_party/README.md.
COPY demo/third_party/wheels /opt/wheels
RUN python3 -m pip install --no-index --find-links /opt/wheels \
        pyyaml potpourri3d robust_laplacian libigl meshio \
    && python3 -m pip install --upgrade --no-index --find-links /opt/wheels \
        "numpy==1.26.4" scipy scikit-learn

# Pinned sources so the image does not clone during the build:
# spdlog v1.9.2, CLI11 v2.1.2, libigl v2.4.0,
# Directional v2.0.0 with SaddlePoint 4f956237.
COPY demo/third_party/spdlog /opt/third_party/spdlog
COPY demo/third_party/CLI11 /opt/third_party/CLI11
COPY demo/third_party/libigl /opt/third_party/libigl
COPY demo/third_party/Directional /opt/third_party/Directional

RUN chmod +x /opt/lss/demo/docker-entrypoint.sh \
    && pv_dir="$(dirname "$(find /usr /opt -name paraview-config.cmake -print -quit)")" \
    && vtk_dir="$(dirname "$(find /usr /opt -name vtk-config.cmake -print -quit)")" \
    && test -n "${pv_dir}" \
    && test -n "${vtk_dir}" \
    && cmake -S /opt/lss/morse -B /tmp/morse-build -DLSS_WITH_MORSE=ON \
        -DParaView_DIR="${pv_dir}" -DVTK_DIR="${vtk_dir}" \
        -DFETCHCONTENT_SOURCE_DIR_SPDLOG=/opt/third_party/spdlog \
        -DFETCHCONTENT_SOURCE_DIR_CLI11=/opt/third_party/CLI11 \
    && cmake --build /tmp/morse-build --parallel \
    && cmake -S /opt/lss/trivial-connection -B /tmp/tc-build -DLIBIGL_COPYLEFT_COMISO=OFF \
        -DFETCHCONTENT_SOURCE_DIR_SPDLOG=/opt/third_party/spdlog \
        -DFETCHCONTENT_SOURCE_DIR_CLI11=/opt/third_party/CLI11 \
        -DFETCHCONTENT_SOURCE_DIR_LIBIGL=/opt/third_party/libigl \
        -DFETCHCONTENT_SOURCE_DIR_DIRECTIONAL=/opt/third_party/Directional \
    && cmake --build /tmp/tc-build --parallel \
    && install -m 755 /tmp/morse-build/bin/morse_min_extraction /usr/local/bin/morse_min_extraction \
    && install -m 755 /tmp/tc-build/bin/index_prescription /usr/local/bin/index_prescription \
    && install -m 755 /tmp/tc-build/bin/cross_align_to_boundary /usr/local/bin/cross_align_to_boundary \
    && rm -rf /tmp/morse-build /tmp/tc-build

# Clone demo/quadwild-pins.txt and install quadwild. The source tree is not stored here.
# Gurobi and Blossom V stay off. GMM 5.4.2 is downloaded by QuadWild's CMake
# from http://download-mirror.savannah.gnu.org/releases/getfem/stable/gmm-5.4.2.tar.gz
# (SHA224 8f4951901a55a1d1987d8199ed0e0b36ff2da26c870a4c3d55694a14).
COPY demo/fetch_quadwild.sh demo/quadwild-pins.txt /tmp/quadwild-fetch/
RUN cp /tmp/quadwild-fetch/quadwild-pins.txt /usr/local/share/lss/quadwild-pins.txt \
    && sh /tmp/quadwild-fetch/fetch_quadwild.sh /tmp/quadwild-src \
    && test -f /tmp/quadwild-src/quadwild/trace.cpp \
    && cmake -S /tmp/quadwild-src -B /tmp/quadwild-build \
        -DCMAKE_BUILD_TYPE=Release \
        -DCMAKE_INTERPROCEDURAL_OPTIMIZATION=OFF \
        -DQUADRETOPOLOGY_WITH_GUROBI=OFF \
        -DSATSUMA_ENABLE_BLOSSOM5=OFF \
    && cmake --build /tmp/quadwild-build --target quadwild --parallel \
    && install -m 755 /tmp/quadwild-build/Build/bin/quadwild /usr/local/bin/quadwild \
    && rm -rf /tmp/quadwild-src /tmp/quadwild-build /tmp/quadwild-fetch

ENV SINGLEARN_BIN_QUADWILD=/usr/local/bin/quadwild

ENTRYPOINT ["/opt/lss/demo/docker-entrypoint.sh"]
