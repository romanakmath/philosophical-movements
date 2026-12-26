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
- evidence: No commit in changed_files touches Arxiv-main-scripts/; !main.log rerun warning stands. Per rubric tier 4 this is build-artifact hygiene only.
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
- evidence: python_simulations/ untouched by c10b88f/5a56deb; committed draft4 numbers still match sim output (spot-checked Tables 2/5 rows vs run_check3/run_check5 logic). Parity guard remains rubric-tier-4 noise.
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
- evidence: Re-verified with read: Arxiv-main-scripts/!main.log still contains 'LaTeX Warning: Label(s) may have changed. Rerun to get cross-references right.' at ~line 1554 (log ends after stale-label pass); recent commits c10b88f/5a56deb touch only STANCE.md/rubrics/review records, no rebu...[truncated]
- solution: solutions/T-0003.md
- impact: no-impact

## [T-0004] Restrict theta*_Util (Prop. util_opt) to theta-independent stakes or fold in Def. 1's theta-dependent act quality
- state: open
- src: checks
- prio: p1
- fp: 250bd63ff166d859
- first_seen: 2026-12-26
- last_seen: 2026-12-26
- count: 1
- evidence: phil_movements_draft4.tex eqs (util_obj)/(util_foc) derive V_Util with U_+, U_-, mu_D, sigma_D fixed in theta, but Def. def:coupled_two_layer item 3 makes act quality theta-dependent (b6(theta), degraded Block A/B precision under rush), implemented as quality_scale=0.55+0.45*tanh...[truncated]
- solution: solutions/T-0004.md
- impact: substantive

## [T-0005] Drop false (Delta-tau_k, Y_k) independence claim in Theorem 2 proof; restate via renewal-reward CLT for i.i.d. pairs
- state: open
- src: checks
- prio: p1
- fp: 8dc2431aaeb6f70d
- first_seen: 2026-12-26
- last_seen: 2026-12-26
- count: 1
- evidence: Proof of thm:stream_donsker_limit asserts '(Delta-tau_k, Y_k) are independent' 'by Girsanov symmetry'; under mu_D != 0 exit side and latency are dependent (tilt e^{+-mu*theta/sigma^2 - mu^2 t/2 sigma^2} makes fast +theta exits likelier under mu>0). sim_draft4_decision_forming.py ...[truncated]
- solution: solutions/T-0005.md
- impact: substantive

## [T-0006] Prove or downgrade the 'calibrated' pre-decisional hitting forecast in Prop. 1(iii)
- state: open
- src: checks
- prio: p1
- fp: ecd5dc2c08afb0ef
- first_seen: 2026-12-26
- last_seen: 2026-12-26
- count: 1
- evidence: phil_movements_draft4.tex Prop. expost_equivalence proof substitutes sigma_eff^2 = sigma_D^2*h + P_{t,DD} into the Bachelier CDF as if per-time sigma_D*sqrt(h), with tilt exp(2 mu g/(sigma_eff^2/h)) — exact only when P=0; correct treatment needs integration over the (D_hat, mu_ha...[truncated]
- solution: solutions/T-0006.md
- impact: substantive

## [T-0007] Correct Prop. 1(i) underdispersion claim: IG count Fano sigma_D^2/(mu_D*theta_+) exceeds 1 unless mu_D*theta_+ > sigma_D...[truncated]
- state: open
- src: checks
- prio: p1
- fp: 1b88c7bae9b06565
- first_seen: 2026-12-26
- last_seen: 2026-12-26
- count: 1
- evidence: Prop. expost_equivalence item 1 asserts 'underdispersed Fano factor < 1 when mu_D > 0' citing the Inverse-Gaussian/Wald law of Thm 1 part 3 (IG(theta_+/mu_D, theta_+^2/sigma_D^2)); renewal-count Fano = Var[tau]/E[tau]^2 = sigma_D^2/(mu_D*theta_+), which with the paper's own Balan...[truncated]
- solution: solutions/T-0007.md
- impact: substantive

## [T-0008] Specify which w_P drives mu_D in Table 2 coupled simulations (sim uses Virtue projection only)
- state: open
- src: checks
- prio: p2
- fp: 05c3c50fcd789c4e
- first_seen: 2026-12-26
- last_seen: 2026-12-26
- count: 1
- evidence: phil_movements_draft4.tex Def. def:coupled_two_layer eq (char_feedback) states generic mu_D = mu_0 + alpha_v v_t + alpha_C <C_t, w_P>, but sim_draft4_decision_forming.py simulate_coupled_life hardcodes virtue_level = dot(C_true, W_HAT['Virtue']) as the only projection in the drif...[truncated]
- solution: solutions/T-0008.md
- impact: maintenance

## [T-0009] Sweep Table 2 payoff curves and regime parameters; make Balanced-dominance conditional
- state: open
- src: improve
- prio: p2
- fp: bfa06c83f8a3d7a9
- first_seen: 2026-12-26
- last_seen: 2026-12-26
- count: 1
- evidence: Promoted from improvements/2026-W52.md (overflow past max_per_week=2). simulate_coupled_life (~L437-460) hard-sets tanh payoff curves, W=2.6, and asymmetric Balanced thresholds (0.85/1.05); test grid over theta x {paper, theta-flat} payoffs x W x c_delay and state conditional dominance.
- solution: none
- area: model-assumptions
- auto_spec: no
- effort: M
- impact: substantive
- promoted_from: improvements/2026-W52.md

## [T-0010] Add claim-provenance map to draft4: proved / MC-verified / asserted per numbered claim
- state: open
- src: improve
- prio: p3
- fp: b9fafa7575c144f6
- first_seen: 2026-12-26
- last_seen: 2026-12-26
- count: 1
- evidence: Promoted from improvements/2026-W52.md (overflow past max_per_week=2). draft4 abstract claims all theorems/figures verified, but ~L700 summary maps theorem-level bullets only; tracked T-0004..T-0007 each hit unproved/untested claim parts. Map every part to one status + ref.
- solution: none
- area: proof-rigor
- auto_spec: no
- effort: M
- impact: substantive
- promoted_from: improvements/2026-W52.md
