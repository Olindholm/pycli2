# Release from Major Branches

Unreleased work gathers on `master`, and is released by merging it into a permanent branch per major
version, such as `v1`. We used to release every merge to `master`, which gave many releases that did
not change the package, and no way to fix a release without also releasing everything after it.

An automated pull request from `master` to the newest Major Branch is kept up to date, but always
merged by hand. That merge is the decision to release.

The titles of the pull requests, which follow
[Conventional Commits](https://www.conventionalcommits.org), are the only source for both the
version and the changelog. [git-cliff](https://git-cliff.org) reads them from the git history:

| Title                               | Release                        |
| ----------------------------------- | ------------------------------ |
| Any type with `!`, such as `feat!:` | Major, from a new Major Branch |
| `feat:`                             | Minor                          |
| `fix:`, `perf:`, `docs:`            | Patch                          |
| `docs(repo):`, `ci:`, `test:` etc.  | None                           |

`docs:` is for the documentation of the package, which is only published with a release.
`docs(repo):` is for documentation about working in this repository.

A bug is fixed on `master` first, and then backported to the Major Branches that need it, by
cherry-picking it in an automated pull request. If the bug is no longer on `master`, it is fixed
directly on the Major Branch.

Pull requests are squashed into `master`, but merged into Major Branches with a merge commit. The
method depends only on the target branch, so that GitHub can enforce it.

## Considered Options

- **Release every merge to `master` as a minor version**, as we did before. Nobody had to classify
  changes, but it released too often, and the version said nothing about what a release contained.
- **Release `master` with a button.** It needs less automation, but a fix could only be released
  together with all other unreleased work, unless a branch was created for it anyway.
- **One branch per minor version**, as aiohttp has. Minor versions do not break anything, so users
  can upgrade to get a fix. More branches would only mean more backports.
- **Merge Major Branches back into `master`**, as in
  [git-flow](https://nvie.com/posts/a-successful-git-branching-model/). It avoids copied commits,
  but brings everything on the branch, so a fix could not be ported to selected branches only.
- **Merge commits into `master`.** They keep every commit, and never conflict with branches stacked
  on each other just because one was merged. Squashing is more conventional, works with standard
  tools, and leaves one commit per change. Conflicts it causes can be resolved with a normal merge.
- **Squash everywhere.** Squashing `master` into a Major Branch loses the individual changes, and
  makes later releases conflict, as git does not know what was already merged.
- **A hand-written `CHANGELOG.md` and `version.txt`.** They repeat what the titles say, and split
  the changelog over several places.
- **Commitizen or python-semantic-release.** Both also gave the right versions, but git-cliff is
  more widely used, and can leave specific commits out through its options.

## Consequences

- A squashed title cannot be corrected without rewriting history. A breaking change without `!`
  would be released as a minor or patch version, so titles must be checked before merging, and again
  in the release pull request.
- How to upgrade past a breaking change is described in its pull request, as a `BREAKING CHANGE:`
  footer.
- When unreleased work contains a breaking change, all of it waits for the new major version. The
  older Major Branches then only get backports and direct fixes.
- A fix that was already backported must be left out of the next release from `master`, or the
  changelog lists it twice. Backports therefore record the original commit, with
  `git cherry-pick -x`.
- The individual commits of a fix made directly on a Major Branch do count, so they must follow
  Conventional Commits too.
- Versions always have three parts, such as `1.4.0`, since git-cliff cannot read `1.4`.
