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
for patch in "$PWD"/patches/*.patch; do  # see patches/README.md
  git -C "$src/openfhe-development" apply --verbose "$patch"
done
git clone --quiet --depth 1 --branch "$OPENFHE_PYTHON_TAG" \
  https://github.com/openfheorg/openfhe-python.git "$src/openfhe-python"

extra=()
openmp=ON
if [ "$(uname)" = "Darwin" ]; then
  jobs="$(sysctl -n hw.ncpu)"
  arch="${OPENFHE_ARCH:-$(uname -m)}"
  export MACOSX_DEPLOYMENT_TARGET="${MACOSX_DEPLOYMENT_TARGET:-11.0}"
  # Without OpenMP. PyTorch, scikit-learn and XGBoost bring their own copies of the OpenMP runtime on macOS, and one
  # more in the same process crashes: on Apple silicon, PyTorch segfaults in training once OpenFHE has been used.
  openmp=OFF
  extra=(-DCMAKE_OSX_ARCHITECTURES="$arch" -DCMAKE_OSX_DEPLOYMENT_TARGET="$MACOSX_DEPLOYMENT_TARGET")
else
  jobs="$(nproc)"
fi

# Portable build: no machine-specific instructions (WITH_NATIVEOPT=OFF), shared libraries only, OpenMP on
# except on macOS.
cmake -S "$src/openfhe-development" -B "$src/openfhe-build" "${extra[@]}" \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX="$prefix" \
  -DCMAKE_INSTALL_LIBDIR=lib \
  -DBUILD_SHARED=ON -DBUILD_STATIC=OFF \
  -DBUILD_UNITTESTS=OFF -DBUILD_EXAMPLES=OFF -DBUILD_BENCHMARKS=OFF -DBUILD_EXTRAS=OFF \
  -DWITH_OPENMP="$openmp" -DWITH_NATIVEOPT=OFF \
  -DGIT_SUBMOD_AUTO=OFF || {
  # the try_compile details of a failed configuration, for the CI log
  log="$src/openfhe-build/CMakeFiles/CMakeConfigureLog.yaml"
  [ -f "$log" ] && grep -n -B3 -A40 -i "openmp" "$log" | tail -200
  exit 1
}
cmake --build "$src/openfhe-build" --parallel "$jobs"
cmake --install "$src/openfhe-build"
echo "OpenFHE $OPENFHE_DEVELOPMENT_TAG installed in $prefix"
ls "$prefix/lib"
