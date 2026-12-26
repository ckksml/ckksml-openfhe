"""Checks for new OpenFHE releases and moves the pins to them.

Reads the latest releases of openfhe-development and openfhe-python from the GitHub API. If either is newer than
versions.env, rewrites versions.env and the package version in pyproject.toml (the openfhe-python version; .postN
when only OpenFHE changed), and prints the new package version (nothing when the pins are current). The upstream
workflow then builds and tests every wheel on a branch.
"""

import json
import os
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPOS = {"OPENFHE_DEVELOPMENT_TAG": "openfheorg/openfhe-development", "OPENFHE_PYTHON_TAG": "openfheorg/openfhe-python"}


def latest_tag(repo: str) -> str:
    request = urllib.request.Request(f"https://api.github.com/repos/{repo}/releases/latest",
                                     headers={"Accept": "application/vnd.github+json"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)["tag_name"]


def key(tag: str) -> tuple[int, ...]:
    return tuple(int(part) for part in re.findall(r"\d+", tag))


def next_version(current: str, openfhe_python: str) -> str:
    base, _, post = current.partition(".post")
    return openfhe_python if base != openfhe_python else f"{openfhe_python}.post{int(post or 0) + 1}"


def main() -> None:
    env = ROOT / "versions.env"
    text = env.read_text(encoding="utf-8")
    pins = dict(re.findall(r"^(OPENFHE_[A-Z_]+)=(\S+)$", text, flags=re.MULTILINE))
    changed = False
    for name, repo in REPOS.items():
        tag = latest_tag(repo)
        if key(tag) > key(pins[name]):
            text = re.sub(rf"^{name}=\S+$", f"{name}={tag}", text, flags=re.MULTILINE)
            pins[name] = tag
            changed = True
    if not changed:
        return
    env.write_text(text, encoding="utf-8", newline="\n")
    pyproject = ROOT / "pyproject.toml"
    project = pyproject.read_text(encoding="utf-8")
    current = re.search(r'^version = "([^"]+)"$', project, flags=re.MULTILINE).group(1)
    version = next_version(current, pins["OPENFHE_PYTHON_TAG"].lstrip("v"))
    pyproject.write_text(project.replace(f'version = "{current}"', f'version = "{version}"', 1),
                         encoding="utf-8", newline="\n")
    print(version)


if __name__ == "__main__":
    main()
