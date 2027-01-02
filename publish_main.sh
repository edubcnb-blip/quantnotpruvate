#!/usr/bin/env bash
# Retry only a verified concurrent *forward* movement of main.
# Never force-push, reset a snapshot, or resolve data conflicts automatically.
set -euo pipefail
if [[ "$(git symbolic-ref --quiet --short HEAD)" != main ]]; then
  echo "PUBLICATION_REFUSED_NOT_MAIN" >&2
  exit 1
fi
for attempt in 1 2 3; do
  git fetch origin refs/heads/main:refs/remotes/origin/main
  base=$(git rev-parse refs/remotes/origin/main)
  git rebase "$base"
  candidate=$(git rev-parse HEAD)
  if git push origin HEAD:refs/heads/main; then
    echo "PUBLICATION_COMMITTED $candidate attempt=$attempt"
    exit 0
  fi

  # A push can be rejected if another workflow or merge advances main in
  # the interval after fetch. Check the actual remote history before retrying.
  git fetch origin refs/heads/main:refs/remotes/origin/main
  remote=$(git rev-parse refs/remotes/origin/main)
  if git merge-base --is-ancestor "$candidate" "$remote"; then
    echo "PUBLICATION_ALREADY_RECORDED $candidate"
    exit 0
  fi
  if [[ "$remote" == "$base" ]] || ! git merge-base --is-ancestor "$base" "$remote"; then
    echo "PUBLICATION_FAILED_NO_FORWARD_RACE" >&2
    exit 1
  fi
  echo "PUBLICATION_REMOTE_ADVANCED attempt=$attempt" >&2
done
echo "PUBLICATION_RETRY_LIMIT" >&2
exit 1
