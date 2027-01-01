#!/usr/bin/env bash
# Prints the changelog for the documentation: the notes of a new release, and of all before it.
#
#   changelog.sh v1 v1.4.0
#
# Only uses the Git history, so it gives the same result wherever the repository is hosted. Releases
# from before cliff.toml was added are left out. Needs the same as release.sh.
set -euo pipefail
shopt -s inherit_errexit

branch=$1
tag=$2
release=$(realpath "$(dirname "$0")/release.sh")

# Prints the notes on stdin, with their headings below that of the release.
section() { # TAG DATE
  local notes
  notes=$(sed -e 's/^##/###/' -e '/./,$!d')
  if [ -n "$notes" ]; then printf '## %s\n\n_%s_\n\n%s\n\n' "$1" "$2" "$notes"; fi
}

new=$("$release" notes "$branch")
section "$tag" "$(date --utc +%F)" <<<"$new"

# Each release gets the notes that it was published with, by only keeping the tags that existed then.
# They are removed from a copy, which shares its objects with this repository.
copy=$(mktemp --directory)
trap 'rm -rf "$copy"' EXIT
git clone --quiet --shared . "$copy/repository"
cp cliff.toml "$copy/repository/"
cd "$copy/repository"

git for-each-ref 'refs/tags/v*.*.*' --sort=-version:refname --sort=-creatordate \
  --format='%(refname:lstrip=2) %(creatordate:short) %(objectname)' >"$copy/releases"
while read -r old date commit; do
  git tag --delete "$old" >/dev/null
  # Newer ones exist when an older major version is released.
  newest=$(printf '%s\n' "$old" "$tag" | sort --version-sort | tail -n 1)
  if [ "$newest" = "$tag" ] && git cat-file -e "$commit:cliff.toml" 2>/dev/null; then
    notes=$("$release" notes "${old%%.*}" "$commit")
    section "$old" "$date" <<<"$notes" >"$copy/$old.md"
  fi
done <"$copy/releases"

cut -d ' ' -f 1 "$copy/releases" | sort --version-sort --reverse | while read -r old; do
  if [ -f "$copy/$old.md" ]; then cat "$copy/$old.md"; fi
done
