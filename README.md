# claude-desktop-context (CDCS)

`claude-desktop-context` is the Claude Desktop Context System (CDCS): a personal, macOS-oriented
workspace of shell scripts, Python helpers, Makefile recipes and Markdown prompts that tries to keep
context for Claude Code and Claude Desktop sessions across restarts. There is no package manifest
(no `Cargo.toml`, `pyproject.toml` or root `package.json`); the system describes itself in
`manifest.yaml` (`system-name: "Claude Desktop Context System (CDCS)"`, `version: "8.0.0"`), and the
behaviour it wants Claude to follow lives in `CLAUDE.md` ("CDCS Auto-Boot Instructions for Claude Code
with Latent Priming (v3.0)"). Its main idea is to compress session history into small
"Sparse Priming Representation" (SPR) files under `spr_kernels/`, then reload those instead of whole
transcripts. It is a single-user working directory that was committed as-is, not a library or product.

## What is in the tree

Paths below were checked against `git ls-tree -r --name-only HEAD` at commit a37868b213.

| Path | Contents |
|------|----------|
| `manifest.yaml` | CDCS self-description: file-operation chunk sizes, memory and pattern settings |
| `CLAUDE.md` | Auto-boot protocol Claude Code is expected to run at session start |
| `Makefile`, `Justfile` | Command entry points (see below) |
| `spr_kernels/` | 9 `*.spr` kernels plus `MOBILE_SYSTEM_PROMPT.md`, `.active_kernel`, `.activation_log` |
| `scripts/` | 54 files: session save/recover, SPR generate/validate, priority analysis, MCP test harnesses |
| `innovations/` | 5 Python modules that apply WeaverGen's patterns to CDCS (see below) |
| `automation/` | 50 files: autonomous loop, cron setup, Ollama helpers, OpenTelemetry collector configs |
| `telemetry/` | 98 files: OTel libraries, trace-to-Mermaid visualizers, dashboards, generated trace diagrams |
| `cron/` | `cdcs.crontab` plus hourly, daily and weekly schedule scripts |
| `patterns/` | `current_patterns.yaml`, `grammar.yaml`, `template.yaml`, a JSON pattern cache |
| `evolution/` | `lineage.md`, integrated and pending "mutation" notes |
| `emergent-capabilities/`, `insights/` | Dated capability notes and generated analysis reports |
| `commands/`, `hooks/`, `prompts/`, `protocols/` | Markdown command specs (`auto.md`, `cdcs/status.md`, `pattern/discover.md`) and hooks |
| `docs/` | Setup notes for Claude Code MCP, semantic commands, `jira/` survey snapshots |
| `nuxt/` | A `nuxt-cdcs-enhanced` Nuxt package with cucumber features and spec files (see below) |
| `work/` | Per-project session notes (CLIAPI, WeaverGen) |
| `SYSTEM_PROMPT_v*.md`, `CHECKPOINT_*.md`, `cdcs_v9.md` | Versioned system prompts and dated checkpoint notes |

Directory file counts above come from
`git ls-tree -r --name-only HEAD -- <dir> | grep -vc '\.gitkeep$'` run per directory.

Things the previous README listed that are not in the tree at HEAD:

- `memory/` and `agents/` do not exist. `hooks/on_continue.md` and the `Makefile` reference
  `memory/sessions/current.link`, but that path is not tracked; a root-level `current.link` is.
- `web-ui/` and `semantic-chat-ui` are gitlinks (mode 160000, commits 4a77b9c2 and 7e9897eb0)
  with no `.gitmodules`, so the `dev`, `build`, `lint` and `test` recipes find nothing to run there.
- Eleven empty stray files sit at the root with names such as `B{Trace`, `C[Fix`, `K[Target:` and
  a file whose name is `K\necho `, consistent with an accidental shell redirect. They are harmless.
  The only other zero-size root blob is `.spr_disabled`, a named marker rather than a stray.

## Commands

The `Makefile` (399 lines, `.DEFAULT_GOAL := help`) is the real command surface. Running `make` with
no target prints each recipe that carries a `## description` (the `help` recipe greps for `## `);
the eight `turbo-*` and `test-*` targets have no description and are omitted from that listing.
The previous README named two targets that do **not** exist: `heal` and `infinite`. Targets that do
exist and are worth knowing:

| Target | What it runs |
|--------|--------------|
| `status` | `scripts/health_check_spr.sh`, the active session link, SPR kernels, running dev servers |
| `work` | `scripts/suggest_work_items_simple.sh` (falls back to `suggest_work_items.sh`) |
| `save` | `scripts/save_session.sh` then `scripts/spr_generator.sh` |
| `recover` | `scripts/recover_session_spr.sh` |
| `spr` | `spr-generate` plus `spr-validate` |
| `spr-status` | Lists `spr_kernels/*.spr` and prints `.activation_log` |
| `spr-activate KERNEL=<name>` | `scripts/activate_spr.sh <name>` |
| `analyze`, `predict`, `optimize` | `scripts/analyze_priorities.sh`, `predict_requirements.sh`, `optimize_token_usage.sh` |
| `think` | `analyze` + `predict` + `work` |
| `morning` | `status` + `work` |
| `evening` | `save` + `spr` + `trace` |
| `auto` | `automation/autonomous_loop.sh` |
| `cron`, `cron-stop` | `automation/setup_cron.sh`, `automation/disable_cron.sh` |
| `evolve`, `self-improve` | `scripts/evolve_sprs.sh`, `scripts/self_improvement.sh` |
| `dashboard`, `check` | `telemetry/claude_dashboard.sh`; `make -s status` plus `telemetry/trace_monitor_quick.sh` |
| `help` | Lists the described targets (the default goal) |

Most recipes swallow errors with `|| echo "... not available"`, so a quiet `status` run means the
script ran, not that it passed. The `dev`, `build`, `lint` and `test` recipes shell out to the
`pnpm` runner inside the two gitlink directories above and are no-ops in a fresh clone. The
`Justfile` only forwards: its `dev`, `test` and `build` recipes call the same Makefile targets,
`polish` maps to `lint`, and `ci` is `polish` then `test`.

## Slash commands: what is actually present

The previous README presented `/continue`, `/scale`, `/infinite`, `/compound`, `/heal`, `/switch`,
`/validate`, `/bootstrap`, `/prime`, `/patterns` and `/auto` as a working command system. At HEAD the
`commands/` directory holds four command specs only: `auto.md`, `cdcs/status.md`, `pattern/discover.md`
and `semantic_tree.md` (plus tree/setup helper scripts). `docs/claude-commands.md` titles its own
list "Proposed Commands". `scripts/claude` and `scripts/claude_commands.py` implement an interactive
prompt (`claude> `) that dispatches a 29-name registry of its own (`continue`, `spr`, `prime`,
`validate`, `evolve`, ...), only `auto` and `patterns` of which also have a `commands/*.md` spec.
Treat anything else in the older README as a design note, not a runnable command.

## Innovation modules (`innovations/`)

Five standalone Python modules that apply WeaverGen's patterns to CDCS (`innovations/README.md` is
titled "WeaverGen Patterns Applied" and says they were "inspired by the successful patterns that
unblocked WeaverGen"), carrying no third-party imports beyond the standard library in their headers:

| Module | Lines | Docstring purpose |
|--------|-------|-------------------|
| `direct_session_parser.py` | 365 | Parse CDCS session files directly, without external dependencies |
| `dual_mode_recovery.py` | 479 | Session recovery that works from partial or corrupted data |
| `multi_agent_session_validator.py` | 466 | Validate session continuity with several specialist checks in parallel |
| `template_learner.py` | 576 | Learn reusable templates from past sessions and commands |
| `innovation_integration.py` | 447 | Run the four modules together and score their combined result |

Line counts are from `git show HEAD:innovations/<file> | wc -l`. They are scripts to read and adapt,
not an installed package; there is no test file for them in the tree.

## `nuxt/` package

`nuxt/package.json` defines `nuxt-cdcs-enhanced` (version 1.0.0, private): a Nuxt 3 project that
applies the SPR idea to Nuxt development, with eight kernels in `nuxt/spr_kernels/`, Gherkin features
in `nuxt/features/`, and specs under `nuxt/test/`. Caveats before relying on it:

- Only 8 files exist in `nuxt/scripts/`, but `package.json` references 23 `node scripts/...` entries.
  16 referenced scripts are absent, for example `analyze-nuxt-patterns.js`, `generate-nuxt-spr.js`,
  `validate-nuxt-spr.js`, `health-check-nuxt.js` and `lighthouse-audit.js`, so the recipes that call
  them fail. Present: `activate-nuxt-spr.js`, `benchmark-nuxt-performance.js`,
  `enhanced-auto-predict.js`, `extract-nuxt-patterns.js`, `nuxt-development-loop.js`,
  `nuxt-pattern-analyzer.js`, `predict-nuxt-needs.js`, `validate-coverage.js`.
- There is no `nuxt.config.ts`, `app.vue` or `pages/` directory at HEAD, so `nuxt dev` has no
  application to serve; the package is the automation layer only.
- Absent-file list derived by extracting `scripts/*.js` names from `nuxt/package.json` and testing
  each with `git cat-file -e HEAD:nuxt/<name>`.

## Automation, telemetry and cron

- `automation/` holds `autonomous_loop.sh`, `setup_cron.sh`/`disable_cron.sh`, Ollama helper scripts,
  `requirements.txt` (numpy, psutil, networkx, scikit-learn), and `advanced_loops/` with a
  self-healing loop, an OTel base agent and an intelligent cron scheduler.
- `telemetry/` is the largest directory (98 files): `otel_lib*.sh` variants, Mermaid trace
  visualizers, dashboards, and generated per-trace diagrams under `telemetry/diagrams/`.
  Collector configs live in `telemetry/config/` and `automation/telemetry/`.
- `cron/cdcs.crontab` plus `cron/schedules/{hourly,daily,weekly}` define the periodic jobs;
  `cron/scripts/` holds the per-job helpers (entropy analyzer, memory monitor, context aggregator).

The `innovation_integration.py` module imports its siblings with relative imports
(`from .direct_session_parser import ...`) and `innovations/` has no `__init__.py`, so it has to be
run as a module from the repository root rather than as a loose script.

## Getting started

This is a personal workspace, so "install" means cloning into the path its scripts hard-code.
`Makefile` sets `CDCS_HOME ?= /Users/sac/claude-desktop-context`, `scripts/claude` sets
`CDCS_PATH="/Users/sac/claude-desktop-context"`, and `CLAUDE.md` gives the same absolute path. To use
it somewhere else, expect to edit those three files plus the `hooks/*.md` and `scripts/*.sh` paths.

1. Clone to `/Users/sac/claude-desktop-context` (or adjust the paths above).
2. Run `make` with no arguments to see the target list, then the `status` target to check kernels.
3. Read `CLAUDE.md` for the boot protocol Claude Code is expected to follow, and
   `docs/system-prompt-selection-guide.md` to choose among the `SYSTEM_PROMPT_v*.md` files.
4. For the Python helpers in `automation/`, install `automation/requirements.txt`; the
   `innovations/` modules need only the standard library.
5. Claude Code MCP setup notes are in `docs/claude-code-mcp-setup.md` and
   `docs/claude-mcp-corrected-setup.md`; the manual checklist is `docs/mcp-manual-test-checklist.md`.
6. `docs/jira/` holds dated survey snapshots (`v26.9.19/000-survey.md`, `001-dirty-tree.md`,
   `v26.11.16/migration-plan.md`, `v26.11.17/code-alignment.md`) that record known gaps.

The performance numbers in the previous README (26x, 100% recovery, 85% prediction accuracy) have no
result file behind them in the tree. `CHECKPOINT_WEAVERGEN_GAPS_2025_06_30_EVENING.md` itself notes
"26x optimization - No performance data"; `scripts/benchmark_spr_performance.sh` exists and times SPR
operations, but no run log is tracked, so the numbers are not restated here. `manifest.yaml` still
carries the same wording in its `description` field.

## Repository status

| Item | Value |
|------|-------|
| As-of commit | `a37868b213` (full: `a37868b213c438c304f8a12f73d30114cf5c462d`) |
| Branch | `master` |
| Remote | `https://github.com/seanchatmangpt/claude-desktop-context.git` |
| Primary language | Shell: 21366 lines in `*.sh` via `git ls-files '*.sh' \| xargs wc -l \| tail -1` |
| Active source lines | 40080 across `.sh` 21366, `.py` 10140, `.ts` 4420, `.js` 2648, `.yaml` 1398, `.yml` 108 |
| Line-count command | `git ls-tree -r --name-only HEAD \| grep -E "\.<ext>$" \| while read -r f; do git show "HEAD:$f" \| wc -l; done \| awk '{s+=$1} END{print s}'` per extension |
| Markdown lines (not in SLOC) | 15616 across 154 `.md` files |
| Last commit | 2026-12-05T21:55:36-08:00, "chore: preserve in-flight work (sweep 2026-12-05)" |
| README last changed | 2025-07-07T16:13:27-07:00 (`git log -1 --format=%cI -- README.md`) |
| Commit count | 24 (`git log --format=%cI \| wc -l`) |
| Status word | active |

Evidence for the status word: the HEAD commit is dated 2026-12-05, three days before this README was
drafted (2026-12-08), which falls inside the 30-day window for "active". The same rule applied to the
README and the `innovations/` code would say dormant (last content change 2025-07-07). The 2026 commits
are snapshots ("preserve in-flight work", "preserve(v26.11.16): migration snapshot") plus an August
2026 docs merge that touched only `FORWARD_DEPLOYMENT.md`. The 2026-11-16 snapshot is not pure
housekeeping: `git show --name-status d70d86a` lists 10 added, 35 deleted and 3 modified paths,
deleting `automation/agents/*.py` (12 files), `agents/` and most of `memory/` (19 files) while adding
root-level `owl_integration_v8_part1.py` and `owl_integration_v8_part2.py`, `Justfile` and the
`docs/jira/` snapshots. So the recent activity is cleanup and new root-level experiments rather than
work on the Makefile recipes.
