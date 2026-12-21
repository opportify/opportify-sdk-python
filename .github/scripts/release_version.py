#!/usr/bin/env python3
"""Release version helper for the PyPI publish workflow.

The GitHub release tag (vX.Y.Z) is the source of truth for the published
version. This script, run by .github/workflows/publish.yml and
.github/workflows/publish-dry-run.yml, turns the tag into a version, stamps it
into every file that carries the package version, checks the built artifacts
and checks PyPI. Standard library only.

Usage:
  release_version.py resolve <tag>            print the version for a tag (v1.2.3 -> 1.2.3)
  release_version.py apply <version>          write the version into the version files
  release_version.py verify-dist <version> [dist_dir]
                                              check dist/ holds exactly the sdist and
                                              wheel for <version>
  release_version.py check-pypi <version>     fail if <version> already exists on PyPI
"""

import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

PYPI_PROJECT = "opportify-sdk"
DIST_NAME = "opportify_sdk"
ROOT = Path(__file__).resolve().parents[2]

# Final releases (1.2.3) and PEP 440 pre-releases (1.2.3a1, 1.2.3b1, 1.2.3rc1).
VERSION_RE = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)((a|b|rc)(0|[1-9]\d*))?$")

# (file, pattern, replacement template). Each pattern must match exactly once.
VERSION_FILES = [
    ("src/opportify_sdk/_version.py",
     r'^__version__ = "[^"]*"$', '__version__ = "{v}"'),
    ("pyproject.toml",
     r'^version = "[^"]*"$', 'version = "{v}"'),
    ("src/openapi_client/__init__.py",
     r'^__version__ = "[^"]*"$', '__version__ = "{v}"'),
    ("src/fraud_intel_client/__init__.py",
     r'^__version__ = "[^"]*"$', '__version__ = "{v}"'),
    ("src/openapi_client/api_client.py",
     r"'OpenAPI-Generator/[^/']+/python'", "'OpenAPI-Generator/{v}/python'"),
    ("src/fraud_intel_client/api_client.py",
     r"'OpenAPI-Generator/[^/']+/python'", "'OpenAPI-Generator/{v}/python'"),
    ("src/openapi_client/configuration.py",
     r'"SDK Package Version: [^"]*"', '"SDK Package Version: {v}"'),
    ("src/fraud_intel_client/configuration.py",
     r'"SDK Package Version: [^"]*"', '"SDK Package Version: {v}"'),
]


def fail(message):
    print(f"::error::{message}", file=sys.stderr)
    sys.exit(1)


def validate(version):
    if not VERSION_RE.match(version):
        fail(f"'{version}' is not a valid release version. Expected X.Y.Z "
             "(optionally with a PEP 440 pre-release suffix such as 1.2.0rc1).")
    return version


def resolve(tag):
    tag = tag.strip()
    if not tag.startswith("v"):
        fail(f"Release tag '{tag}' must look like vX.Y.Z (for example v1.1.0).")
    print(validate(tag[1:]))


def apply(version):
    validate(version)
    for rel_path, pattern, template in VERSION_FILES:
        path = ROOT / rel_path
        text = path.read_text(encoding="utf-8")
        new_text, count = re.subn(pattern, template.format(v=version), text,
                                  flags=re.MULTILINE)
        if count != 1:
            fail(f"Expected exactly one version string in {rel_path}, found {count}.")
        path.write_text(new_text, encoding="utf-8")
        print(f"{rel_path}: {version}")


def verify_dist(version, dist_dir="dist"):
    validate(version)
    dist = ROOT / dist_dir
    found = sorted(p.name for p in dist.iterdir() if p.is_file())
    expected = sorted([f"{DIST_NAME}-{version}.tar.gz",
                       f"{DIST_NAME}-{version}-py3-none-any.whl"])
    if found != expected:
        fail(f"Built artifacts {found} do not match the release version; "
             f"expected {expected}.")
    print(f"Artifacts match {version}: {', '.join(found)}")


def check_pypi(version):
    validate(version)
    url = f"https://pypi.org/pypi/{PYPI_PROJECT}/{version}/json"
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            print(f"{PYPI_PROJECT} {version} is not on PyPI yet: OK to publish.")
            return
        fail(f"Could not check PyPI ({url}): HTTP {error.code}.")
    except urllib.error.URLError as error:
        fail(f"Could not reach PyPI ({url}): {error.reason}.")
    fail(f"{PYPI_PROJECT} {version} already exists on PyPI and PyPI never accepts "
         "the same version twice. Publish a new release with a higher tag.")


def main(argv):
    commands = {"resolve": (resolve, 1, 1), "apply": (apply, 1, 1),
                "verify-dist": (verify_dist, 1, 2), "check-pypi": (check_pypi, 1, 1)}
    if len(argv) < 2 or argv[1] not in commands:
        fail(__doc__)
    func, min_args, max_args = commands[argv[1]]
    args = argv[2:]
    if not min_args <= len(args) <= max_args:
        fail(__doc__)
    func(*args)


if __name__ == "__main__":
    main(sys.argv)
