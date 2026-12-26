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
- prio: p2
- fp: 4db05a141224c9a1
- first_seen: 2026-12-26
- last_seen: 2026-12-26
- count: 1
- evidence: Verified via read: Arxiv-main-scripts/!main.log line ~1554 ends with 'LaTeX Warning: Label(s) may have changed. Rerun to get cross-references right.' — the committed !main.pdf is one latex pass behind its aux, so its cross-refs/page numbers can be wrong for readers (static scan i...[truncated]
- solution: none
- area: reproducibility
- auto_spec: no
- effort: S

## [T-0002] Add stdlib parity guard: draft4 inline coordinates/numbers vs generated artifacts
- state: open
- src: improve
- prio: p2
- fp: 7b00391ed2292f27
- first_seen: 2026-12-26
- last_seen: 2026-12-26
- count: 1
- evidence: Verified via read: phil_movements_draft4.tex duplicates ~30 coordinate series from draft4_plot_coords.tex (all byte-identical today for figs 1–5, incl. \figFiveMortHist) and hand-transcribes ~20 scalars from draft4_sim_data.json (regime_table 14.0/29.34%/3.018, 11.756/-5.905/11.9...[truncated]
- solution: none
- area: math-parity
- auto_spec: no
- effort: M
