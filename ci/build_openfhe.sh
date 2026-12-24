#!/usr/bin/env bash
# Builds and installs the OpenFHE C++ library into $OPENFHE_PREFIX and fetches the openfhe-python sources into
# build-src/, at the releases pinned in versions.env. cibuildwheel runs it once per platform (before-all); the
# Python extension is then built for every Python version against this installation (CMakeLists.txt).
set -euo pipefail
cd "$(dirname "$0")/.."
# shellcheck source=/dev/null
source versions.env
prefix="${OPENFHE_PREFIX:?set OPENFHE_PREFIX}"
src="$PWD/build-src"
rm -rf "$src" && mkdir -p "$src"

git clone --quiet --depth 1 --branch "$OPENFHE_DEVELOPMENT_TAG" \
  https://github.com/openfheorg/openfhe-development.git "$src/openfhe-development"
git -C "$src/openfhe-development" submodule update --quiet --init --depth 1 third-party/cereal
git clone --quiet --depth 1 --branch "$OPENFHE_PYTHON_TAG" \
  https://github.com/openfheorg/openfhe-python.git "$src/openfhe-python"

if [ "$(uname)" = "Darwin" ]; then
  brew list libomp >/dev/null 2>&1 || brew install libomp
  jobs="$(sysctl -n hw.ncpu)"
else
  jobs="$(nproc)"
fi

# Portable build: no machine-specific instructions (WITH_NATIVEOPT=OFF), shared libraries only, OpenMP on.
cmake -S "$src/openfhe-development" -B "$src/openfhe-build" \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX="$prefix" \
  -DCMAKE_INSTALL_LIBDIR=lib \
  -DBUILD_SHARED=ON -DBUILD_STATIC=OFF \
  -DBUILD_UNITTESTS=OFF -DBUILD_EXAMPLES=OFF -DBUILD_BENCHMARKS=OFF -DBUILD_EXTRAS=OFF \
  -DWITH_OPENMP=ON -DWITH_NATIVEOPT=OFF \
  -DGIT_SUBMOD_AUTO=OFF
cmake --build "$src/openfhe-build" --parallel "$jobs"
cmake --install "$src/openfhe-build"
echo "OpenFHE $OPENFHE_DEVELOPMENT_TAG installed in $prefix"
ls "$prefix/lib"
