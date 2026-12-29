#!/usr/bin/env bash
# Prepares a factory worktree: copies the untracked agent guidance of the main checkout. Copies, not links, so an
# agent here cannot change the main checkout. Unlike setup-worktree.sh it takes no .env, configs/, Claude settings,
# hooks or skills, because factory agents need none of them.
set -euo pipefail

cd "$(git rev-parse --show-toplevel)"
primary=$(git worktree list --porcelain | sed -n '1s/^worktree //p')
source=${QLSM_SOURCE_WORKTREE:-$primary}

for name in CLAUDE.md AGENTS.md .claude/rules; do
    if [[ -e $name || -L $name ]]; then
        continue
    fi
    if [[ -e $source/$name ]]; then
        mkdir -p "$(dirname "$name")"
        # -L copies what a link points to, so no link back to the main checkout remains.
        cp -RL "$source/$name" "$name"
    else
        echo "prepare: $source has no $name" >&2
    fi
done
