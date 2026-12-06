# code-alignment — claude-desktop-context v26.11.17

Standing: PASS

## Identity
- Path: `/Users/sac/claude-desktop-context`
- Branch at generation: master
- HEAD: d70d86a29278deaa54b8b46192621dc493d84196
- Tracked files: 466
- Tracked docs markdown: 19

## Build manifests (tracked at the commit above)
- `Makefile`
- `Justfile`
- `CLAUDE.md`
- `README.md`

## Top-level layout (tracked file counts)
- `.`: 78
- `.lh`: 1
- `analysis`: 2
- `automation`: 53
- `commands`: 21
- `coordination`: 2
- `cron`: 15
- `docs`: 19
- `emergent-capabilities`: 10
- `evolution`: 7
- `hooks`: 2
- `innovations`: 6
- `insights`: 5
- `integrations`: 1
- `nuxt`: 43
- `osx_automation`: 1
- `patterns`: 12
- `prompts`: 4
- `protocols`: 2
- `scripts`: 54
- `spr_kernels`: 12
- `telemetry`: 98
- `test_patterns`: 5
- `updates`: 1
- `work`: 12

## Prior doc waves
- `docs/jira/v26.9.19`
- `docs/jira/v26.11.16`

## Falsifiers
- Any tracked path above absent at HEAD, or a count differing from `git ls-files`.
- HEAD sha not equal to or an ancestor of the live HEAD.

## Acceptance
```bash
python3 ~/zcode-cli/scripts/docs_v261117.py validate /Users/sac/claude-desktop-context
```
Expected: exit 0 and `PASS`.

## See Also
- `~/zcode-cli/scripts/docs_v261117.py`
