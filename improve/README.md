# Shared Improvement Adapter (`improve/`)

Shared, read-only quality and review setup for `philosophical-movements`. Both the adapter config and generated reports (`improve/reports/`) live in this repo and are committed (not gitignored) so co-authors share the same backlog and weekly reviews.

## Prerequisite: Sibling Engine Folder

Clone `towards-self-improvement` side-by-side next to this repository (no `pip install`, no git submodules):

```text
<parent>/
├── philosophical-movements/
└── towards-self-improvement/
```

- Verified with `towards-self-improvement` commit `fdf17b2` (or newer compatible).
- If you keep a separate checkout or `git worktree` (e.g., to pin a different version), set `TSI_DIR=/path/to/towards-self-improvement`.

## Layout

| Path | Purpose |
|---|---|
| `profile.toml` | Project identity, relative paths, caps, allowed areas (no personal paths or secrets) |
| `rubric_improve.md` | Domain priority rubric appended to the core `improve` prompt |
| `rubric_rsi.md` | Review-loop rubric appended to the core `rsi` prompt |
| `collect.py` | Stdlib-only `$0` checks (Python syntax, LaTeX refs/bibs/logs, commit-date artifact freshness, figure policy, optional temp-dir simulation runs) |
| `run.py` | Thin wrapper loading the sibling `towards-self-improvement` engine; never auto-commits or pushes |
| `reports/` | Committed shared outputs: `tasks/BACKLOG.md`, `tasks/INBOX.md`, `tasks/state.json`, `improvements/YYYY-Www.md`, `rsi/YYYY-Www.md`, `runs/<run_id>/manifest.json` |

Only `improve` and `rsi` are enabled here (no daily `errors`/`summary`/`solutions` loop).

## Commands

```bash
# Fast deterministic checks (<1s, $0, no writes)
python3 improve/collect.py

# Also run simulations + plot generator in a temporary copy (leaves repo untouched)
python3 improve/collect.py --run-sims
python3 improve/collect.py --run-sims --include-slow   # adds sim_draft2_dynamics.py (~70s)

# Dry-run preview via sibling towards-self-improvement ($0, no LLM, no writes)
python3 improve/run.py --dry-run

# Run read-only review agents (writes to improve/reports/; commit manually when happy)
python3 improve/run.py --agent improve --force
python3 improve/run.py --agent rsi --mode auto
```
