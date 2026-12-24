"""The OpenFHE Python bindings (openfhe-python), built as portable wheels for ckksml.

The API is that of the ``openfhe`` package: ``import ckksml_openfhe as openfhe`` works wherever
``import openfhe`` does. The module has its own name so that it can be installed next to the official
``openfhe`` package without conflict.
"""

from .openfhe import *  # noqa: F403
from .openfhe import __version__  # noqa: F401
