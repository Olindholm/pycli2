---
tocdepth: 1 # Leaves the versions out of the navigation menu, as they become too many over time.
---

# Changelog

```{include} _changelog.md

```

## v1.0

The first stable version.

- **The argument of a `bool` parameter no longer takes a value.** Its flag gives `True`, and its
  negated flag gives `False`. To upgrade, replace `--x true` with `--x`, and `--x false` with
  `--no-x`.
- **A `bool` parameter cannot be combined with one named the same but starting with `no_`**, such as
  `json: bool` and `no_json: str`, as their flags clash. To upgrade, rename one of them.
- **Flags can no longer be shortened**, such as `--verb` for `--verbose`. To upgrade, write the
  whole flag.

The versions `v1.1` to `v1.3` have no notes.

## v0.1

Initial development. Until version `1`, any release may contain breaking changes.
