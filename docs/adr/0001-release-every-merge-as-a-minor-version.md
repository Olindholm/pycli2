# Release every merge as a minor version

Every merge to `master` is released automatically, so we want nobody to have to classify each change.
We follow semantic versioning, but only the major version is set by hand, in `version.txt`. Each merge
then releases the next minor version, whether it adds a feature or fixes a bug. The patch version is
reserved for hotfixes, branched off from an older release.

Until the package is stable, `version.txt` contains `0.1`, and the releases are `0.1.N`. For the first
stable version it becomes `1`, and the releases `1.N`.

## Considered Options

- **Bump the patch version for bug fixes**, as semantic versioning describes. It requires deciding
  between minor and patch for every merge, and takes the numbers that hotfixes need: if `master` had
  released `1.4.1`, a hotfix to `1.4` could not be called that.

## Consequences

- A breaking change must update `version.txt` in the same pull request. Otherwise it is released as a
  minor version.
