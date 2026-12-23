#!/bin/bash
# Print public, own repos whose latest default-branch commit has a failed check. Exit 1 if there are any, 0 if none.
q='query($c:String){viewer{repositories(first:25,after:$c,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){pageInfo{hasNextPage endCursor} nodes{name defaultBranchRef{target{... on Commit{statusCheckRollup{state}}}}}}}}'
out=$(gh api graphql --paginate -f query="${q//\$c/\$endCursor}" --jq '.data.viewer.repositories.nodes[] | select(.defaultBranchRef.target.statusCheckRollup.state == "FAILURE") | .name') || exit 0
if [ "$1" = why ]; then
  me=$(gh api user --jq .login)
  for r in $(echo "$out" | head -3); do
    id=$(gh run list -R "$me/$r" --status failure -L 1 --json databaseId --jq '.[0].databaseId')
    echo "== $r"; gh run view "$id" -R "$me/$r" 2>&1 | head -25; gh run view "$id" -R "$me/$r" --log-failed 2>&1 | cut -f2- | tail -40
  done
  exit 0
fi
[ -z "$out" ] || { echo "failing checks: $(echo $out)"; exit 1; }
