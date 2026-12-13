# Python Simulations for Philosophical Action Modeling

Python 3 simulation, verification, and plotting scripts supporting the ArXiv working drafts in `../Arxiv-main-scripts/` (simulation suites use only the Python 3 standard library; `plot_draft4_depictions.py` uses Pillow for PNG export alongside stdlib SVG/PGFPlots output).

## Scripts

- `sim_draft2_dynamics.py` — Reproducible verification for **Working Draft 2** (`phil_movements_draft2.tex`): Tapered Bridge-IOU identities, Kantian volatility-boundary tax, out-of-sample regime forecasting (`AdaBridge+Jump`), prior-free curvature SNR, and life-strategy simulations.
- `sim_draft3_cumulative.py` — Reproducible verification for **Working Draft 3** (`phil_movements_draft3.tex`): Jump-Diffusion Bridge moments (`Theorem 1`), Schur-complement vs. $O(N)$ Kalman pinning equivalence, observed vs. true cumulative character (`Example 1`), and Càdlàg Jump IOU overshoot elimination.
- `sim_draft4_decision_forming.py` — Reproducible verification for **Working Draft 4** (`phil_movements_draft4.tex`):
  1. Two-barrier Wald–Logit equivalence and first-passage latency densities vs. 10,000-path Monte Carlo;
  2. Leaky OU subconscious incubation and "seemingly sudden" threshold crossings vs. shallow rush thresholds;
  3. Character-coupled 20-year simulations across 14 life dilemmas (Rush vs. Balanced vs. Paralysis) evaluated across Utilitarianism, Virtue Ethics, Stoicism, Active Nihilism, and Continuous Strict Kantianism, plus pre-decisional cue anticipation and ex-post Regime 1 Kalman RMSE;
  4. Exact Utilitarian speed–accuracy optimal threshold $\theta^*_{\mathrm{Util}}$ and Inverse-Gaussian renewal vs. Compound Poisson jump bridges. Exports `draft4_sim_data.json`.
  5. Continuous stream of consciousness ($\theta \to 0$ Donsker scaling limit on a rigid/flat baseline, momentum-buffered OU convergence, infinite-activity Bilateral Gamma pure-jump streams with $\sigma_c = 0$, Gompertz–Makeham mortality horizons $T_{\mathrm{death}}$, and Block B vs. Kantian two-scale evaluation).
- `plot_draft4_depictions.py` — Generates standalone vector SVG and high-DPI PNG depictions in `figures/` (`fig1_wald_logit_latency`, `fig2_subconscious_incubation`, `fig3_coupled_character_anticipation`, `fig4_util_optimum_and_bridges`, `fig5_stream_of_consciousness`) and exports `draft4_plot_coords.tex`.

## Running

```bash
python3 python_simulations/sim_draft2_dynamics.py
python3 python_simulations/sim_draft3_cumulative.py
python3 python_simulations/sim_draft4_decision_forming.py
python3 python_simulations/plot_draft4_depictions.py
```

*(Note: Layer 1/2 exploratory value-matrix scripts paired with Markdown notes remain in `../Value-Matrix/`.)*
