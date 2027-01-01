#!/usr/bin/env bash
# Decides what a Major Branch releases, from the commits that it hasn't released yet.
#
#   release.sh version v1 [COMMIT...]  Prints the next tag, or nothing if there is nothing to release.
#   release.sh notes v1 [COMMIT...]    Prints the release notes.
#   release.sh check v1 [COMMIT...]    Fails if there is a breaking change that v1 can't release.
#
# COMMIT is HEAD by default. Several are treated as if they were merged. Needs the full history, with
# tags, and jq. Set GIT_CLIFF to run git-cliff in another way than with pipx.
set -euo pipefail
shopt -s inherit_errexit # Or errors in $(...) would look like there is nothing to release.

command=$1
branch=$2
shift 2
[ $# -gt 0 ] || set -- HEAD

if [[ ! $branch =~ ^v(0|[1-9][0-9]*)$ ]]; then
  echo "Not a Major Branch: $branch" >&2
  exit 2
fi
major=${branch#v}

git_cliff() {
  # shellcheck disable=SC2086 # Can contain arguments.
  RUST_LOG=error ${GIT_CLIFF:-pipx run git-cliff==2.14.2} --config cliff.toml "$@"
}

# The latest release of this major version or, before its first one, of the versions before it.
latest=$(git tag --list | { grep -E '^v[0-9]+\.[0-9]+\.[0-9]+$' || true; } | sort -V |
  awk -F. -v major="$major" 'substr($1, 2) + 0 <= major + 0' | tail -n 1)

# The commits to release may not contain the latest release, for example when they are on master. A
# merge that is not on any branch lets git-cliff see them together.
parents=()
for commit in ${latest:+"$latest"} "$@"; do
  parents+=(-p "$(git rev-parse --verify "$commit^{commit}")")
done
merge=$(GIT_AUTHOR_NAME=release GIT_AUTHOR_EMAIL=release@localhost \
  GIT_COMMITTER_NAME=release GIT_COMMITTER_EMAIL=release@localhost \
  git commit-tree "$1^{tree}" "${parents[@]}" -m "Merge unreleased commits" 2>/dev/null)
range=${latest:+$latest..}$merge

# The commits that messages say they were copied from, by cherry-pick.sh or git cherry-pick -x.
origins() { sed -n 's/^(cherry picked from commit \([0-9a-f]\{40\}\))\r\{0,1\}$/\1/p'; }

# Leave out the originals of commits that were cherry-picked, since the copy is what gets listed.
skip=()
while read -r commit; do
  skip+=(--skip-commit "$commit")
done < <(git log --format=%B "$merge" | origins | sort -u)

# Leave out copies of what is already released, such as a fix that was made on this Major Branch and
# then copied to master.
if [ -n "$latest" ]; then
  released=$(git rev-list "$latest" && git log --format=%B "$latest" | origins)
  while read -r commit; do
    if git log -1 --format=%B "$commit" | origins | grep -Fxf <(echo "$released") >/dev/null; then
      skip+=(--skip-commit "$commit")
    fi
  done < <(git log --grep='^(cherry picked from commit ' --format=%H "$range")
fi

changes() {
  git_cliff "${skip[@]}" --context "$range" | jq --raw-output "[.[].commits[]] | $1"
}

next_version() {
  if [[ $latest != "$branch".* ]]; then
    # The first release of a Major Branch is the reason that it was created.
    if [ "$major" = 0 ]; then echo v0.1.0; else echo "v$major.0.0"; fi
    return
  fi

  local minor patch bump
  IFS=. read -r _ minor patch <<<"$latest"
  bump=$(changes 'if any(.breaking) then "major"
    elif any(.group | endswith("Features")) then "minor"
    elif length > 0 then "patch" else "none" end')
  case $bump in
    major) if [ "$major" = 0 ]; then echo "v0.$((minor + 1)).0"; else echo "v$((major + 1)).0.0"; fi ;;
    minor) echo "v$major.$((minor + 1)).0" ;;
    patch) echo "v$major.$minor.$((patch + 1))" ;;
  esac
}

case $command in
  version) next_version ;;
  notes) git_cliff "${skip[@]}" "$range" ;;
  check)
    version=$(next_version)
    if [ -n "$version" ] && [[ $version != "$branch".* ]]; then
      echo "Can't be released from $branch, because of these breaking changes:"
      changes '.[] | select(.breaking) | "- \(.message)"'
      echo "Run the workflow \"New Major Branch\" to release them as $version from ${version%%.*}."
      exit 1
    fi
    ;;
  *)
    echo "Unknown command: $command" >&2
    exit 2
    ;;
esac
