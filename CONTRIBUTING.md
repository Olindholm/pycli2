# Contributing

## Install locally

Install in edit mode, with dev dependencies using your python package manager of choice. E.g.
[pip](https://pip.pypa.io/en/stable/installation/) or [uv](https://docs.astral.sh/uv/).

```sh
uv pip install -e . --group dev
```

## Checks

Formatting and linting run with [pre-commit](https://pre-commit.com), locally and in CI. Install it
once to run them on every commit:

```sh
uvx pre-commit install
```

Or run them on all files:

```sh
uvx pre-commit run --all-files
```

## Workflow

Test-driven development is recommended:

1. Write a test for the behavior you want, or one that reproduces the bug.
2. Run it and check that it fails for the expected reason.
3. Write the simplest code that makes it pass.
4. Refactor if needed, keeping the tests green, and repeat.

### Keeping a branch up to date

Merge `master` into your branch, and resolve any conflicts in the merge commit.

```sh
git fetch origin
git merge origin/master
```

Avoid rebasing and force-pushing branches that are already pushed, as it destroys history.

### Merging

Pull requests are squashed into `master`, as a single commit with the title and description of the
pull request. This keeps the history short, with one commit per change. The title must therefore
follow the rules for commit messages below, and the description should say why.

A branch that was created from another one can get conflicts once that one is squashed. Merge
`master` into it to resolve them.

### Commit messages

These rules follow Git's own guidelines, so the history works well with Git's tools and reads the
same way as in many other projects.

- **Start with a type**, such as `feat:` or `fix:`, as in
  [Conventional Commits](https://www.conventionalcommits.org). It decides the next version. See
  [Choosing a type](#choosing-a-type).
- **Continue with a capital letter**, such as `feat: Add colors`, as in the template in [Pro
  Git][pro-git].
- **Leave out the full stop** at the end of the first line. The [Git project][git-project] does the
  same.
- **Write an instruction:** "Add", not "Added" or "Adds". This matches the messages that Git writes
  itself, for example for merges and reverts ([Pro Git][pro-git]).
- **Aim for at most 50 characters** in the first line, as [`git commit`][git-commit] recommends. Git
  uses this line as the title of the commit. The limit is 72, since GitHub cuts off longer titles.
- **Leave the second line blank** if more explanation follows. Git uses it to tell the title from
  the rest ([`git commit`][git-commit]).
- **Say why the change was made**, to help future developers ([Git project][git-project]). Wrap
  these lines at 72 ([Pro Git][pro-git]).

[git-commit]: https://git-scm.com/docs/git-commit#_discussion
[git-project]: https://git-scm.com/docs/SubmittingPatches#describe-changes
[pro-git]:
  https://git-scm.com/book/en/v2/Distributed-Git-Contributing-to-a-Project#_commit_guidelines

## Test

Run the type checks and the tests the same way as CI.

```sh
mypy .
pytest --doctest-modules
```

## Documentation

User documentation belongs in [docs/] only. The README is limited to a short introduction,
installation, a minimal usage example, and links. Don't document the same thing in both.

Build it with [Sphinx](https://www.sphinx-doc.org), and open `dist/html/index.html`:

```sh
sphinx-build -M html docs/ dist/
```

The documentation of all releases is published to [GitHub Pages][site] with each release. See the
[github-pages branch][github-pages] for how, and for its limitations.

<!-- Full URLs, since this file is also included in the Sphinx documentation. -->

[docs/]: https://github.com/Olindholm/pycli2/tree/master/docs
[github-pages]: https://github.com/Olindholm/pycli2/tree/github-pages
[site]: https://olindholm.github.io/pycli2/

## Branches and releases

Finished work gathers on `master`, which is never released by itself. Each major version is released
from its own permanent **Major Branch**, such as `v1`, whenever something is merged into it. This
way, you decide when to release, and can fix a release without also releasing all other work.

Versions are never written by hand. The titles of the pull requests decide both the version and the
release notes, using [git-cliff](https://git-cliff.org), and the version in `pyproject.toml` is
always `0`.

### Choosing a type

| Title                                                                    | Releases      |
| ------------------------------------------------------------------------ | ------------- |
| Any type with `!`, such as `feat!:`                                      | Major version |
| `feat:`                                                                  | Minor version |
| `fix:`, `perf:`, `revert:`, `docs:`                                      | Patch version |
| `docs(repo):`, `build:`, `chore:`, `ci:`, `refactor:`, `style:`, `test:` | Nothing       |

- `docs:` is for the documentation of the package, which is only published with a release.
  `docs(repo):` is for documentation about working in this repository, such as this file.
- Describe how to upgrade past a breaking change at the end of the description, after
  `BREAKING CHANGE:`. It is included in the release notes.
- On `v0`, breaking changes release a minor version instead, since nothing is stable yet.

Check the title before merging. It can't be corrected afterwards without rewriting history, and a
forgotten `!` would release a breaking change as a minor or patch version.

### Releasing

A pull request from `master` to the newest Major Branch is kept up to date automatically, and shows
the next version and its release notes. **Merge it to release.**

Pull requests into Major Branches are merged with a merge commit instead of being squashed.
Otherwise the separate changes would be lost, and Git would not know what is already released.

If it has conflicts, resolve them on a new branch, and merge that into the Major Branch instead:

```sh
git fetch origin
git switch --create release origin/master
git merge origin/v1
```

### Starting a new major version

Breaking changes can't be merged into an existing Major Branch, except `v0`. Once there is one on
`master`, all unreleased work waits for the next major version. To release it, run the workflow _New
Major Branch_ under _Actions_ on GitHub, or:

```sh
gh workflow run new-major-branch.yml -f branch=v2
```

This creates the branch from `master`, and **releases it right away**. The first release of a new
package is made the same way, with either `v0` or `v1`. Until then, nothing is released.

### Fixing an older release

Fix the bug on `master` first. After merging it, comment on the pull request with the Major Branches
to copy it to:

```text
/cherry-pick v1
```

This opens a pull request to each of them, and merging it releases the fix. If there are conflicts,
it is a draft that says how to resolve them. Only comments from people with write access count.

You can also run the script that this uses. It takes commits too, and doesn't change your own files
and branches:

```sh
.github/scripts/cherry-pick.sh 123 v1
.github/scripts/cherry-pick.sh 1a2b3c4 v1 v2
```

This also works for the newest Major Branch, to release a fix without everything else on `master`.

If the bug is no longer on `master`, open a pull request with the fix directly to the Major Branch.
There, every commit counts and not only the title, so give the fix a single `fix:` commit and use
types that release nothing for the others.

If a fix was made on a Major Branch first, copy it from there in the same way, to `master` too:

```text
/cherry-pick v1 master
```

A pull request is copied as a single commit with its title, so give it a title that could be used on
`master`. Keep the lines `(cherry picked from commit ...)` in the description of the new pull
request. They stop the fix from being released twice.

GitHub doesn't start the checks by itself on pull requests that were opened automatically. Click
_Approve workflows to run_ in them.
