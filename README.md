# ckksml-openfhe

Portable wheels of the [OpenFHE](https://github.com/openfheorg/openfhe-development) Python bindings
([openfhe-python](https://github.com/openfheorg/openfhe-python)), built for [ckksml](https://github.com/ckksml/ckksml).

The `openfhe` package on PyPI is built for Linux x86-64 only, on specific Ubuntu releases. This repository
compiles the same upstream sources into standard wheels for more systems:

| System | Python |
|---|---|
| Linux x86-64, glibc 2.28 or later (Ubuntu 20.04+, Debian 11+, RHEL 8+) | 3.12, 3.13, 3.14 |
| Linux ARM64, glibc 2.28 or later | 3.12, 3.13, 3.14 |
| Windows 10 or later, x86-64 | 3.12, 3.13, 3.14 |
| macOS 11 or later, Intel | 3.12, 3.13, 3.14 |
| macOS 11 or later, Apple silicon | 3.12, 3.13, 3.14 (built; published once tested on Apple silicon) |

OpenFHE does not build with MSVC, the compiler of the official Windows Python, so the Windows wheels are compiled
with GCC's UCRT toolchain (MinGW-w64), which links to the same C runtime; the wheels carry the GCC runtime DLLs and
need nothing else installed.

## Why this package exists

We made it for the ckksml project, so that ckksml runs on more platforms without waiting for the official packages
to cover them. It does not depend on ckksml, so it may be useful to you too:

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
patches; each one is listed, with its reason, in [patches](patches). We follow the official releases: a weekly check
looks for a new one, which we then build, test and adopt, dropping the patches it makes unnecessary.

This is not an official OpenFHE project. OpenFHE and its Python bindings are the work of their authors: please cite
and credit them, and report problems of these wheels here rather than to them.

## Installation

```bash
pip install ckksml-openfhe
```

The first release on PyPI is in preparation; until then this command does not find the package.

The module is `ckksml_openfhe`, with the same API as `openfhe`:

```python
import ckksml_openfhe as openfhe

params = openfhe.CCParamsCKKSRNS()
params.SetMultiplicativeDepth(2)
params.SetScalingModSize(50)
cc = openfhe.GenCryptoContext(params)
```

It has its own name so that it can be installed next to the official `openfhe` package without conflict.

## Versions

The package version is the openfhe-python release it contains: `ckksml-openfhe 1.6.2.0` is openfhe-python
1.6.2.0 on OpenFHE 1.6.2. A rebuild of the same release gets a `.postN` suffix. The pinned releases are in
[versions.env](versions.env).

## How the wheels are built

[.github/workflows/wheels.yml](.github/workflows/wheels.yml) uses [cibuildwheel](https://cibuildwheel.pypa.io):

1. [ci/build_openfhe.sh](ci/build_openfhe.sh) compiles OpenFHE at the pinned release, with the few compiler fixes in
   [patches](patches), once per platform: shared libraries, OpenMP on, and no machine-specific instructions
   (`WITH_NATIVEOPT=OFF`), so that the wheels run on any processor of their architecture.
2. [CMakeLists.txt](CMakeLists.txt) compiles the openfhe-python sources against it, once per Python version.
   On macOS, the OpenMP runtime (libomp) is compiled first from the LLVM release in versions.env, for the
   target architecture and macOS 11; both macOS wheels are built on an Intel Mac, the Apple silicon one by
   cross-compilation.
3. auditwheel (Linux), delvewheel (Windows) and delocate (macOS) copy the OpenFHE, OpenMP and compiler runtime
   libraries into each wheel. On Windows, OpenFHE and the extension are compiled with MinGW-w64 in MSYS2.
4. Each wheel is installed on a clean machine (Debian containers on Linux, a fresh runner without MSYS2 on
   Windows, a fresh Intel Mac), where the [CKKS tests](tests) and an end-to-end run of ckksml with encrypted
   predictions must pass.

A version tag publishes the wheels only if every build and every test passed. The Apple silicon wheels are tested on
an Apple silicon runner when the repository variable `MACOS_ARM64_TESTS` is `true`, and only tested wheels are
published: until then a release leaves them out.
[.github/workflows/upstream.yml](.github/workflows/upstream.yml) checks for new OpenFHE releases every week and
opens a pull request that builds and tests them.

## Building locally

On Linux or macOS, with CMake 3.20+ and a C++17 compiler (on macOS the script also builds libomp):

```bash
export OPENFHE_PREFIX="$HOME/openfhe" CMAKE_PREFIX_PATH="$HOME/openfhe"
bash ci/build_openfhe.sh
pip install .
pytest tests
```

## License

The packaging in this repository is under the [BSD 2-Clause License](LICENSE). The wheels contain OpenFHE and
openfhe-python (BSD 2-Clause), cereal (BSD 3-Clause), the OpenMP runtime (libgomp on Linux and Windows, under the
GPL 3 with the GCC Runtime Library Exception, and LLVM libomp on macOS, under Apache 2.0 with LLVM exceptions) and,
on Windows, the GCC runtime (libgcc, libstdc++, under the same exception) and winpthreads (MIT). Their license texts
are in [licenses](licenses) and inside each wheel.
