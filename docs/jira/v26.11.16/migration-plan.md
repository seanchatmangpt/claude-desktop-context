# claude-desktop-context migration plan v26.11.16

Standing: UNVERIFIED

## Identity
- Path: /Users/sac/claude-desktop-context
- Remote: https://github.com/seanchatmangpt/claude-desktop-context.git (origin/master)
- Branch: master@a5b776f; last commit 2026-08-23; 22 commits; 269 MB
- Languages/build: shell/Python scripts, Justfile, Makefile; CLAUDE.md present
- Nested repos:
  - semantic-chat-ui — VENDOR clone of https://github.com/nuxt-ui-pro/chat.git main@706963e
    (dirty 4, untracked 17, 1.8 MB)
  - web-ui — VENDOR clone of https://github.com/nuxt-ui-pro/dashboard.git main@33ad517
    (dirty 3, untracked 379, 39 MB)

## Observed state
- Dirty 40: mostly deletions — memory/ (19), automation/ (12: agents, gap_fillers),
  agents/ (2 .gitkeep), .claude/ (2), patterns, session_recovery.spr, CHECKPOINT_* modified
- Untracked 9: Justfile, cdcs_v9.md, checkpoint.marker, checkpoint_*.md (2), docs/jira/,
  owl_integration_v8_part1.py, owl_integration_v8_part2.py
- Ahead 0 / behind 0; stash 0; unpushed branches 0
- Big dirs: telemetry/ 112 MB, automation/ 112 MB, web-ui/ 39 MB; .git only 2.3 MB
- Submodules: none registered (both nested UIs are unregistered clones)

## What it is
"CDCS v8.0" — a self-described self-healing context/memory system for Claude Desktop with
SPR priming, checkpoints, automation agents and telemetry. Largely prose + scripts.

## Classification
WARM (census agrees; last real commit 2026-08-23, local churn since)

## Migration risk
MEDIUM. 40 dirty files are mostly deletions (memory/, automation/) which are recoverable
from HEAD; the real loss is the 9 untracked files (cdcs_v9.md, checkpoints, owl_integration
scripts) and 112 MB telemetry/ if it is untracked data. No secrets seen (a deleted
NPM_TOKEN_REMINDER.md exists in history — check it contains no token).

## Recommended action
COMMIT-PUSH
1. `cd /Users/sac/claude-desktop-context && git status --porcelain | head -60` — review.
2. DECISION: are the memory/ + automation/ deletions intentional? If yes commit them.
3. `git add -A -- . ':!web-ui' ':!semantic-chat-ui' && git commit -m "chore: v9 checkpoint"`
4. `git push origin master`.
5. DECISION: telemetry/ (112 MB) — if untracked raw data, RSYNC-COPY to archive or drop.
6. web-ui/ and semantic-chat-ui/ — VENDOR-RECLONE from nuxt-ui-pro if still needed.
7. Re-clone on new machine (small .git); do not copy the 269 MB tree.

## First commands on the new machine
`git clone https://github.com/seanchatmangpt/claude-desktop-context.git && just --list`
(no build gate; verify manifest.yaml loads per CLAUDE.md boot sequence)

## See Also
- ../v26.9.19/
- /Users/sac/docs/jira/v26.11.16/README.md (master index)
