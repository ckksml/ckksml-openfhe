"""Runs ckksml end to end on this wheel: encrypted predictions of a linear model and of a tree ensemble."""

import os

import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split

os.environ["CKKSML_BACKEND"] = "openfhe"

import ckksml  # noqa: E402
from ckksml.ckks.libraries import get_library  # noqa: E402
from ckksml.sklearn import LogisticRegression, RandomForestClassifier  # noqa: E402

library = get_library("openfhe")
assert library.distribution == "ckksml-openfhe", library.distribution

X, y = load_breast_cancer(return_X_y=True)
X_train, X_test, y_train, _ = train_test_split(X, y, test_size=0.2, random_state=0)
X_test = X_test[:16]

for model in (LogisticRegression(max_iter=5000), RandomForestClassifier(n_estimators=4, max_depth=3, random_state=0)):
    model.fit(X_train, y_train).compile(X_train)
    clear = model.predict(X_test)
    encrypted = model.predict(X_test, fhe="execute")
    agreement = float(np.mean(clear == encrypted))
    print(f"{type(model).__name__}: {agreement:.0%} of the encrypted predictions match the clear ones")
    assert agreement >= 0.9, agreement

print("ckksml", ckksml.__version__, "on ckksml-openfhe", library.version(), ": ok")
