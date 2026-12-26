"""Trains a small PyTorch network after OpenFHE has been used, and uses OpenFHE again.

Both in one process is what a ckksml user with PyTorch does. It crashed on Apple silicon when the wheel carried an
OpenMP runtime of its own.
"""

import os

os.environ["CKKSML_BACKEND"] = "openfhe"

from ckksml.sklearn import LogisticRegression  # noqa: E402
from sklearn.datasets import load_breast_cancer  # noqa: E402

X, y = load_breast_cancer(return_X_y=True)
model = LogisticRegression(max_iter=5000).fit(X, y)
model.compile(X)
before = model.predict(X[:16], fhe="execute")

import torch  # noqa: E402  (after OpenFHE: this order crashed)

network = torch.nn.Sequential(torch.nn.Linear(20, 64), torch.nn.ReLU(), torch.nn.Linear(64, 2))
optimizer = torch.optim.Adam(network.parameters())
data = torch.randn(2000, 20)
for _ in range(50):
    optimizer.zero_grad()
    network(data).square().mean().backward()
    optimizer.step()

assert (model.predict(X[:16], fhe="execute") == before).all()
print("PyTorch", torch.__version__, "with", torch.get_num_threads(), "threads next to OpenFHE: ok")
