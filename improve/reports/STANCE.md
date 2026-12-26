# philosophical-movements — Current Stance

Updated: 2026-12-26 | Target: `c10b88f0` | Last run: ok ($0.1070) | Open: 10 (0 blocking, 6 substantive, 1 maintenance, 3 no-impact)

Generated deterministically from `tasks/BACKLOG.md` (sorted by impact tier, then priority). Edit task truth in `tasks/BACKLOG.md`; add ad-hoc notes to `tasks/INBOX.md`.

## Priority Listing (Open)

### Blocking
- None.

### Substantive
- **[T-0004]** Restrict theta*_Util (Prop. util_opt) to theta-independent stakes or fold in Def. 1's theta-dependent act quality (p1, src: checks) — spec: `solutions/T-0004.md`
  - phil_movements_draft4.tex eqs (util_obj)/(util_foc) derive V_Util with U_+, U_-, mu_D, sigma_D fixed in theta, but Def. def:coupled_two_layer item 3 makes act quality theta-depe...
- **[T-0005]** Drop false (Delta-tau_k, Y_k) independence claim in Theorem 2 proof; restate via renewal-reward CLT for i.i.d. pairs (p1, src: checks) — spec: `solutions/T-0005.md`
  - Proof of thm:stream_donsker_limit asserts '(Delta-tau_k, Y_k) are independent' 'by Girsanov symmetry'; under mu_D != 0 exit side and latency are dependent (tilt e^{+-mu*theta/si...
- **[T-0006]** Prove or downgrade the 'calibrated' pre-decisional hitting forecast in Prop. 1(iii) (p1, src: checks) — spec: `solutions/T-0006.md`
  - phil_movements_draft4.tex Prop. expost_equivalence proof substitutes sigma_eff^2 = sigma_D^2*h + P_{t,DD} into the Bachelier CDF as if per-time sigma_D*sqrt(h), with tilt exp(2...
- **[T-0007]** Correct Prop. 1(i) underdispersion claim: IG count Fano sigma_D^2/(mu_D*theta_+) exceeds 1 unless mu_D*theta_+ > sigma_D...[truncated] (p1, src: checks) — spec: `solutions/T-0007.md`
  - Prop. expost_equivalence item 1 asserts 'underdispersed Fano factor < 1 when mu_D > 0' citing the Inverse-Gaussian/Wald law of Thm 1 part 3 (IG(theta_+/mu_D, theta_+^2/sigma_D^2...
- **[T-0009]** Sweep Table 2 payoff curves and regime parameters; make Balanced-dominance conditional (p2, src: improve, area: model-assumptions, effort: M)
  - Promoted from improvements/2026-W52.md (overflow past max_per_week=2). simulate_coupled_life (~L437-460) hard-sets tanh payoff curves, W=2.6, and asymmetric Balanced thresholds...
- **[T-0010]** Add claim-provenance map to draft4: proved / MC-verified / asserted per numbered claim (p3, src: improve, area: proof-rigor, effort: M)
  - Promoted from improvements/2026-W52.md (overflow past max_per_week=2). draft4 abstract claims all theorems/figures verified, but ~L700 summary maps theorem-level bullets only; t...

### Maintenance
- **[T-0008]** Specify which w_P drives mu_D in Table 2 coupled simulations (sim uses Virtue projection only) (p2, src: checks) — spec: `solutions/T-0008.md`
  - phil_movements_draft4.tex Def. def:coupled_two_layer eq (char_feedback) states generic mu_D = mu_0 + alpha_v v_t + alpha_C <C_t, w_P>, but sim_draft4_decision_forming.py simulat...

### No real impact
- **[T-0001]** Rebuild !main.pdf: committed build ends with stale cross-reference warning (p3, src: improve, area: reproducibility, effort: S)
  - No commit in changed_files touches Arxiv-main-scripts/; !main.log rerun warning stands. Per rubric tier 4 this is build-artifact hygiene only.
- **[T-0002]** Add stdlib parity guard: draft4 inline coordinates/numbers vs generated artifacts (p3, src: improve, area: math-parity, effort: M)
  - python_simulations/ untouched by c10b88f/5a56deb; committed draft4 numbers still match sim output (spot-checked Tables 2/5 rows vs run_check3/run_check5 logic). Parity guard rem...
- **[T-0003]** Rerun pdflatex for Arxiv-main-scripts/!main to fix stale cross-references (p3, src: checks) — spec: `solutions/T-0003.md`
  - Re-verified with read: Arxiv-main-scripts/!main.log still contains 'LaTeX Warning: Label(s) may have changed. Rerun to get cross-references right.' at ~line 1554 (log ends after...

## Closed / Deferred (Recent)
- None.

## Reports & Ledger
- `tasks/BACKLOG.md` — full task ledger
- `tasks/INBOX.md` — conversation capture inbox
- `daily/2026-12-26.md` — latest daily priority brief
- `improvements/2026-W52.md` — latest weekly improvement review
- `runs/2026-12-26T125616/manifest.json` — latest run manifest
