#!/usr/bin/env bash
# Prints the changelog for the documentation, from the notes of a new release and all before it.
#
#   changelog.sh v1 v1.4.0
#
# The earlier notes are read from GitHub, so corrections that are made there are included. Releases
# without notes are left out. Needs gh, and the same as release.sh.
set -euo pipefail

branch=$1
tag=$2

# Prints the notes on stdin, with their headings below that of the release.
section() { # TAG DATE
  local notes
  notes=$(tr -d '\r' | sed 's/^##/###/')
  if [ -n "$notes" ]; then printf '\n## %s\n\n_%s_\n\n%s\n' "$1" "$2" "$notes"; fi
}

new=$("$(dirname "$0")/release.sh" notes "$branch")
releases=$(gh api --paginate "repos/{owner}/{repo}/releases?per_page=100" --jq \
  '.[] | select(.draft | not) | "\(.tag_name) \(.published_at[:10]) \(.body // "" | @base64)"')

# The versions are left out of the navigation menu, as they become too many over time.
printf -- '---\ntocdepth: 1\n---\n\n# Changelog\n'
section "$tag" "$(date --utc +%F)" <<<"$new"
sort --version-sort --reverse <<<"$releases" | while read -r release date notes; do
  newest=$(printf '%s\n' "$release" "$tag" | sort --version-sort | tail -n 1)
  # Newer ones exist when an older major version is released.
  if [ "$newest" = "$tag" ]; then base64 --decode <<<"$notes" | section "$release" "$date"; fi
done
