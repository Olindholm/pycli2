# PyCLI2

Turns Python functions into CLI programs, based on their typing.

## Language

**Parameter**: What a Python function declares, with a name, a type, and possibly a default.
_Avoid_: Option

**Argument**: What the CLI user passes for a **Parameter**. _Avoid_: Option

**Base Argument**: What the CLI user passes to the program itself, before the function name,
regardless of which function is selected. _Avoid_: Global option, default argument

**Flag**: The `--name` that identifies which **Parameter** an **Argument** is for. A **Base
Argument** also has one, which can be short, such as `-v`. _Avoid_: Option, switch

**Negated Flag**: The `--no-name` form of a **Flag**, which passes `False`. Only **Arguments** that
take **No Value** have one. _Avoid_: Off switch

**Shape**: How many values an **Argument** takes from the CLI, and in what form. Either **No
Value**, a **Single Value**, **Multiple Values**, or **Key-Value Pairs**. _Avoid_: Kind, argtype

**No Value**: The **Shape** of an **Argument** that is only a **Flag** or its **Negated Flag**, such
as for a bool. _Avoid_: Bool flag, toggle

**Single Value**: The **Shape** of an **Argument** that takes exactly one value, whatever type it is
converted to. _Avoid_: Scalar

**Multiple Values**: The **Shape** of an **Argument** that takes one or more values, such as for a
list, tuple, or set. _Avoid_: Sequence, array

**Key-Value Pairs**: The **Shape** of an **Argument** that takes one or more `KEY=VALUE` entries,
such as for a dict. _Avoid_: Mapping, map

**Release**: A published version of the package, such as `1.4.0`. Merging a change to the package
into a **Major Branch** creates one.

**Major Version**: The **Releases** that share the first number, such as `1`. Only a new one may
contain breaking changes. Before `1` it is `0.1`, which makes no such promise. _Avoid_: Release
series

**Major Branch**: The permanent branch that a **Major Version** is released from, such as `v1`.
Unreleased work waits on `master` until it is merged into one. _Avoid_: Release branch, maintenance
branch

**Hotfix**: A fix that is released for a **Major Version** without the unreleased work on `master`,
such as in `1.4.1`. Usually a **Backport**. _Avoid_: Patch

**Backport**: A copy of an already merged change, onto a **Major Branch** that needs it too. Usually
copied from `master`. _Avoid_: Port, cherry-pick
