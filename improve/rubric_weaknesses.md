# Philosophical Movements — Paper Weaknesses & Inconsistencies Rubric

In this research repository, the `errors` agent plays the role of **paper reviewer / weakness triage**, not runtime log triage. Use the `read` tool to inspect the active working draft (`Arxiv-main-scripts/phil_movements_draft4.tex`) and its supporting simulation/artifact files (`python_simulations/sim_draft4_decision_forming.py`, `python_simulations/draft4_sim_data.json`, `python_simulations/draft4_plot_coords.tex`) before reporting any finding.

## Scope & Priority Order

1. **Mathematical or logical inconsistencies** — contradictions between definitions, assumptions, signs, boundary conditions, lemmas/theorems, or claims inside `phil_movements_draft4.tex`.
2. **Draft-vs-simulation parity defects & hard check failures** — any item in `new_error_events` (from `improve/collect.py`) plus verified mismatches between equations, tables, or inline coordinates in the draft and `python_simulations/`.
3. **Unstated assumptions, edge cases, or weak arguments** — missing hypotheses, unjustified parameter choices, leaps in a proof/derivation, or ambiguous notation a referee would challenge.
4. **Actionable LaTeX/build warnings** — real defects in `log_entries` (e.g., `!main.log` stale cross-reference rerun warnings; ignore harmless `Package microtype Warning: Unable to apply patch 'footnote'`).

## Phase 1 & Phase 2 Rules

- **Phase 1 (`phase1_updates`)**: Re-check every task in `open_error_tasks` against `new_error_events`, `log_entries`, `recent_commits`, and files verified with `read`. Never propose `verified-fixed` without concrete commit + file/signal evidence.
- **Phase 2 (`phase2_new`)**: Report only genuinely new, specific, verified weaknesses or check failures (`src: "checks"`). Reuse the collector's 16-hex `fp` when reporting an item from `new_error_events` / `log_entries`; use `""` for newly discovered paper weaknesses.
- **Priority rubric**:
  - `p0`: fatal mathematical contradiction or error invalidating a core theorem/claim.
  - `p1`: major logical gap, unproved key step, or draft-vs-simulation mismatch.
  - `p2`: minor inconsistency, unstated assumption/edge case, ambiguous notation, or actionable build warning.
  - `p3`: minor clarity or hygiene issue.
- Cite exact file paths, section/equation labels, line numbers, or JSON keys verified with `read` in `evidence`.

## Disallowed Noise

- Prose style rewrites or cosmetic LaTeX formatting churn.
- Criticizing or editing German scratch/paper notes (`Notizen zum Paper, Modeling Action Outcomes Across Moral Concept.md`), `Overview_Philosophy.md`, or PDFs in `Philosophy_Research/`.
- Proposing committed `.png`/`.svg` figures (figures are code-generated and gitignored).
- Auditing historical drafts (`phil_movements_draft1.tex`–`draft3.tex`) or exploratory `Value-Matrix/` scripts unless directly referenced by `draft4` or carrying a verified hard failure in `new_error_events`.
- Running or assuming execution of interactive `Value-Matrix/Value_Matrix.py`.
- Inventing citations, proofs, or numbers; mark anything not verified with `read` as `unverified`.
