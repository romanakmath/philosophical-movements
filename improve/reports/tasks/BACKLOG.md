# philosophical-movements Task Backlog

Master task list maintained by the improvement pipeline.
Clear priority order, no fluff. GitHub Issues (when enabled) are a one-way mirror.

Safe to extend:
- Keep existing `T-NNNN` IDs unique and stable.
- Add custom `- key: value` fields (e.g., `area`, `tags`, `session`, `decision`, `depends_on`, `auto_spec: no`).
- Add free-form notes, checklists, or `### Notes` under any task, or custom `##` sections.
- For zero-conflict capture during conversations, append to `tasks/INBOX.md`.

## [T-0001] Rebuild !main.pdf: committed build ends with stale cross-reference warning
- state: open
- src: improve
- prio: p3
- fp: 4db05a141224c9a1
- first_seen: 2026-12-26
- last_seen: 2026-12-26
- count: 1
- evidence: Read Arxiv-main-scripts/!main.log (~line 1554): run still ends with 'LaTeX Warning: Label(s) may have changed. Rerun to get cross-references right.'; none of the 3 recent commits or changed_files touch Arxiv-main-scripts/, so the committed !main.pdf is still one pass behind its a...[truncated]
- solution: none
- area: reproducibility
- auto_spec: no
- effort: S
- impact: no-impact

## [T-0002] Add stdlib parity guard: draft4 inline coordinates/numbers vs generated artifacts
- state: open
- src: improve
- prio: p3
- fp: 7b00391ed2292f27
- first_seen: 2026-12-26
- last_seen: 2026-12-26
- count: 1
- evidence: Read python_simulations/sim_draft4_decision_forming.py main(): rng = random.Random(20261213) — fully deterministic regen of draft4_sim_data.json is possible, but no stdlib parity-guard script exists yet; no commit touches python_simulations/ or the draft4 tex artifacts.
- solution: none
- area: math-parity
- auto_spec: no
- effort: M
- impact: no-impact

## [T-0003] Rerun pdflatex for Arxiv-main-scripts/!main to fix stale cross-references
- state: open
- src: checks
- prio: p3
- fp: d442c778cfbd59a9
- first_seen: 2026-12-26
- last_seen: 2026-12-26
- count: 1
- evidence: latex_log_warning in Arxiv-main-scripts/!main.log:1554 — 'LaTeX Warning: Label(s) may have changed. Rerun to get cross-references right.' verified by read of the log (pdfTeX build of main.tex dated 1 Dec 2026, log ends without a final clean pass); rubric-classified actionable bui...[truncated]
- solution: solutions/T-0003.md
- impact: no-impact
