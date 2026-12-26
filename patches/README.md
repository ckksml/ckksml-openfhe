# Patches

These are **not official OpenFHE patches**. We write them to have a platform working before the official release
covers it, and OpenFHE's authors have not reviewed them. When an official release makes a patch unnecessary, we remove
the patch and use the official code.

| Patch | OpenFHE | Why | Effect on results |
|---|---|---|---|
| [dependent-template.patch](dependent-template.patch) | 1.6.2 | One line omits the `template` keyword before a dependent member template. GCC accepts it; Apple Clang 21, needed for macOS, does not. | None: it only changes how the compiler reads the line. |

`ci/build_openfhe.sh` applies every `*.patch` here before the build, on every platform, and stops if one no longer
applies, which happens when a new OpenFHE release has changed or fixed the same lines: then update or remove the
patch.
