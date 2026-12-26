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
if [ "$(uname)" = "Darwin" ]; then
  jobs="$(sysctl -n hw.ncpu)"
  arch="${OPENFHE_ARCH:-$(uname -m)}"
  export MACOSX_DEPLOYMENT_TARGET="${MACOSX_DEPLOYMENT_TARGET:-11.0}"
  # Apple's compiler has no OpenMP runtime. Homebrew's libomp only supports the macOS release it was built on, so
  # libomp is compiled here, for the target architecture and the oldest supported macOS, from the LLVM release
  # pinned in versions.env. A Homebrew libomp on the build machine would shadow it.
  if [ -n "${CI:-}" ] && brew list libomp >/dev/null 2>&1; then brew uninstall --ignore-dependencies libomp; fi
  git clone --quiet --depth 1 --filter=blob:none --sparse --branch "$LLVM_OPENMP_TAG" \
    https://github.com/llvm/llvm-project.git "$src/llvm-project"
  git -C "$src/llvm-project" sparse-checkout set runtimes openmp cmake llvm/cmake llvm/utils third-party
  cmake -S "$src/llvm-project/runtimes" -B "$src/libomp-build" \
    -DLLVM_ENABLE_RUNTIMES=openmp \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX="$prefix" \
    -DCMAKE_OSX_ARCHITECTURES="$arch" \
    -DCMAKE_OSX_DEPLOYMENT_TARGET="$MACOSX_DEPLOYMENT_TARGET" \
    -DLIBOMP_ENABLE_SHARED=ON -DLIBOMP_INSTALL_ALIASES=OFF \
    -DLIBOMP_OMPT_SUPPORT=OFF -DLIBOMP_OMPD_SUPPORT=OFF -DOPENMP_ENABLE_OMPT_TOOLS=OFF \
    -DOPENMP_ENABLE_LIBOMPTARGET=OFF -DLLVM_INCLUDE_TESTS=OFF
  cmake --build "$src/libomp-build" --parallel "$jobs"
  cmake --install "$src/libomp-build"
  export CFLAGS="-I$prefix/include" CXXFLAGS="-I$prefix/include" LDFLAGS="-L$prefix/lib -Wl,-rpath,$prefix/lib"
  extra=(-DCMAKE_OSX_ARCHITECTURES="$arch" -DCMAKE_OSX_DEPLOYMENT_TARGET="$MACOSX_DEPLOYMENT_TARGET")
else
  jobs="$(nproc)"
fi

# Portable build: no machine-specific instructions (WITH_NATIVEOPT=OFF), shared libraries only, OpenMP on.
cmake -S "$src/openfhe-development" -B "$src/openfhe-build" "${extra[@]}" \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX="$prefix" \
  -DCMAKE_INSTALL_LIBDIR=lib \
  -DBUILD_SHARED=ON -DBUILD_STATIC=OFF \
  -DBUILD_UNITTESTS=OFF -DBUILD_EXAMPLES=OFF -DBUILD_BENCHMARKS=OFF -DBUILD_EXTRAS=OFF \
  -DWITH_OPENMP=ON -DWITH_NATIVEOPT=OFF \
  -DGIT_SUBMOD_AUTO=OFF || {
  # the try_compile details of a failed configuration, for the CI log
  log="$src/openfhe-build/CMakeFiles/CMakeConfigureLog.yaml"
  [ -f "$log" ] && grep -n -B3 -A40 -i "openmp" "$log" | tail -200
  exit 1
}
keep=(); if [ "$(uname)" = "Darwin" ]; then keep=(-- -k); fi
cmake --build "$src/openfhe-build" --parallel "$jobs" "${keep[@]}"
cmake --install "$src/openfhe-build"
echo "OpenFHE $OPENFHE_DEVELOPMENT_TAG installed in $prefix"
ls "$prefix/lib"
