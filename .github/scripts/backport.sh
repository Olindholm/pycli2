#!/usr/bin/env bash
# Copies a merged pull request to the Major Branches in its labels, such as "backport v1".
#
# Needs these variables: NUMBER, TITLE and COMMIT of the pull request, and its LABELS, as JSON.
set -euo pipefail

git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"

backport() {
  local branch=$1
  local head=backport/$NUMBER-$branch
  local body="Backport of #$NUMBER to \`$branch\`. Merge this to release it."
  local options=()

  if ! git rev-parse --quiet --verify "origin/$branch" >/dev/null; then
    gh pr comment "$NUMBER" --body "Can't backport to \`$branch\`, since there is no such branch."
    return
  fi
  if git rev-parse --quiet --verify "origin/$head" >/dev/null ||
    [ -n "$(gh pr list --state all --head "$head" --json number --jq '.[].number')" ]; then
    echo "Already backported to $branch."
    return
  fi

  git switch --quiet --create "$head" "origin/$branch"
  if ! git cherry-pick -x "$COMMIT"; then
    local conflicts
    conflicts=$(git diff --name-only --diff-filter=U)
    if [ -z "$conflicts" ]; then
      git cherry-pick --abort
      gh pr comment "$NUMBER" --body "Not backported to \`$branch\`, since it changes nothing there."
      return
    fi

    # Without cleaning up the message, which would remove Markdown headings.
    git add --all
    git log -1 --format=%B "$COMMIT" >"$RUNNER_TEMP/message"
    printf '\n(cherry picked from commit %s)\n' "$COMMIT" >>"$RUNNER_TEMP/message"
    git commit --quiet --cleanup=verbatim --file="$RUNNER_TEMP/message"

    local file files=""
    while read -r file; do files+="- \`$file\`"$'\n'; done <<<"$conflicts"

    options=(--draft)
    body+="

**These files have conflicts**, which are committed as they are. Some may have no conflict markers,
such as files that don't exist on \`$branch\`:

$files
Resolve them in a new commit, such as \`chore: Resolve conflicts\`:

\`\`\`sh
git fetch origin
git switch $head
\`\`\`"
  fi

  # Fails for changes to workflows, for example, which GitHub doesn't let a workflow push.
  if ! git push --quiet origin "$head"; then
    gh pr comment "$NUMBER" --body "Couldn't push the backport to \`$branch\`. To do it by hand:

\`\`\`sh
git fetch origin
git switch --create $head origin/$branch
git cherry-pick -x $COMMIT
git push --set-upstream origin $head
\`\`\`"
    return 1
  fi
  gh pr create --head "$head" --base "$branch" --title "$TITLE" --body "$body" "${options[@]}"
}

failed=0
while read -r branch; do
  # In a subshell with its own errexit, which "||" would turn off.
  set +e
  (
    set -e
    backport "$branch"
  )
  status=$?
  set -e
  [ "$status" = 0 ] || failed=1
done < <(jq --raw-output '.[] | capture("^backport (?<branch>v[0-9]+)$").branch' <<<"$LABELS")
exit "$failed"
