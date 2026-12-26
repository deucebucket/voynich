#!/usr/bin/env bash
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
# Commit explicit paths onto branch round/23-sentence-frames through a temporary index,
# leaving the working tree and the normal index untouched.
# usage: commit23.sh "message" path [path ...]
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
BR=refs/heads/round/23-sentence-frames
msg="$1"; shift
parent=$(git rev-parse -q --verify "$BR" || git rev-parse origin/main)
export GIT_INDEX_FILE="$(mktemp -u)"
git read-tree "$parent"
git add -f -- "$@"
tree=$(git write-tree)
commit=$(printf '%s\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: [removed]\n' "$msg" | git commit-tree "$tree" -p "$parent")
git update-ref "$BR" "$commit"
rm -f "$GIT_INDEX_FILE"
echo "$commit"
