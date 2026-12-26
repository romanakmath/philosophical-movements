# Philosophical Movements — RSI & Harness Rubric

Only two agents are active in this repository: **`improve`** (project quality/parity review) and **`rsi`** (review loop health, propose-only). Daily `errors`, `summary`, and `solutions` agents are intentionally disabled because there is no live service error stream.

## Focus

1. **Waste & false triggers** — avoid unnecessary LLM runs when only notes, PDFs, or unrelated prose changed, or when deterministic `$0` checks in `improve/collect.py` already capture the issue.
2. **Signal quality across two authors** — ensure `improve/collect.py` and `improve/rubric_improve.md` keep proposals concise, grounded in verified math/code/LaTeX files, and respectful of shared repo edits.
3. **Model & cost stability** — flag failures, retries, cost spikes, prompt hash churn, or model drift from `runs/*/manifest.json`.
4. **Verification leverage** — propose isolated `$0` checks (e.g., fast numeric parity assertions between `draft4_sim_data.json` and `phil_movements_draft4.tex` tables) before adding more LLM passes.

Do not propose auto-committing, auto-pushing, or modifying the target paper/simulations without explicit human review.
