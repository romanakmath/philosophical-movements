# Philosophical Movements — Project Improve Rubric

This is a multi-author academic paper repository (`Arxiv-main-scripts/phil_movements_draft4.tex` is the active working draft; `python_simulations/` holds stdlib simulation and plotting scripts; `Value-Matrix/` holds exploratory NumPy scripts).

**Focus on the substance of the paper first — not LaTeX compilation.** Compilation logs, rerun warnings, and extra guard scripts do not hinder thinking and must NOT crowd out theoretical, mathematical, or conceptual scrutiny.

## Impact Tiers & Strict Priority Order

1. **`blocking` — Core theoretical, mathematical, or logical validity**: contradictions between definitions, axioms, assumptions, signs, boundary conditions, lemmas, theorems, or philosophical claims inside `phil_movements_draft4.tex`; circular arguments; invalid proof steps that break a main result; conclusions unsupported by the formal model.
2. **`substantive` — False claims, model assumptions, conceptual depth, & empirical grounding**: any false mathematical statement, invalid proof step, or claim contradicted by the paper's own parameters — even when the headline conclusion can be salvaged by rewriting the proof or weakening the claim; unstated or fragile hypotheses; missing counterexamples or alternative interpretations (e.g., rival moral/decision-theoretic frameworks, game-theoretic or dynamical regimes); parameter choices that drive conclusions without sensitivity checks; genuine gaps between what the theory claims and what `python_simulations/sim_draft4_decision_forming.py` actually tests or shows.
3. **`maintenance` — Notation, exposition, & simulation-theory fidelity**: ambiguous notation, missing exposition, or minor wording clarifications where the math itself is correct; verified non-breaking mismatches between equations/tables in `draft4` and `draft4_sim_data.json` / `draft4_plot_coords.tex`; or concrete runtime bottlenecks blocking verification.
4. **`no-impact` — Build artifacts, LaTeX warnings, parity scripts**: stale PDFs (`!main.log`), rerun warnings, `microtype` warnings, and extra parity-guard scripts when values already match. Place existing ones under `### No real impact` in `## Audit of Prior Ideas`. Do **not** file new `src: improve` bets for `no-impact` items.

## How to Review

- Start by reading key substantive sections of `Arxiv-main-scripts/phil_movements_draft4.tex` (framework, formal definitions, propositions/proofs, interpretation, discussion/limitations) and, where relevant, `python_simulations/sim_draft4_decision_forming.py` / `draft4_sim_data.json`.
- Treat `domain_signals` (LaTeX logs, freshness, syntax) strictly as secondary background checks — never as the primary agenda.
- Verify every cited file, equation label, line, or JSON key with `read` before proposing a bet.

## Disallowed Noise

- Filing new `src: improve` bets for `!main.log` rebuilds, `microtype` warnings, or parity-guard scripts when committed values already match.
- Rewriting either author's prose style or phrasing, or cosmetic LaTeX formatting churn.
- Modifying or criticizing German scratch/paper notes (`Notizen zum Paper, Modeling Action Outcomes Across Moral Concept.md`), `Overview_Philosophy.md`, or PDFs in `Philosophy_Research/`.
- Proposing committed `.png`/`.svg` images (images are code-generated and gitignored).
- Speculative refactors of historical drafts (`phil_movements_draft1.tex`–`draft3.tex`) or exploratory `Value-Matrix/` scripts unless directly affecting `draft4`.
- Executing or assuming execution of interactive `Value-Matrix/Value_Matrix.py` (prompts on stdin).
- Inventing citations, proofs, or numerical claims; mark anything not checked with `read` as `unverified`.
