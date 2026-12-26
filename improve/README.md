# Shared Improvement Adapter (`improve/`)

Shared, read-only 5-agent review pipeline for `philosophical-movements`. Both the adapter config and generated reports (`improve/reports/`) live in this repo and are committed (not gitignored) so co-authors share the same backlog, daily rollups, solution specs, and weekly reviews.

## Prerequisite: Sibling Engine Folder

Clone `towards-self-improvement` side-by-side next to this repository (no `pip install`, no git submodules):

```text
<parent>/
├── philosophical-movements/
└── towards-self-improvement/
```

- Verified with `towards-self-improvement` commit `e1372d4` (or newer compatible — `[rubrics]` support is required for `rubric_weaknesses.md`).
- If you keep a separate checkout or `git worktree` (e.g., to pin a different version), set `TSI_DIR=/path/to/towards-self-improvement`.

## Active Agents

| Agent | Role in `philosophical-movements` | Output |
|---|---|---|
| `errors` | Paper substance, weaknesses, logical gaps, and `$0` check defects (rubric: `rubric_weaknesses.md`, `src: checks`) | `reports/tasks/BACKLOG.md` |
| `summary` | Priority rollup over `BACKLOG.md` ordered by impact tier (`blocking` → `substantive` → `maintenance` → `no-impact`) | `reports/daily/YYYY-MM-DD.md` |
| `solutions` | Revision/proof/fix specs for open `p0`–`p2` tasks without `auto_spec: no` | `reports/solutions/T-NNNN.md` |
| `improve` | Theory, proof-rigor, model-assumption, simulation-validity, and reproducibility bets (`auto_spec: no`) | `reports/improvements/YYYY-Www.md` |
| `rsi` | Review-loop and harness watchdog, propose-only (`auto_spec: no`) | `reports/rsi/YYYY-Www.md` |

## Layout

| Path | Purpose |
|---|---|
| `profile.toml` | Project identity, relative paths, `[rubrics]` mapping (`errors = "rubric_weaknesses.md"`), caps, allowed areas (no personal paths or secrets) |
| `rubric_weaknesses.md` | Research paper weaknesses/inconsistencies rubric appended to the core `errors` prompt |
| `rubric_improve.md` | Domain priority rubric appended to the core `improve` prompt |
| `rubric_rsi.md` | Review-loop rubric appended to the core `rsi` prompt |
| `collect.py` | Stdlib-only `$0` checks (Python syntax, LaTeX refs/bibs/logs, commit-date artifact freshness, figure policy, optional temp-dir simulation runs) |
| `run.py` | Thin wrapper running `errors -> summary -> solutions -> improve -> rsi` via sibling `towards-self-improvement`; never auto-commits or pushes |
| `reports/` | Committed shared outputs (`STANCE.md`, `tasks/`, `daily/`, `solutions/`, `improvements/`, `rsi/`, `runs/`) |

## Commands

```bash
# Fast deterministic checks (<1s, $0, no writes)
python3 improve/collect.py

# Also run simulations + plot generator in a temporary copy (leaves repo untouched)
python3 improve/collect.py --run-sims
python3 improve/collect.py --run-sims --include-slow   # adds sim_draft2_dynamics.py (~70s)

# Dry-run preview via sibling towards-self-improvement ($0, no LLM, no writes)
python3 improve/run.py --dry-run

# Run full read-only pipeline (or one agent) — writes to improve/reports/; commit manually when happy
python3 improve/run.py --agent all
python3 improve/run.py --agent errors --force
python3 improve/run.py --agent summary
python3 improve/run.py --agent solutions
python3 improve/run.py --agent improve --force
python3 improve/run.py --agent rsi --mode auto
```
