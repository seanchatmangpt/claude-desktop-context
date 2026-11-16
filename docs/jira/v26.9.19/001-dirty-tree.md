# claude-desktop-context: commit or clean uncommitted changes

- Standing: OPEN
- Created: 2026-09-19 (v26.9.19 gh survey wave)
- Source: working tree dirty at survey time
- Evidence: `git status --porcelain` → 47 path(s) (tracked-modified: 40, untracked: 7); sample:  D .claude/NPM_TOKEN_REMINDER.md; D .claude/commands/auto.md; M CHECKPOINT_2025_06_30_EVENING_INNOVATION.md;?? Justfile;?? cdcs_v9.md;

## Work to complete
- Review the 40 tracked-modified path(s); commit them as atomic pieces on a purpose branch, or revert what is transient.
- For the 7 untracked path(s): add intentional files to git and commit; gitignore or delete build artifacts/temp files.
- Note: this survey's ticket files under docs/jira/v26.9.19/ are intentionally uncommitted; include or exclude them deliberately in the commit plan.

## Acceptance
- `git status --porcelain` is clean (except items deliberately deferred and recorded here).

## History
- 2026-09-19 | OPEN | survey found dirty tree | 47 paths (T40/U7) | commit/clean pending
