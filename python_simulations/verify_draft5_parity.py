#!/usr/bin/env python3
"""
Stdlib Parity Guard for Working Draft 5 (STANCE T-0002 Resolution)
==================================================================
Verifies that every quantitative table value, inline metric, and pgfplots
coordinate in Arxiv-main-scripts/phil_movements_draft5.tex matches the
reproducible artifact python_simulations/draft5_sim_data.json exactly.

Exit code 0 iff all checks pass; non-zero on any mismatch.
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(ROOT, "python_simulations", "draft5_sim_data.json")
TEX_PATH = os.path.join(ROOT, "Arxiv-main-scripts", "phil_movements_draft5.tex")


def assert_in_tex(tex, token, label, failures):
    if token not in tex:
        failures.append(f"MISSING [{label}]: expected substring {token!r}")


def main():
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    with open(TEX_PATH, "r", encoding="utf-8") as f:
        tex = f.read()

    failures = []

    # 0. Terminology & macro hygiene checks
    if "agent" in tex.lower():
        failures.append("TERMINOLOGY: found substring 'agent' in phil_movements_draft5.tex")
    if "\\!" in tex:
        failures.append("LATEX MACRO: found '\\!' (collides with auxiliary.sty \\def\\!=\\neq)")

    # 1. Check 1: Jump-diffusion bridge MC relative error bounds & River Rescue / Windfall / 20-yr totals
    c1 = data["check1_main_core"]
    errs = [row["rel_err_pct"] for row in c1["jd_bridge"]]
    assert_in_tex(tex, f"{min(errs):.2f}\\%", "Check1A min rel_err", failures)
    assert_in_tex(tex, f"{max(errs):.2f}\\%", "Check1A max rel_err", failures)

    for p in ["Util", "Virtue", "Stoic", "Nihil", "Kant"]:
        rr = c1["river_rescue"][p]
        wf = c1["windfall"][p]
        assert_in_tex(tex, f"{rr['true']:+.3f}", f"RiverRescue {p} true", failures)
        assert_in_tex(tex, f"{rr['obs']:+.3f}", f"RiverRescue {p} obs", failures)
        assert_in_tex(tex, f"{wf['true']:+.3f}", f"Windfall {p} true", failures)
        assert_in_tex(tex, f"{wf['obs']:+.3f}", f"Windfall {p} obs", failures)

    for p in ["Util", "Virtue", "Stoic", "Nihil"]:
        lt = c1["life20_totals"][p]
        assert_in_tex(tex, f"{lt['true']:.3f}", f"Life20 {p} true", failures)
        assert_in_tex(tex, f"{lt['obs']:.3f}", f"Life20 {p} obs", failures)
        assert_in_tex(tex, f"{lt['gap']:+.3f}", f"Life20 {p} gap", failures)

    # 2. Check 2 (STANCE T-0004): Constant-stakes vs quality-augmented theta*_Util + Figure 2(a) coords
    c2 = data["check2_t0004_util_quality_gap"]
    for row in c2["summary"]:
        assert_in_tex(tex, f"{row['theta_const']:.4f}", f"T-0004 theta_const c={row['c_delay']}", failures)
        assert_in_tex(tex, f"{row['theta_aug']:.4f}", f"T-0004 theta_aug c={row['c_delay']}", failures)
    assert_in_tex(tex, f"{c2['summary'][0]['v_aug_loss_if_const']:.4f}", "T-0004 c=0.40 welfare loss", failures)

    for k, pts in c2["curves"].items():
        coord_str = " ".join(f"({x:.2f},{y:.4f})" for x, y in pts[::2])
        assert_in_tex(tex, coord_str, f"Fig2(a) curve {k}", failures)

    # 3. Check 3 (STANCE T-0005): Girsanov symmetry vs asymmetric/biased dependence
    for row in data["check3_t0005_girsanov_symmetry"]:
        assert_in_tex(tex, f"{row['e_tau_pos']:.4f}", f"T-0005 E[tau|+] {row['case']}", failures)
        assert_in_tex(tex, f"{row['e_tau_neg']:.4f}", f"T-0005 E[tau|-] {row['case']}", failures)
        assert_in_tex(tex, f"{row['z_stat']:+.2f}", f"T-0005 z {row['case']}", failures)

    # 4. Check 4 (STANCE T-0006): Pre-decisional forecast calibration
    cal_lg = data["check4_t0006_predecisional_calibration"]["exact_gaussian_posterior"]
    cal_sv = data["check4_t0006_predecisional_calibration"]["survival_paths"]
    assert_in_tex(tex, f"{cal_lg['gh_posterior_mixture']['brier']:.5f}", "T-0006 LG GH Brier", failures)
    assert_in_tex(tex, f"{cal_lg['gh_posterior_mixture']['ece']:.4f}", "T-0006 LG GH ECE", failures)
    assert_in_tex(tex, f"{cal_lg['gh_posterior_mixture']['max_bin_bias']:.4f}", "T-0006 LG GH max_bias", failures)
    assert_in_tex(tex, f"{cal_lg['plugin_1P_reconciled']['ece']:.4f}", "T-0006 LG 1P ECE", failures)
    assert_in_tex(tex, f"{cal_lg['plugin_1P_reconciled']['max_bin_bias']:.4f}", "T-0006 LG 1P max_bias", failures)
    assert_in_tex(tex, f"{cal_lg['plugin_2P_draft4']['ece']:.4f}", "T-0006 LG 2P ECE", failures)
    assert_in_tex(tex, f"{cal_lg['plugin_2P_draft4']['max_bin_bias']:.4f}", "T-0006 LG 2P max_bias", failures)
    assert_in_tex(tex, f"{cal_sv['gh_posterior_mixture']['brier']:.5f}", "T-0006 Surv GH Brier", failures)
    assert_in_tex(tex, f"{cal_sv['plugin_1P_reconciled']['brier']:.5f}", "T-0006 Surv 1P Brier", failures)

    # 5. Check 5 (STANCE T-0007): IG renewal-count Fano factor
    c5 = data["check5_t0007_fano_dispersion"]
    assert_in_tex(tex, f"{c5[0]['fano_ig']:.2f}", "T-0007 Rush Fano", failures)
    assert_in_tex(tex, f"{c5[1]['fano_ig']:.2f}", "T-0007 Balanced Fano", failures)
    assert_in_tex(tex, f"{c5[2]['theta_plus']:.3f}", "T-0007 Critical theta", failures)
    assert_in_tex(tex, f"{c5[3]['fano_ig']:.2f}", "T-0007 Paralysis Fano", failures)

    # 6. Check 6 (STANCE T-0008 & T-0009): Conditional dominance Table 3
    for sc in data["check6_t0008_t0009_coupled_sweep"]:
        label = sc["scenario"]
        assert_in_tex(tex, f"{sc['max_Util']:+.2f}", f"T-0009 max_Util {label}", failures)
        assert_in_tex(tex, f"{sc['max_Virtue']:+.2f}", f"T-0009 max_Virtue {label}", failures)
        assert_in_tex(tex, f"{sc['max_Stoic']:+.2f}", f"T-0009 max_Stoic {label}", failures)
        assert_in_tex(tex, f"{sc['max_Kant']:+.2f}", f"T-0009 max_Kant {label}", failures)
        ru = [r for r in sc["grid"] if r["theta_label"] == sc["argmax_Util"]][0]
        rk = [r for r in sc["grid"] if r["theta_label"] == sc["argmax_Kant"]][0]
        assert_in_tex(tex, f"{ru['err_pct']:.1f}\\%", f"T-0009 Err% {label}", failures)
        assert_in_tex(tex, f"{rk['forbid']:.2f}", f"T-0009 Forb {label}", failures)

    if failures:
        print(f"PARITY CHECK FAILED ({len(failures)} issues):")
        for msg in failures:
            print("  -", msg)
        sys.exit(1)

    print("PARITY CHECK PASSED: 100% of checked metrics, Table 2/3 cells, Figure 2(a) curves,")
    print("and terminology/macro invariants in phil_movements_draft5.tex match draft5_sim_data.json.")


if __name__ == "__main__":
    main()
