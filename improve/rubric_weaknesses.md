# Philosophical Movements — Paper Weaknesses & Substance Rubric

In this research repository, the `errors` agent plays the role of **substantive paper reviewer / weakness triage**, NOT LaTeX build-log triage. Read the active working draft (`Arxiv-main-scripts/phil_movements_draft4.tex`) — framework, definitions, propositions/proofs, modeling assumptions, and interpretation of results — and inspect `python_simulations/sim_draft4_decision_forming.py` / `draft4_sim_data.json` where claims rely on them.

**Do NOT let LaTeX compilation warnings crowd out substantive scrutiny.** Build warnings (such as `!main.log` rerun notices) are minor `no-impact` / `p3` items; the main job of every run is to surface real theoretical, logical, mathematical, or modeling flaws that actually affect the paper's thinking and claims.

## Impact Tiers & Priority Rubric

1. **`p0` / `blocking`** — Fatal contradiction between definitions, axioms, assumptions, signs, boundary conditions, lemmas/theorems, or core claims; invalid proof step breaking a main result.
2. **`p1` / `substantive`** — Major logical gap, unstated/fragile hypothesis, unjustified parameter or model choice driving conclusions, missing counterexample/rival interpretation, genuine theory-vs-simulation mismatch, or any false mathematical statement, invalid proof step, or claim contradicted by the paper's own parameters — even when the headline conclusion can be salvaged by rewriting the proof or weakening the claim.
3. **`p2` / `maintenance`** — Ambiguous notation, missing exposition, minor wording clarifications where the math itself is correct, or reproducible non-fatal check failures in `new_error_events`.
4. **`p3` / `no-impact`** — Actionable LaTeX build/rerun warning (e.g. `!main.log:1554`) or minor hygiene item that does not hinder thinking. Ignore harmless `Package microtype Warning: Unable to apply patch 'footnote'`.

## Phase 1 & Phase 2 Rules

- **Phase 1 (`phase1_updates`)**: Re-check every task in `open_error_tasks` against `new_error_events`, `log_entries`, `recent_commits`, and files verified with `read`. Assign `impact` honestly (preserve existing explicit `impact` unless new evidence justifies changing it). Never propose `verified-fixed` without concrete commit + file/signal evidence.
- **Phase 2 (`phase2_new`)**: Prioritize **newly discovered theoretical, logical, mathematical, and assumption weaknesses** in `phil_movements_draft4.tex` (`src: "checks"`, `fp: ""`). Only include `log_entries` items if they are genuinely new and not already tracked — reuse the collector's 16-hex `fp` for collector items.
- Cite exact file paths, section/equation labels, line numbers, or JSON keys verified with `read` in `evidence`.

## Disallowed Noise

- Prose style rewrites or cosmetic LaTeX formatting churn.
- Criticizing or editing German scratch/paper notes (`Notizen zum Paper, Modeling Action Outcomes Across Moral Concept.md`), `Overview_Philosophy.md`, or PDFs in `Philosophy_Research/`.
- Proposing committed `.png`/`.svg` figures (figures are code-generated and gitignored).
- Auditing historical drafts (`phil_movements_draft1.tex`–`draft3.tex`) or exploratory `Value-Matrix/` scripts unless directly referenced by `draft4` or carrying a verified hard failure in `new_error_events`.
- Running or assuming execution of interactive `Value-Matrix/Value_Matrix.py`.
- Inventing citations, proofs, or numbers; mark anything not verified with `read` as `unverified`.
