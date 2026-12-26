# Patches

Changes to the OpenFHE sources that a release needs to compile on one of our platforms. `ci/build_openfhe.sh`
applies every `*.patch` here before the build and stops if one no longer applies, which happens when a new OpenFHE
release has changed or fixed the same lines: then update or remove the patch.

| Patch | Why |
|---|---|
| `dependent-template.patch` | OpenFHE 1.6.2 omits the `template` keyword before a dependent member template. GCC accepts it, Apple Clang 21 does not. The generated code is the same. |
