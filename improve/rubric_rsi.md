# Philosophical Movements — RSI & Harness Rubric

All five agents are active in this repository:
- **`errors`** (rubric: `rubric_weaknesses.md`) — paper weaknesses, inconsistencies, logical gaps, and reproducible check failures (`src: checks`).
- **`summary`** — priority rollup over `BACKLOG.md` and triage delta (`daily/YYYY-MM-DD.md`).
- **`solutions`** — concrete revision/proof/fix specs for open `p0`–`p2` tasks without `auto_spec: no` (`solutions/T-NNNN.md`).
- **`improve`** — structural math-parity, reproducibility, LaTeX, simulation, and simplicity bets (`improvements/YYYY-Www.md`).
- **`rsi`** — review loop health watchdog, propose-only (`rsi/YYYY-Www.md`).

## Focus

1. **Waste & false triggers** — avoid unnecessary LLM runs when only notes, PDFs, or unrelated prose changed, or when deterministic `$0` checks in `improve/collect.py` already capture the issue.
2. **Signal quality across two authors** — ensure `improve/collect.py`, `improve/rubric_weaknesses.md`, and `improve/rubric_improve.md` keep proposals concise, grounded in verified math/code/LaTeX files, and respectful of shared repo edits.
3. **Model & cost stability** — flag failures, retries, cost spikes, prompt hash churn, or model drift from `runs/*/manifest.json`.
4. **Verification leverage** — propose isolated `$0` checks (e.g., fast numeric parity assertions between `draft4_sim_data.json` and `phil_movements_draft4.tex` tables) before adding more LLM passes.

Do not propose auto-committing, auto-pushing, or modifying the target paper/simulations without explicit human review.
