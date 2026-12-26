# any-openfhe

[![PyPI version](https://img.shields.io/pypi/v/any-openfhe)](https://pypi.org/project/any-openfhe/)
[![Wheels](https://github.com/kanokobo/any-openfhe/actions/workflows/wheels.yml/badge.svg?branch=main&event=push)](https://github.com/kanokobo/any-openfhe/actions/workflows/wheels.yml?query=branch%3Amain)
[![OpenFHE version](https://img.shields.io/badge/dynamic/regex?url=https%3A%2F%2Fraw.githubusercontent.com%2Fkanokobo%2Fany-openfhe%2Fmain%2Fversions.env&search=OPENFHE_DEVELOPMENT_TAG%3Dv%28.%2B%29&replace=%241&label=OpenFHE&color=blue)](https://github.com/openfheorg/openfhe-development/releases)
[![Python 3.12 | 3.13 | 3.14](https://img.shields.io/badge/python-3.12%20%7C%203.13%20%7C%203.14-blue)](https://github.com/kanokobo/any-openfhe#readme)
[![Platforms: Linux | Windows | macOS](https://img.shields.io/badge/platform-Linux%20%7C%20Windows%20%7C%20macOS-blue)](https://github.com/kanokobo/any-openfhe#readme)
[![License: BSD-2-Clause](https://img.shields.io/badge/license-BSD--2--Clause-blue)](https://github.com/kanokobo/any-openfhe/blob/main/LICENSE)

[OpenFHE](https://github.com/openfheorg/openfhe-development) for Python, through its bindings
[openfhe-python](https://github.com/openfheorg/openfhe-python), installed with pip on Linux, Windows and macOS.

It was first made for [ckksml](https://github.com/kanokobo/ckksml), but it does not depend on it and can be used in any
project. It is not an official OpenFHE package.

The `openfhe` package on PyPI is built for Linux x86-64 only, on specific Ubuntu releases. This repository
compiles the same upstream sources into standard wheels for more systems:

| System | Python |
|---|---|
| Linux x86-64, glibc 2.28 or later (Ubuntu 20.04+, Debian 11+, RHEL 8+) | 3.12, 3.13, 3.14 |
| Linux ARM64, glibc 2.28 or later | 3.12, 3.13, 3.14 |
| Windows 10 or later, x86-64 | 3.12, 3.13, 3.14 |
| macOS 11 or later, Intel | 3.12, 3.13, 3.14 |
| macOS 11 or later, Apple silicon | 3.12, 3.13, 3.14 |

OpenFHE does not build with MSVC, the compiler of the official Windows Python, so the Windows wheels are compiled
with GCC's UCRT toolchain (MinGW-w64), which links to the same C runtime; the wheels carry the GCC runtime DLLs and
need nothing else installed.

## Why this package exists

ckksml had to run on platforms that the official packages do not cover yet. The same wheels are useful elsewhere:

- **OpenFHE in Python on Windows, without WSL**, or on Linux ARM64 and Intel Macs, without compiling anything.
- **Python 3.14**, or a Linux distribution other than the Ubuntu releases the official wheels target.
- **Teaching and workshops**: one `pip install` for a class with different computers.
- **Continuous integration**: tests of an OpenFHE project on several systems, without building OpenFHE in each job.
- **ARM servers and boards**, such as AWS Graviton or a 64-bit Raspberry Pi OS.
- **Any OpenFHE scheme**: everything in openfhe-python is included, so BFV, BGV, FHEW and TFHE as well as CKKS.

Feel free to use it in your project. If it helps you, please leave a star on this repository: it helps other people
find it.

It is not always identical to the official release. When something does not yet build or work on one of the platforms,
we may patch it here first. These patches are ours, made ahead of the official releases, and are not official OpenFHE
patches; each one is listed, with its reason, in [patches](https://github.com/kanokobo/any-openfhe/blob/main/patches). We follow the official releases: a weekly check
looks for a new one, which we then build, test and adopt, dropping the patches it makes unnecessary.

OpenFHE and its Python bindings are the work of their authors: please cite and credit them, and report problems of
these wheels here rather than to them.

## Installation

```bash
pip install any-openfhe
```

The module is `any_openfhe`, with the same API as `openfhe`:

```python
import any_openfhe as openfhe

params = openfhe.CCParamsCKKSRNS()
params.SetMultiplicativeDepth(2)
params.SetScalingModSize(50)
cc = openfhe.GenCryptoContext(params)
```

It has its own name so that it can be installed next to the official `openfhe` package without conflict.

On macOS, OpenFHE is compiled without OpenMP and computes on one thread. PyTorch, scikit-learn and XGBoost each bring
their own OpenMP runtime there, and one more in the same process makes PyTorch crash on Apple silicon.

## Versions

The package version is the openfhe-python release it contains: `any-openfhe 1.6.2.0` is openfhe-python 1.6.2.0 on
OpenFHE 1.6.2. A rebuild of the same release, for example on a newer OpenFHE, gets a `.postN` suffix. The pinned
releases are in [versions.env](https://github.com/kanokobo/any-openfhe/blob/main/versions.env).

## How the wheels are built

[.github/workflows/wheels.yml](https://github.com/kanokobo/any-openfhe/blob/main/.github/workflows/wheels.yml) uses [cibuildwheel](https://cibuildwheel.pypa.io):

1. [ci/build_openfhe.sh](https://github.com/kanokobo/any-openfhe/blob/main/ci/build_openfhe.sh) compiles OpenFHE at the pinned release, with the few compiler fixes in
   [patches](https://github.com/kanokobo/any-openfhe/blob/main/patches), once per platform: shared libraries, OpenMP on (except on macOS), and no machine-specific
   instructions (`WITH_NATIVEOPT=OFF`), so that the wheels run on any processor of their architecture.
2. [CMakeLists.txt](https://github.com/kanokobo/any-openfhe/blob/main/CMakeLists.txt) compiles the openfhe-python sources against it, once per Python version.
   Both macOS wheels are built on an Intel Mac, for macOS 11, the Apple silicon one by cross-compilation.
3. auditwheel (Linux), delvewheel (Windows) and delocate (macOS) copy the OpenFHE, OpenMP and compiler runtime
   libraries into each wheel. On Windows, OpenFHE and the extension are compiled with MinGW-w64 in MSYS2.
4. Each wheel is installed on a clean machine (Debian containers on Linux, a fresh runner without MSYS2 on
   Windows, fresh Intel and Apple silicon Macs), where the [tests of every scheme](https://github.com/kanokobo/any-openfhe/blob/main/tests) (CKKS, BFV, BGV, FHEW and
   TFHE) and encrypted predictions with ckksml must pass.

A version tag publishes the wheels only if every build and every test passed.
[.github/workflows/upstream.yml](https://github.com/kanokobo/any-openfhe/blob/main/.github/workflows/upstream.yml) checks for new OpenFHE releases every week, and
builds and tests them on a branch.

## Building locally

On Linux or macOS, with CMake 3.20+ and a C++17 compiler:

```bash
export OPENFHE_PREFIX="$HOME/openfhe" CMAKE_PREFIX_PATH="$HOME/openfhe"
bash ci/build_openfhe.sh
pip install .
pytest tests
```

## License

The packaging in this repository is under the [BSD 2-Clause License](https://github.com/kanokobo/any-openfhe/blob/main/LICENSE). The wheels contain OpenFHE and
openfhe-python (BSD 2-Clause), cereal and pybind11 (BSD 3-Clause), on Linux and Windows the OpenMP runtime
(libgomp, under the GPL 3 with the GCC Runtime Library Exception) and, on Windows, the GCC runtime (libgcc and
libstdc++, under the same exception) and winpthreads (MIT). Their license texts are in [licenses](https://github.com/kanokobo/any-openfhe/blob/main/licenses) and inside
each wheel.
