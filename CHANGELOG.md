# Changelog

This lists the major versions, mainly what they break and how to upgrade.

For version `1.2.3`:

- `1` is the **major version**. A new one contains breaking changes, so upgrade with caution.
- `2` is the **minor version**. A new one adds or fixes something, without breaking anything.
- `3` is the **patch version**. It is only used for hotfixes to an already released version, and is
  always safe to upgrade to.

Minor and patch versions are not listed here. See the
[releases](https://github.com/Olindholm/pycli2/releases) for all versions.

## v1

The first stable version.

- **The argument of a `bool` parameter no longer takes a value.** Its flag gives `True`, and its negated flag gives
  `False`. To upgrade, replace `--x true` with `--x`, and `--x false` with `--no-x`.
- **A `bool` parameter cannot be combined with one named the same but starting with `no_`**, such as
  `json: bool` and `no_json: str`, as their flags clash. To upgrade, rename one of them.
- **Flags can no longer be shortened**, such as `--verb` for `--verbose`. To upgrade, write the whole
  flag.

## v0.1

Initial development. Until version `1`, any release may contain breaking changes.
