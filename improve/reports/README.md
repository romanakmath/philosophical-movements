# philosophical-movements reports

Automated read-only improvement reports for `philosophical-movements`.

- `STANCE.md` — current stance & priority listing of open issues by impact tier (`blocking`, `substantive`, `maintenance`, `no-impact`), regenerated each run.
- `tasks/BACKLOG.md` — extensible master task list (custom fields, body notes, and `##` sections preserved).
- `tasks/INBOX.md` — zero-conflict capture during conversations (untouched by automated runs).
- `tasks/state.json` — internal watermarks, alert cooldowns, and verification state.
- `daily/YYYY-MM-DD.md` — short priority rollup over `BACKLOG.md` and review delta.
- `solutions/T-NNNN.md` — proposed revision, proof, or fix spec for a task.
- `improvements/YYYY-Www.md` — weekly project improvement bets (`src: improve`, `auto_spec: no`).
- `rsi/YYYY-Www.md` — weekly RSI/harness proposals (`src: rsi`, `auto_spec: no`, propose-only).
- `runs/<run_id>/manifest.json` — run log (commit SHAs, model IDs, tokens, cost).
