# Releasing opportify-sdk

Publishing the GitHub release is the only manual step. The release tag decides the version on PyPI.

1. Merge pull requests into `main`. Release Drafter keeps a draft release up to date with the merged changes.
2. Check the draft's tag (`vX.Y.Z`, for example `v1.1.0`) and notes, then click **Publish release**.
3. The [Publish to PyPI](.github/workflows/publish.yml) workflow then:
   - turns the tag into the version (`v1.1.0` → `1.1.0`) and fails at once if the tag is not `vX.Y.Z` (a PEP 440 pre-release such as `v1.2.0rc1` is also accepted) or if that version is already on PyPI;
   - runs the tests;
   - writes the version into `src/opportify_sdk/_version.py`, `pyproject.toml` and the generated clients, builds the sdist and wheel, checks that both file names carry that version, and runs `twine check`;
   - uploads to PyPI and installs `opportify-sdk==X.Y.Z` back from PyPI to confirm it works.

You don't bump version files by hand. `src/opportify_sdk/_version.py` is the single source of truth that `setup.py` reads, and the workflow stamps it from the tag at build time. The copy on `main` is not bumped after a release, because GitHub Actions in this repository can't open pull requests. It only affects installs straight from the git source.

PyPI never accepts the same version twice. If a publish fails after the upload, publish a new release with a higher tag. Don't reuse the old tag.

Pull requests that change packaging or the release tooling run [Publish Dry Run](.github/workflows/publish-dry-run.yml). It goes through the same steps with a sample version and never uploads.
