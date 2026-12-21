# Single source of truth for the package version.
# setup.py reads it, and the publish workflow overwrites it with the release
# tag (vX.Y.Z -> X.Y.Z) before building, so the published version always
# matches the GitHub release. See RELEASING.md.
__version__ = "1.0.0"
