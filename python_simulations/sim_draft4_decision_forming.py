"""Reproducible simulation & numerical verification suite for phil_movements_draft4.tex.

Uses only the Python 3 standard library (math, random, json, os, time).
Verifies and generates figure/table data for Working Draft 4 ("Subconscious Decision
Formation, Threshold-Crossing Dynamics, and Character-Coupled Cadlag Evolution"):

  1. Check 1 (Wald-Logit Equivalence & First-Passage Latency):
     Verifies exact two-barrier hitting probability p_+ and expected latency E[tau]
     (plus two-barrier vs. Inverse Gaussian vs. Exponential density) against
     10,000 Monte Carlo DDM trajectories across Rush, Balanced, and Deep Deliberation.
  2. Check 2 (Subconscious Incubation & "Seemingly Sudden" Trigger):
     Simulates a leaky OU subconscious deliberation process simmering below threshold
     before crossing via collapsing urgency threshold or precipitating trigger,
     contrasted with impulsive rush decisions on the same noise stream.
  3. Check 3 (Character-Coupled 20-Year Decision Formation Across Moral Conceptions):
     Couples inner threshold deliberation D_t to 8-axis cumulative character C_t and
     IOU habit velocity v_t, evaluating 250 Monte Carlo 20-year lives across
     Utilitarianism, Virtue Ethics, Stoicism, Active Nihilism, and Strict Kantianism,
     comparing Rush vs. Balanced vs. Paralysis regimes + Pre-Decisional Anticipation.
  4. Check 4 (Utilitarian Optimal Threshold & Non-Brownian Renewal Jump Bridges):
     Verifies the closed-form optimality equation sinh(x) + x = rhs for theta*_Util
     and compares Wald/IG Renewal Jump Bridges against Compound Poisson and
     Deterministic Action-Count Bridges conditioned on N_T = n.
  5. Check 5 (Continuous Stream of Consciousness & Mortality Horizon T_death):
     Verifies the theta -> 0 Donsker / Renewal-Reward scaling limit on a rigid/flat
     baseline, the momentum-buffered OU convergence, infinite-activity Bilateral Gamma
     pure-jump streams (sigma_c = 0), Gompertz-Makeham stochastic mortality horizons,
     and Block-B vs. Block-A / Kantian two-scale evaluation across shrinking theta.

Exports JSON data to python_simulations/draft4_sim_data.json for
python_simulations/plot_draft4_depictions.py and phil_movements_draft4.tex.
"""

import json
import math
import os
import random
import time


# ==============================================================================
# Linear Algebra & Draft 1 Philosophical Basis Helpers
# ==============================================================================

def dot(u, v):
    return sum(ui * vi for ui, vi in zip(u, v))


def normalize(v):
    nrm = math.sqrt(sum(x * x for x in v))
    return [x / nrm for x in v]


W_RAW = {
    "Kant":   [0.3, 1.0, 1.0, 0.5, 0.0, 0.4, 1.0, 0.2],
    "Util":   [1.0, 0.1, 0.1, 0.4, 0.0, 0.2, 0.0, 0.2],
    "Virtue": [0.6, 0.6, 0.6, 1.0, 0.2, 0.8, 0.9, 0.3],
    "Stoic":  [0.4, 0.6, 0.7, 0.4, 0.0, 1.0, 0.9, 0.7],
    "Nihil":  [0.0, 0.3, 0.4, 0.9, 1.0, 0.4, 0.4, 0.0],
}
W_HAT = {k: normalize(v) for k, v in W_RAW.items()}


def pi_kant_strict(a, theta2=0.25, theta3=0.50, theta7=0.40,
                   delta=0.25, c_forb=0.50, alpha=0.50):
    w_k = W_HAT["Kant"]
    ell = dot(a, w_k)
    m_perm = min(a[1] + theta2, a[2] + theta3, a[6] + theta7)
    if m_perm <= 0.0:
        chi = 0.0
    elif m_perm >= delta:
        chi = 1.0
    else:
        u = m_perm / delta
        chi = 3.0 * u * u - 2.0 * u * u * u
    b7 = a[6]
    g_b7 = 0.0 if b7 <= 0.0 else (1.0 if b7 >= 1.0 else b7)
    d = max(0.0, -(a[1] + theta2), -(a[2] + theta3), -(a[6] + theta7))
    p_d = c_forb * d + alpha * d * d
    return chi * max(0.0, ell) * g_b7 - p_d


def mat_mul(A, B):
    n, m, p = len(A), len(A[0]), len(B[0])
    C = [[0.0] * p for _ in range(n)]
    for i in range(n):
        for k in range(m):
            aik = A[i][k]
            if aik == 0.0:
                continue
            for j in range(p):
                C[i][j] += aik * B[k][j]
    return C


def mat_T(A):
    return [[A[j][i] for j in range(len(A))] for i in range(len(A[0]))]


def mat_add(A, B):
    return [[A[i][j] + B[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def mat_vec(A, v):
    return [sum(A[i][j] * v[j] for j in range(len(v))) for i in range(len(A))]


def kf_update_1d(mu, P, H, R, y):
    d = len(mu)
    HP = [sum(H[j] * P[j][k] for j in range(d)) for k in range(d)]
    S = sum(HP[j] * H[j] for j in range(d)) + R
    innov = y - sum(H[j] * mu[j] for j in range(d))
    K = [HP[j] / S for j in range(d)]
    mu_new = [mu[j] + K[j] * innov for j in range(d)]
    P_new = [[0.5 * ((P[i][j] - K[i] * HP[j]) + (P[j][i] - K[j] * HP[i]))
              for j in range(d)] for i in range(d)]
    return mu_new, P_new, S


def iou_cum_step(mu, P, dt, kappa, sigma_v, sigma_c=0.0):
    if dt <= 0.0:
        return mu[:], [row[:] for row in P]
    ek = math.exp(-kappa * dt)
    e2k = ek * ek
    inv_k = (1.0 - ek) / kappa
    Phi = [
        [1.0, dt, inv_k],
        [0.0, 1.0, 0.0],
        [0.0, 0.0, ek],
    ]
    q_vv = (sigma_v ** 2 / (2.0 * kappa)) * (1.0 - e2k)
    q_cv = (sigma_v ** 2 / (2.0 * kappa ** 2)) * (1.0 - ek) ** 2
    q_cc = (sigma_c ** 2) * dt + (sigma_v ** 2 / (kappa ** 2)) * (
        dt - 2.0 * (1.0 - ek) / kappa + (1.0 - e2k) / (2.0 * kappa)
    )
    Q = [
        [q_cc, 0.0, q_cv],
        [0.0, 0.0, 0.0],
        [q_cv, 0.0, q_vv],
    ]
    mu_next = mat_vec(Phi, mu)
    P_next = mat_add(mat_mul(mat_mul(Phi, P), mat_T(Phi)), Q)
    return mu_next, P_next


# ==============================================================================
# Check 1: Wald-Logit Equivalence & First-Passage Decision Latency
# ==============================================================================

def exact_wald_p_plus(mu_d, sigma_d, theta_p, theta_m, d0=0.0):
    """Exact hitting probability P(D_tau = +theta_p) for dD = mu_d dt + sigma_d dW."""
    if abs(mu_d) < 1e-12:
        return (theta_m + d0) / (theta_p + theta_m)
    a = 2.0 * mu_d / (sigma_d * sigma_d)
    if a > 0:
        num = 1.0 - math.exp(-a * (theta_m + d0))
        den = 1.0 - math.exp(-a * (theta_p + theta_m))
        return num / den
    else:
        b = -a
        num = math.exp(-b * (theta_p - d0)) - math.exp(-b * (theta_p + theta_m))
        den = 1.0 - math.exp(-b * (theta_p + theta_m))
        return num / den


def exact_wald_mean_tau(mu_d, sigma_d, theta_p, theta_m, d0=0.0):
    """Exact expected first-passage time E[tau | D_0 = d0]."""
    if abs(mu_d) < 1e-12:
        return (theta_p - d0) * (theta_m + d0) / (sigma_d * sigma_d)
    p_p = exact_wald_p_plus(mu_d, sigma_d, theta_p, theta_m, d0)
    return (p_p * theta_p - (1.0 - p_p) * theta_m - d0) / mu_d


def two_barrier_total_density(t, mu_d, sigma_d, theta, n_terms=60):
    """Exact symmetric [-theta, +theta] total hitting density g_+(t) + g_-(t) from d0=0."""
    if t <= 1e-9:
        return 0.0
    s2 = sigma_d * sigma_d
    pref_drift = (math.exp(mu_d * theta / s2) + math.exp(-mu_d * theta / s2)) * math.exp(
        -(mu_d * mu_d) * t / (2.0 * s2)
    )
    u = s2 * t / (4.0 * theta * theta)
    if u < 0.08:
        base = 0.0
        for m in range(0, 12):
            sgn = 1.0 if (m % 2 == 0) else -1.0
            z = (2 * m + 1) * theta
            base += sgn * z * math.exp(-(z * z) / (2.0 * s2 * t))
        g0_plus = base / math.sqrt(2.0 * math.pi * s2 * (t ** 3))
        return max(0.0, g0_plus * pref_drift)
    else:
        g0_plus = 0.0
        c = (math.pi * math.pi * s2 * t) / (8.0 * theta * theta)
        for m in range(0, n_terms):
            k = 2 * m + 1
            sgn = 1.0 if (m % 2 == 0) else -1.0
            g0_plus += sgn * k * math.exp(-k * k * c)
        g0_plus *= (math.pi * s2) / (4.0 * theta * theta)
        return max(0.0, g0_plus * pref_drift)


def run_check1_wald_ddm(rng):
    print("\n=== Check 1: Wald-Logit Equivalence & Two-Barrier Latency Verification ===")
    sigma_d = 0.70
    dt = 0.0015
    sq_dt = math.sqrt(dt)
    n_mc = 10000

    configs = [
        ("Rush",        0.35, 0.45),
        ("Balanced",    0.90, 0.45),
        ("Deliberate",  1.50, 0.45),
        ("High-Drift",  0.90, 0.80),
        ("Reversed",    0.90, -0.45),
    ]

    summary_rows = []
    for name, th, mu_d in configs:
        p_exact = exact_wald_p_plus(mu_d, sigma_d, th, th, 0.0)
        tau_exact = exact_wald_mean_tau(mu_d, sigma_d, th, th, 0.0)
        logit_p = 1.0 / (1.0 + math.exp(-2.0 * mu_d * th / (sigma_d * sigma_d)))
        assert abs(p_exact - logit_p) < 1e-12

        hits_p = 0
        sum_tau = 0.0
        taus = []
        for _ in range(n_mc):
            x = 0.0
            t = 0.0
            while True:
                x += mu_d * dt + sigma_d * sq_dt * rng.gauss(0.0, 1.0)
                t += dt
                if x >= th:
                    hits_p += 1
                    sum_tau += t
                    taus.append(t)
                    break
                if x <= -th:
                    sum_tau += t
                    taus.append(t)
                    break
        p_mc = hits_p / n_mc
        tau_mc = sum_tau / n_mc
        print(
            f"  {name:11s} (theta={th:.2f}, mu_D={mu_d:+.2f}): "
            f"p+_exact={p_exact:.4f} vs MC={p_mc:.4f} | "
            f"E[tau]_exact={tau_exact:.4f} vs MC={tau_mc:.4f}"
        )
        summary_rows.append({
            "name": name,
            "theta": th,
            "mu_d": mu_d,
            "sigma_d": sigma_d,
            "p_exact": round(p_exact, 5),
            "p_mc": round(p_mc, 5),
            "tau_exact": round(tau_exact, 5),
            "tau_mc": round(tau_mc, 5),
            "taus": taus if name in ("Rush", "Balanced", "Deliberate") else None,
        })

    t_grid = [round(0.05 * i, 2) for i in range(1, 141)]
    curves = {}
    for row in summary_rows:
        if row["taus"] is None:
            continue
        name = row["name"]
        th = row["theta"]
        mu_d = row["mu_d"]
        exact_dens = [round(two_barrier_total_density(t, mu_d, sigma_d, th), 5) for t in t_grid]
        lam_match = 1.0 / row["tau_exact"]
        exp_dens = [round(lam_match * math.exp(-lam_match * t), 5) for t in t_grid]
        bw = 0.25
        n_bins = int(6.5 / bw)
        counts = [0] * n_bins
        for val in row["taus"]:
            idx = int(val / bw)
            if 0 <= idx < n_bins:
                counts[idx] += 1
        hist = [
            {"x": round((i + 0.5) * bw, 3), "y": round(c / (len(row["taus"]) * bw), 5)}
            for i, c in enumerate(counts)
        ]
        integ = sum(exact_dens) * 0.05
        full_integ = sum(two_barrier_total_density(0.05 * j, mu_d, sigma_d, th) for j in range(1, 401)) * 0.05
        assert abs(full_integ - 1.0) < 0.015, f"Density integral mismatch: {full_integ}"
        curves[name] = {
            "theta": th,
            "mu_d": mu_d,
            "p_exact": row["p_exact"],
            "tau_exact": row["tau_exact"],
            "integral_check": round(full_integ, 4),
            "t_grid": t_grid,
            "exact_dens": exact_dens,
            "exp_dens": exp_dens,
            "hist": hist,
        }
        print(f"    {name:11s}: density integral (t<=20) = {full_integ:.4f}, E[tau]={row['tau_exact']:.4f}")
        del row["taus"]

    mu_grid = [round(-1.2 + 0.06 * i, 3) for i in range(41)]
    logit_curves = {}
    for th_label, th_val in [("theta_0.35", 0.35), ("theta_0.90", 0.90), ("theta_1.50", 1.50)]:
        logit_curves[th_label] = [
            round(exact_wald_p_plus(m, sigma_d, th_val, th_val, 0.0), 5) for m in mu_grid
        ]

    return {
        "summary": summary_rows,
        "latency_curves": curves,
        "mu_grid": mu_grid,
        "logit_curves": logit_curves,
    }


# ==============================================================================
# Check 2: Subconscious Incubation & "Seemingly Sudden" Decision
# ==============================================================================

def run_check2_subconscious_incubation(rng):
    print("\n=== Check 2: Subconscious Incubation & Seemingly Sudden Trigger ===")
    T = 6.0
    dt = 0.01
    n_steps = int(T / dt)
    ts = [round(i * dt, 3) for i in range(n_steps + 1)]

    gamma = 0.75
    mu_sub = 0.86
    sigma_d = 0.30
    theta_init = 1.65
    theta_min = 1.25
    eta_collapse = 0.14

    def threshold_plus(t):
        if t < 2.0:
            return theta_init
        return theta_min + (theta_init - theta_min) * math.exp(-eta_collapse * (t - 2.0))

    noises = [rng.gauss(0.0, 1.0) for _ in range(n_steps)]

    D_inc = [0.0] * (n_steps + 1)
    th_curve = [threshold_plus(t) for t in ts]
    C_inc = [0.0] * (n_steps + 1)
    tau_inc = None
    jump_inc = 1.15
    for i in range(n_steps):
        t_next = ts[i + 1]
        C_inc[i + 1] = C_inc[i] + 0.12 * dt
        if tau_inc is None:
            d_prev = D_inc[i]
            trig = 0.48 if abs(t_next - 3.85) < 0.5 * dt else 0.0
            d_next = d_prev + (mu_sub - gamma * d_prev) * dt + sigma_d * math.sqrt(dt) * noises[i] + trig
            if d_next >= th_curve[i + 1]:
                tau_inc = t_next
                D_inc[i + 1] = th_curve[i + 1]
                C_inc[i + 1] += jump_inc
            else:
                D_inc[i + 1] = d_next
        else:
            D_inc[i + 1] = D_inc[i] * math.exp(-2.2 * dt)

    theta_rush = 0.35
    D_rush = [0.0] * (n_steps + 1)
    C_rush = [0.0] * (n_steps + 1)
    rush_crossings = []
    cur_d = 0.0
    cooldown = 0.0
    for i in range(n_steps):
        t_next = ts[i + 1]
        C_rush[i + 1] = C_rush[i] + 0.12 * dt
        if cooldown > 0:
            cooldown -= dt
            D_rush[i + 1] = 0.0
            continue
        cur_d = cur_d + (mu_sub - gamma * cur_d) * dt + sigma_d * math.sqrt(dt) * noises[i]
        if cur_d >= theta_rush:
            rush_crossings.append((t_next, +1))
            C_rush[i + 1] += 0.42
            cur_d = 0.0
            cooldown = 0.25
        elif cur_d <= -theta_rush:
            rush_crossings.append((t_next, -1))
            C_rush[i + 1] -= 0.42
            cur_d = 0.0
            cooldown = 0.25
        D_rush[i + 1] = cur_d

    print(f"  Incubation crossing time tau_1 = {tau_inc:.2f} yr (after {tau_inc:.2f} yr simmering below threshold)")
    print(f"  Rush regime crossed {len(rush_crossings)} times in 6 yr: {rush_crossings[:6]}...")

    sub_idx = sorted(set(list(range(0, n_steps + 1, 5))))
    if tau_inc is not None:
        k_hit = int(round(tau_inc / dt))
        sub_idx = sorted(set(sub_idx + [max(0, k_hit - 1), k_hit, min(n_steps, k_hit + 1)]))

    return {
        "tau_inc": tau_inc,
        "trigger_time": 3.85,
        "theta_rush": theta_rush,
        "rush_crossings": rush_crossings,
        "series": [
            {
                "t": ts[k],
                "D_inc": round(D_inc[k], 4),
                "theta_plus": round(th_curve[k], 4),
                "C_inc": round(C_inc[k], 4),
                "D_rush": round(D_rush[k], 4),
                "C_rush": round(C_rush[k], 4),
            }
            for k in sub_idx
        ],
    }


# ==============================================================================
# Check 3: Coupled 20-Year Character + Decision Formation Across Moral Conceptions
# ==============================================================================

def simulate_coupled_life(rng, theta_p, theta_m, mu_base=0.48, sigma_d=0.65,
                          alpha_v=0.80, alpha_C=0.03, T=20.0, dt=0.02,
                          c_delay_util=0.22, deadline_W=2.6):
    """Simulate a 20-year life across 14 moral dilemma episodes coupling D_t to (C_t, v_t).

    Dilemmas arrive every ~1.35 yr (14 total episodes over [0.4, 18.0]). If an episode
    exceeds deadline_W, it is forfeited as decision paralysis.
    """
    n_steps = int(round(T / dt))
    kappa = 0.40
    sigma_v = 0.16
    ek = math.exp(-kappa * dt)
    sd_v = math.sqrt((sigma_v ** 2 / (2.0 * kappa)) * (1.0 - ek * ek))

    r_base_dir = [0.025, 0.020, 0.025, 0.030, 0.015, 0.030, 0.030, 0.015]
    a_pos_proto = [0.75, 0.50, 0.60, 0.30, 0.25, 0.0, 0.90, 0.40]
    a_neg_proto = [-0.70, -0.55, -0.70, -0.15, -0.10, 0.0, -0.65, -0.40]

    ep_starts = [round(0.4 + 1.35 * k, 3) for k in range(14)]
    ep_idx = 0
    active_ep = False
    ep_start_t = 0.0

    C_true = [0.0] * 8
    C_obs = [0.0] * 8
    v = 0.0
    D = 0.0
    kant_true_sum = 0.0
    kant_obs_sum = 0.0
    forbid_hits = 0
    pos_acts = 0
    neg_acts = 0
    missed_eps = 0
    decision_logs = []
    traj = []

    # Deliberative self-mastery b6 and constructive precision increase with threshold depth
    b6_pos = min(0.95, -0.45 + 1.25 * math.tanh(theta_p / 0.85))
    b6_neg = max(-0.85, -0.80 + 0.25 * math.tanh(theta_m / 0.85))
    # Shallow rush (< 0.45) produces lower quality execution (partial amplitude / sloppy b1-b3)
    quality_scale = 0.55 + 0.45 * math.tanh(theta_p / 0.65)
    sig_A = 0.20
    total_delay_penalty_util = 0.0

    for step in range(n_steps + 1):
        t = round(step * dt, 4)
        if step % 10 == 0:
            traj.append({
                "t": t,
                "D": round(D, 4),
                "v": round(v, 4),
                "Util_obs": round(dot(C_obs, W_HAT["Util"]), 4),
                "Util_true": round(dot(C_true, W_HAT["Util"]), 4),
                "Util_net": round(dot(C_obs, W_HAT["Util"]) - total_delay_penalty_util, 4),
                "Virtue_obs": round(dot(C_obs, W_HAT["Virtue"]), 4),
                "Stoic_obs": round(dot(C_obs, W_HAT["Stoic"]), 4),
                "Nihil_obs": round(dot(C_obs, W_HAT["Nihil"]), 4),
            })
        if step == n_steps:
            break

        # Advance IOU habit velocity v_t and continuous 8D cultivation
        v_next = ek * v + sd_v * rng.gauss(0.0, 1.0)
        v_mid = 0.5 * (v + v_next)
        scale = max(0.0, 1.0 + 1.5 * v_mid)
        for i in range(8):
            inc = r_base_dir[i] * scale * dt
            C_true[i] += inc
            C_obs[i] += inc
        v = v_next

        # Trigger next moral dilemma episode if idle and schedule time arrived
        if not active_ep and ep_idx < len(ep_starts) and t >= ep_starts[ep_idx]:
            active_ep = True
            ep_start_t = t
            D = 0.0
            ep_idx += 1

        if active_ep:
            virtue_level = dot(C_true, W_HAT["Virtue"])
            mu_d = mu_base + alpha_v * v + alpha_C * virtue_level
            D += mu_d * dt + sigma_d * math.sqrt(dt) * rng.gauss(0.0, 1.0)

            elapsed = t - ep_start_t
            outcome = 0
            if D >= theta_p:
                outcome = +1
            elif D <= -theta_m:
                outcome = -1
            elif elapsed >= deadline_W:
                # Paralysis / window expired: opportunity forfeited (missed good act, delay cost paid)
                missed_eps += 1
                total_delay_penalty_util += c_delay_util * deadline_W + 0.35
                active_ep = False
                D = 0.0
                # Also advance ep_idx past any queued episodes skipped during paralysis if needed
                while ep_idx < len(ep_starts) and ep_starts[ep_idx] < t - 0.15:
                    missed_eps += 1
                    total_delay_penalty_util += 0.45
                    ep_idx += 1

            if outcome != 0:
                t_post = round(t + dt, 4)
                # Record exact left-limit before jump for crisp cadlag plots
                traj.append({
                    "t": round(t_post - 1e-3, 4),
                    "D": round(D, 4),
                    "v": round(v, 4),
                    "Util_obs": round(dot(C_obs, W_HAT["Util"]), 4),
                    "Util_true": round(dot(C_true, W_HAT["Util"]), 4),
                    "Util_net": round(dot(C_obs, W_HAT["Util"]) - total_delay_penalty_util, 4),
                    "Virtue_obs": round(dot(C_obs, W_HAT["Virtue"]), 4),
                    "Stoic_obs": round(dot(C_obs, W_HAT["Stoic"]), 4),
                    "Nihil_obs": round(dot(C_obs, W_HAT["Nihil"]), 4),
                })
                total_delay_penalty_util += c_delay_util * elapsed
                if outcome == +1:
                    pos_acts += 1
                    a_exp = [quality_scale * a_pos_proto[i] if i < 5 else a_pos_proto[i] for i in range(8)]
                    a_exp[5] = b6_pos
                    a_exp[6] = quality_scale * a_pos_proto[6]
                else:
                    neg_acts += 1
                    a_exp = a_neg_proto[:]
                    a_exp[5] = b6_neg
                eps_A = [sig_A * rng.gauss(0.0, 1.0) for _ in range(5)]
                a_real = [a_exp[i] + (eps_A[i] if i < 5 else 0.0) for i in range(8)]
                for i in range(8):
                    C_true[i] += a_exp[i]
                    C_obs[i] += a_real[i]

                k_true = pi_kant_strict(a_exp)
                k_obs = pi_kant_strict(a_real)
                kant_true_sum += k_true
                kant_obs_sum += k_obs
                if min(a_real[1] + 0.25, a_real[2] + 0.50, a_real[6] + 0.40) <= 0.0:
                    forbid_hits += 1

                # Record exact right-limit after jump
                traj.append({
                    "t": t_post,
                    "D": 0.0,
                    "v": round(v, 4),
                    "Util_obs": round(dot(C_obs, W_HAT["Util"]), 4),
                    "Util_true": round(dot(C_true, W_HAT["Util"]), 4),
                    "Util_net": round(dot(C_obs, W_HAT["Util"]) - total_delay_penalty_util, 4),
                    "Virtue_obs": round(dot(C_obs, W_HAT["Virtue"]), 4),
                    "Stoic_obs": round(dot(C_obs, W_HAT["Stoic"]), 4),
                    "Nihil_obs": round(dot(C_obs, W_HAT["Nihil"]), 4),
                })
                decision_logs.append({
                    "t": t_post,
                    "outcome": outcome,
                    "latency": round(elapsed, 4),
                    "b6": round(a_exp[5], 3),
                    "Util_jump": round(dot(a_real, W_HAT["Util"]), 4),
                    "Virtue_jump": round(dot(a_real, W_HAT["Virtue"]), 4),
                })
                active_ep = False
                D = 0.0

    # Any unstarted remaining scheduled episodes count as missed due to backlog
    missed_eps += max(0, len(ep_starts) - ep_idx)
    # Sort traj by t and deduplicate close timestamps cleanly
    traj.sort(key=lambda row: row["t"])
    mean_lat = sum(d["latency"] for d in decision_logs) / len(decision_logs) if decision_logs else deadline_W

    return {
        "Util_obs": dot(C_obs, W_HAT["Util"]),
        "Util_net": dot(C_obs, W_HAT["Util"]) - total_delay_penalty_util,
        "Virtue_obs": dot(C_obs, W_HAT["Virtue"]),
        "Stoic_obs": dot(C_obs, W_HAT["Stoic"]),
        "Nihil_obs": dot(C_obs, W_HAT["Nihil"]),
        "Kant_obs": kant_obs_sum,
        "Kant_true": kant_true_sum,
        "n_acts": pos_acts + neg_acts,
        "pos_acts": pos_acts,
        "neg_acts": neg_acts,
        "missed_eps": missed_eps,
        "forbid_hits": forbid_hits,
        "mean_latency": mean_lat,
        "decision_logs": decision_logs,
        "traj": traj,
    }


def run_predecisional_anticipation_demo(rng):
    """Demonstrates how observing noisy pre-decisional cues y_t = D_t + eta anticipates hitting tau_1."""
    dt = 0.05
    theta = 1.25
    mu_d = 0.32
    sigma_d = 0.26
    r_cue = 0.14 ** 2

    D = 0.0
    t = 0.0
    path = []
    while D < theta and t < 8.0:
        path.append((round(t, 2), D))
        D += mu_d * dt + sigma_d * math.sqrt(dt) * rng.gauss(0.0, 1.0)
        t += dt
    tau_hit = round(t, 2)

    mu_kf = [0.0, 0.28]
    P_kf = [[0.01, 0.0], [0.0, 0.08]]
    t_prev = 0.0
    anticipation = []
    lam_base = mu_d / theta
    p_base_05 = 1.0 - math.exp(-lam_base * 0.5)

    for idx, (tk, d_true) in enumerate(path):
        if idx % 4 != 0:
            continue
        dt_step = tk - t_prev
        if dt_step > 0:
            Phi = [[1.0, dt_step], [0.0, 1.0]]
            Q = [[sigma_d * sigma_d * dt_step, 0.0], [0.0, 0.0]]
            mu_kf = mat_vec(Phi, mu_kf)
            P_kf = mat_add(mat_mul(mat_mul(Phi, P_kf), mat_T(Phi)), Q)
        y = d_true + math.sqrt(r_cue) * rng.gauss(0.0, 1.0)
        mu_kf, P_kf, _ = kf_update_1d(mu_kf, P_kf, [1.0, 0.0], r_cue, y)
        t_prev = tk
        gap = theta - mu_kf[0]
        if gap <= 0:
            p_hit_05 = 0.99
        else:
            h = 0.5
            sd_eff = math.sqrt(sigma_d * sigma_d * h + P_kf[0][0])
            m_h = max(0.05, mu_kf[1])
            # Exact Bachelier / Inverse-Gaussian CDF: Phi((m*h - b)/sd) + exp(2*m*b/s^2)*Phi((-m*h - b)/sd)
            z1 = (m_h * h - gap) / sd_eff
            z2 = (-m_h * h - gap) / sd_eff
            phi1 = 0.5 * math.erfc(-z1 / math.sqrt(2.0))
            phi2 = 0.5 * math.erfc(-z2 / math.sqrt(2.0))
            expo = min(30.0, 2.0 * m_h * gap / (sigma_d * sigma_d + 2.0 * P_kf[0][0] / h))
            p_hit_05 = min(0.99, phi1 + math.exp(expo) * phi2)
        anticipation.append({
            "t": tk,
            "D_true": round(d_true, 4),
            "D_hat": round(mu_kf[0], 4),
            "y_cue": round(y, 4),
            "p_hit_05": round(p_hit_05, 4),
            "p_poisson_05": round(p_base_05, 4),
        })

    print(f"  Pre-decisional cue demo: actual crossing tau_1={tau_hit:.2f} yr; "
          f"anticipation rises from {anticipation[1]['p_hit_05']:.3f} to {anticipation[-1]['p_hit_05']:.3f} "
          f"(vs static Poisson {p_base_05:.3f})")
    return {
        "tau_hit": tau_hit,
        "theta": theta,
        "series": anticipation,
    }


def run_check3_coupled_conceptions(rng):
    print("\n=== Check 3: Character-Coupled Decision Formation Across Moral Conceptions ===")
    regimes = [
        ("Rush (theta=0.30)",       0.30, 0.30),
        ("Balanced (0.85/1.05)",    0.85, 1.05),
        ("Paralysis (theta=2.40)",  2.40, 2.40),
    ]
    n_lives = 250
    table_rows = []
    for label, tp, tm in regimes:
        agg = {k: 0.0 for k in ["Util_obs", "Util_net", "Virtue_obs", "Stoic_obs", "Nihil_obs", "Kant_obs", "n_acts", "pos_acts", "neg_acts", "missed_eps", "forbid_hits", "mean_latency"]}
        for _ in range(n_lives):
            res = simulate_coupled_life(rng, tp, tm)
            for k in agg:
                agg[k] += res[k]
        row = {"regime": label, "theta_p": tp, "theta_m": tm}
        for k in agg:
            row[k] = round(agg[k] / n_lives, 3)
        row["err_rate_pct"] = round(100.0 * row["neg_acts"] / max(1e-9, row["n_acts"]), 2)
        print(
            f"  {label:22s} | Acts={row['n_acts']:4.1f} (miss={row['missed_eps']:4.1f}, err={row['err_rate_pct']:4.1f}%, lat={row['mean_latency']:.2f}) | "
            f"Util_net={row['Util_net']:5.2f} | Virtue={row['Virtue_obs']:5.2f} | "
            f"Stoic={row['Stoic_obs']:5.2f} | Kant={row['Kant_obs']:5.2f} (forbid={row['forbid_hits']:.2f})"
        )
        table_rows.append(row)

    sample_rush = simulate_coupled_life(random.Random(4201), 0.30, 0.30)
    sample_bal = simulate_coupled_life(random.Random(4202), 0.85, 1.05)
    pre_cue_series = run_predecisional_anticipation_demo(random.Random(9001))

    # Ex-post Regime 1 Kalman filter equivalence check on sample_bal's realized crossing times
    # Observe noisy Virtue_obs every 0.25 yr on [0, 20]; compare Pure continuous IOU vs Cadlag Jump IOU given realized tau_k
    expost_rng = random.Random(7771)
    tau_logs = [d["t"] for d in sample_bal["decision_logs"]]
    # Interpolate sample_bal Virtue_obs on grid 0.25..20.0
    grid_obs = [round(0.25 * i, 2) for i in range(1, 81)]
    obs_pairs = []
    traj_b = sample_bal["traj"]
    j_ptr = 0
    for tg in grid_obs:
        while j_ptr + 1 < len(traj_b) and traj_b[j_ptr + 1]["t"] <= tg + 1e-6:
            j_ptr += 1
        y_true = traj_b[j_ptr]["Virtue_obs"]
        obs_pairs.append((tg, y_true, y_true + 0.12 * expost_rng.gauss(0.0, 1.0)))

    # Filter 1: Pure IOU (ignores jump covariance at tau_k)
    mu_p, P_p = [0.0, 0.12, 0.0], [[0.01, 0, 0], [0, 0.15, 0], [0, 0, 0.032]]
    # Filter 2: Ex-post Cadlag Jump IOU (adds sigma_J^2 to P_XX at each realized tau_k)
    mu_j, P_j = [0.0, 0.12, 0.0], [[0.01, 0, 0], [0, 0.15, 0], [0, 0, 0.032]]
    t_prev = 0.0
    rmse_p, rmse_j = 0.0, 0.0
    t_idx_jump = 0
    for tg, y_true, y_meas in obs_pairs:
        mu_p, P_p = iou_cum_step(mu_p, P_p, tg - t_prev, 0.40, 0.08)
        mu_p, P_p, _ = kf_update_1d(mu_p, P_p, [1.0, 0.0, 0.0], 0.12 ** 2, y_meas)
        rmse_p += (mu_p[0] - y_true) ** 2

        cur = t_prev
        while t_idx_jump < len(tau_logs) and tau_logs[t_idx_jump] <= tg + 1e-9:
            ta = tau_logs[t_idx_jump]
            if ta > cur:
                mu_j, P_j = iou_cum_step(mu_j, P_j, ta - cur, 0.40, 0.08)
                cur = ta
            mu_j[0] += 0.90  # prior expected jump mean
            P_j[0][0] += 0.55 ** 2  # jump variance isolated to P_XX
            t_idx_jump += 1
        if tg > cur:
            mu_j, P_j = iou_cum_step(mu_j, P_j, tg - cur, 0.40, 0.08)
        mu_j, P_j, _ = kf_update_1d(mu_j, P_j, [1.0, 0.0, 0.0], 0.12 ** 2, y_meas)
        rmse_j += (mu_j[0] - y_true) ** 2
        t_prev = tg

    rmse_p = math.sqrt(rmse_p / len(obs_pairs))
    rmse_j = math.sqrt(rmse_j / len(obs_pairs))
    print(f"  Ex-post Regime 1 filter RMSE given realized tau_k: Pure-IOU={rmse_p:.4f} vs Cadlag-Jump-IOU={rmse_j:.4f}")

    return {
        "regime_table": table_rows,
        "expost_filter": {"pure_iou_rmse": round(rmse_p, 4), "cadlag_jump_iou_rmse": round(rmse_j, 4)},
        "sample_rush": {
            "traj": sample_rush["traj"],
            "decision_logs": sample_rush["decision_logs"],
        },
        "sample_balanced": {
            "traj": sample_bal["traj"],
            "decision_logs": sample_bal["decision_logs"],
        },
        "pre_cue_demo": pre_cue_series,
    }


# ==============================================================================
# Check 4: Utilitarian Optimal Threshold & Wald/IG Renewal Jump Bridges
# ==============================================================================

def solve_theta_star_util(mu_d, sigma_d, u_plus, u_minus, c_delay):
    """Solves sinh(x) + x = mu_d^2 * (u_plus - u_minus) / (c_delay * sigma_d^2) for x = 2*mu_d*theta/sigma_d^2."""
    rhs = (mu_d * mu_d * (u_plus - u_minus)) / (c_delay * sigma_d * sigma_d)
    lo, hi = 0.0, 25.0
    while math.sinh(hi) + hi < rhs:
        hi *= 1.5
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if math.sinh(mid) + mid < rhs:
            lo = mid
        else:
            hi = mid
    x_star = 0.5 * (lo + hi)
    return x_star * (sigma_d * sigma_d) / (2.0 * mu_d)


def v_util_objective(theta, mu_d, sigma_d, u_plus, u_minus, c_delay):
    p_p = exact_wald_p_plus(mu_d, sigma_d, theta, theta, 0.0)
    e_tau = exact_wald_mean_tau(mu_d, sigma_d, theta, theta, 0.0)
    return u_minus + (u_plus - u_minus) * p_p - c_delay * e_tau


def run_check4_util_and_bridges(rng):
    print("\n=== Check 4: Utilitarian Optimal Threshold & Renewal Jump Bridges ===")
    mu_d = 0.55
    sigma_d = 0.70
    u_plus = 1.40
    u_minus = -1.10

    th_grid = [round(0.05 * i, 2) for i in range(1, 51)]
    opt_results = {}
    for label, c_delay in [("High-Urgency (c=0.40)", 0.40), ("Low-Urgency (c=0.10)", 0.10)]:
        th_star = solve_theta_star_util(mu_d, sigma_d, u_plus, u_minus, c_delay)
        v_star = v_util_objective(th_star, mu_d, sigma_d, u_plus, u_minus, c_delay)
        v_l = v_util_objective(th_star - 1e-4, mu_d, sigma_d, u_plus, u_minus, c_delay)
        v_r = v_util_objective(th_star + 1e-4, mu_d, sigma_d, u_plus, u_minus, c_delay)
        assert v_star >= v_l - 1e-12 and v_star >= v_r - 1e-12
        vals = [round(v_util_objective(th, mu_d, sigma_d, u_plus, u_minus, c_delay), 5) for th in th_grid]
        p_star = exact_wald_p_plus(mu_d, sigma_d, th_star, th_star, 0.0)
        tau_star = exact_wald_mean_tau(mu_d, sigma_d, th_star, th_star, 0.0)
        print(
            f"  {label:22s}: theta*_Util = {th_star:.4f}, V* = {v_star:.4f}, "
            f"p_+* = {p_star:.4f}, E[tau]* = {tau_star:.3f} yr"
        )
        opt_results[label] = {
            "c_delay": c_delay,
            "theta_star": round(th_star, 5),
            "v_star": round(v_star, 5),
            "p_star": round(p_star, 5),
            "tau_star": round(tau_star, 5),
            "vals": vals,
        }

    T = 20.0
    Z = 5.0
    n_target = 6
    sigma_J = 0.45
    t_eval = [round(0.5 * i, 2) for i in range(41)]

    def sample_ig(mu_ig, lam_ig):
        v = rng.gauss(0.0, 1.0)
        y = v * v
        x = mu_ig + (mu_ig * mu_ig * y) / (2.0 * lam_ig) - (mu_ig / (2.0 * lam_ig)) * math.sqrt(
            4.0 * mu_ig * lam_ig * y + mu_ig * mu_ig * y * y
        )
        u = rng.random()
        if u <= mu_ig / (mu_ig + x):
            return x
        return (mu_ig * mu_ig) / x

    mu_ig = 2.95
    lam_ig = 24.0
    n_kept = 0
    sum_Nt = [0.0] * len(t_eval)
    sum_X = [0.0] * len(t_eval)
    sum_X2 = [0.0] * len(t_eval)

    n_trials = 0
    while n_kept < 12000 and n_trials < 120000:
        n_trials += 1
        t_cur = 0.0
        arrivals = []
        ok = True
        for _ in range(n_target):
            t_cur += sample_ig(mu_ig, lam_ig)
            if t_cur > T:
                ok = False
                break
            arrivals.append(t_cur)
        if not ok:
            continue
        t_next = t_cur + sample_ig(mu_ig, lam_ig)
        if t_next <= T:
            continue
        n_kept += 1
        idx_a = 0
        for j, tj in enumerate(t_eval):
            while idx_a < n_target and arrivals[idx_a] <= tj:
                idx_a += 1
            nt = idx_a
            sum_Nt[j] += nt
            ex_cond = (nt / n_target) * Z
            var_cond = (nt * (n_target - nt) / n_target) * (sigma_J ** 2)
            sum_X[j] += ex_cond
            sum_X2[j] += var_cond + ex_cond * ex_cond

    ig_mean = [round(sum_X[j] / n_kept, 5) for j in range(len(t_eval))]
    ig_sd = [
        round(math.sqrt(max(0.0, sum_X2[j] / n_kept - (sum_X[j] / n_kept) ** 2)), 5)
        for j in range(len(t_eval))
    ]

    pois_mean = [round((t / T) * Z, 5) for t in t_eval]
    pois_sd = [
        round(math.sqrt((t / T) * (1.0 - t / T) * ((n_target - 1) * sigma_J ** 2 + (Z ** 2) / n_target)), 5)
        for t in t_eval
    ]

    fixed_t = [2.5, 5.0, 8.0, 12.0, 15.0, 18.0]
    det_pts = sorted(set(t_eval + [round(ta - 1e-3, 3) for ta in fixed_t] + fixed_t))
    det_mean = []
    det_sd = []
    for t in det_pts:
        nt = sum(1 for ta in fixed_t if ta <= t)
        det_mean.append(round((nt / n_target) * Z, 5))
        det_sd.append(round(math.sqrt(nt * (1.0 - nt / n_target) * (sigma_J ** 2)), 5))

    print(f"  IG Renewal Bridge (kept {n_kept} / {n_trials} paths with N_20=6):")
    print(f"    t=10.0: IG mean={ig_mean[20]:.3f} (sd={ig_sd[20]:.3f}) vs Poisson mean={pois_mean[20]:.3f} (sd={pois_sd[20]:.3f})")

    return {
        "th_grid": th_grid,
        "opt_results": opt_results,
        "t_eval": t_eval,
        "ig_mean": ig_mean,
        "ig_sd": ig_sd,
        "pois_mean": pois_mean,
        "pois_sd": pois_sd,
        "det_pts": det_pts,
        "det_mean": det_mean,
        "det_sd": det_sd,
    }


# ==============================================================================
# Check 5: Continuous Stream of Consciousness & Mortality Horizon T_death
# ==============================================================================

def build_wald_quantile_table(mu_d, sigma_d, theta, n_bins=1024):
    """Build O(1) linear-interpolated inverse CDF for symmetric two-barrier Wald exit times."""
    mean_tau = exact_wald_mean_tau(mu_d, sigma_d, theta, theta, 0.0)
    t_max = max(8.0 * mean_tau, 12.0 * (theta ** 2) / (sigma_d ** 2))
    n_grid = 2400
    dt = t_max / n_grid
    cdf = [0.0] * (n_grid + 1)
    prev_f = 0.0
    for i in range(1, n_grid + 1):
        ti = i * dt
        fi = two_barrier_total_density(ti, mu_d, sigma_d, theta, n_terms=60)
        cdf[i] = cdf[i - 1] + 0.5 * (prev_f + fi) * dt
        prev_f = fi
    total = cdf[-1] if cdf[-1] > 0.0 else 1.0
    cdf = [c / total for c in cdf]

    q_table = [0.0] * (n_bins + 1)
    idx = 0
    for b in range(n_bins + 1):
        u = b / n_bins
        while idx < n_grid and cdf[idx + 1] < u:
            idx += 1
        if idx >= n_grid:
            q_table[b] = t_max
        else:
            c0, c1 = cdf[idx], cdf[idx + 1]
            frac = (u - c0) / (c1 - c0) if c1 > c0 else 0.0
            q_table[b] = (idx + frac) * dt
    return q_table, mean_tau


def sample_from_qtable(rng, q_table, n_bins=1024):
    u = rng.random() * n_bins
    i = int(u)
    if i >= n_bins:
        return q_table[n_bins]
    frac = u - i
    return q_table[i] + frac * (q_table[i + 1] - q_table[i])


def run_check5_stream_of_consciousness(rng):
    print("\n=== CHECK 5: Stream of Consciousness (Infinite Micro-Decisions up to Death) ===")
    T_hor = 20.0
    mu_d = 0.25
    sigma_d = 0.60
    c0 = 1.0
    kappa_v = 0.80
    c_v = 0.50

    theo_mean_T = c0 * mu_d * T_hor
    theo_sd_T = c0 * sigma_d * math.sqrt(T_hor)
    theo_ou_v_sd = (c_v * sigma_d) / math.sqrt(2.0 * kappa_v)
    theo_ou_v_mean = (c_v * mu_d) / kappa_v

    # Block B internal-thought unit direction (b1=0: silent thoughts carry zero direct world welfare)
    u_thought = [0.00, 0.15, 0.25, 0.20, 0.10, 0.55, 0.80, 0.30]
    proj_thought = {k: dot(u_thought, W_HAT[k]) for k in W_HAT}

    thetas = [0.45, 0.20, 0.08, 0.04]
    scaling_rows = []
    for th in thetas:
        q_tab, mean_tau = build_wald_quantile_table(mu_d, sigma_d, th, n_bins=1024)
        p_plus = exact_wald_p_plus(mu_d, sigma_d, th, th, 0.0)
        n_lives = 1200 if th >= 0.08 else 600
        xs_end = []
        vs_end = []
        counts = []
        kant_unshielded_end = []
        kant_interior_end = []
        for _ in range(n_lives):
            t_cur = 0.0
            x_cur = 0.0
            v_cur = 0.0
            cnt = 0
            kant_bad = 0.0
            kant_int = 0.0
            while True:
                dt_hit = sample_from_qtable(rng, q_tab)
                t_next = t_cur + dt_hit
                if t_next > T_hor:
                    v_cur = v_cur * math.exp(-kappa_v * (T_hor - t_cur))
                    break
                v_cur = v_cur * math.exp(-kappa_v * dt_hit)
                y_sign = 1.0 if rng.random() < p_plus else -1.0
                x_cur += c0 * th * y_sign
                v_cur += c_v * th * y_sign
                cnt += 1
                a_micro = [th * y_sign * ui for ui in u_thought]
                kant_int += pi_kant_strict(a_micro)
                # Compare naive unshielded Kantian scoring if 2% of slips breach boundary
                if rng.random() < 0.02:
                    kant_bad -= 0.14  # fixed boundary-crossing penalty -p(d)
                else:
                    kant_bad += pi_kant_strict(a_micro)
                t_cur = t_next
            xs_end.append(x_cur)
            vs_end.append(v_cur)
            counts.append(cnt)
            kant_unshielded_end.append(kant_bad)
            kant_interior_end.append(kant_int)

        mc_n = sum(counts) / n_lives
        mc_x_mean = sum(xs_end) / n_lives
        mc_x_sd = math.sqrt(sum((x - mc_x_mean) ** 2 for x in xs_end) / n_lives)
        mc_v_mean = sum(vs_end) / n_lives
        mc_v_sd = math.sqrt(sum((v - mc_v_mean) ** 2 for v in vs_end) / n_lives)
        mc_kant_bad = sum(kant_unshielded_end) / n_lives
        mc_kant_int = sum(kant_interior_end) / n_lives

        row = {
            "theta": th,
            "n_lives": n_lives,
            "theo_count": round(T_hor / mean_tau, 1),
            "mc_count": round(mc_n, 1),
            "mc_x_mean": round(mc_x_mean, 4),
            "mc_x_sd": round(mc_x_sd, 4),
            "mc_v_mean": round(mc_v_mean, 4),
            "mc_v_sd": round(mc_v_sd, 4),
            "virtue_mean": round(mc_x_mean * proj_thought["Virtue"], 3),
            "stoic_mean": round(mc_x_mean * proj_thought["Stoic"], 3),
            "util_mean": round(mc_x_mean * proj_thought["Util"], 3),
            "kant_interior_mean": round(mc_kant_int, 2),
            "kant_unshielded_mean": round(mc_kant_bad, 2),
        }
        scaling_rows.append(row)
        print(
            f"  theta={th:.2f}: E[N_20]={mc_n:7.1f} (theo {T_hor/mean_tau:7.1f}) | "
            f"E[X]={mc_x_mean:.3f}, SD[X]={mc_x_sd:.3f} (lim {theo_mean_T:.3f}, {theo_sd_T:.3f}) | "
            f"SD[v]={mc_v_sd:.3f} (lim {theo_ou_v_sd:.3f}) | Kant_int={mc_kant_int:.2f}, Kant_raw={mc_kant_bad:.2f}"
        )

    # Bilateral Gamma (infinite-activity pure-jump stream, sigma_c = 0)
    # Matched to mean rate 0.25/yr and variance rate 0.36/yr^2: lambda=5.0, c_+=5.125, c_-=3.875
    lam_bg = 5.0
    c_pos, c_neg = 5.125, 3.875
    dt_bg = 0.05
    n_bg_steps = int(round(T_hor / dt_bg))
    bg_ends = []
    for _ in range(3000):
        s_val = 0.0
        for _ in range(n_bg_steps):
            gp = rng.gammavariate(c_pos * dt_bg, 1.0 / lam_bg)
            gm = rng.gammavariate(c_neg * dt_bg, 1.0 / lam_bg)
            s_val += gp - gm
        bg_ends.append(s_val)
    bg_mean = sum(bg_ends) / len(bg_ends)
    bg_sd = math.sqrt(sum((x - bg_mean) ** 2 for x in bg_ends) / len(bg_ends))
    print(f"  Bilateral Gamma Pure-Jump (sigma_c=0, 3000 paths): E[S_20]={bg_mean:.3f}, SD[S_20]={bg_sd:.3f}")

    # Shared-noise sample trajectories for Figure 5(a) on [0, 20]
    dt_fine = 0.0005
    n_fine = int(round(T_hor / dt_fine))
    sq_dt = math.sqrt(dt_fine)
    dW_stream = [rng.gauss(0.0, 1.0) * sq_dt for _ in range(n_fine)]

    def sim_threshold_path(th_val):
        d_state = 0.0
        x_state = 0.0
        pts = [(0.0, 0.0)]
        rec_every = 200  # every 0.10 yr
        for step_i, dw in enumerate(dW_stream, 1):
            d_state += mu_d * dt_fine + sigma_d * dw
            while abs(d_state) >= th_val:
                sign_y = 1.0 if d_state >= th_val else -1.0
                x_state += c0 * th_val * sign_y
                d_state -= sign_y * th_val
            if step_i % rec_every == 0:
                pts.append((round(step_i * dt_fine, 3), round(x_state, 4)))
        return pts

    path_th045 = sim_threshold_path(0.45)
    path_th012 = sim_threshold_path(0.12)
    path_th004 = sim_threshold_path(0.04)
    # Exact Donsker limit path driven by the identical dW_stream
    path_limit = [(0.0, 0.0)]
    x_lim = 0.0
    for step_i, dw in enumerate(dW_stream, 1):
        x_lim += c0 * mu_d * dt_fine + c0 * sigma_d * dw
        if step_i % 200 == 0:
            path_limit.append((round(step_i * dt_fine, 3), round(x_lim, 4)))
    # Sample Bilateral Gamma path on 0.05 yr grid (subsampled at 0.10)
    path_bg = [(0.0, 0.0)]
    s_bg = 0.0
    for step_i in range(1, n_bg_steps + 1):
        s_bg += rng.gammavariate(c_pos * dt_bg, 1.0 / lam_bg) - rng.gammavariate(c_neg * dt_bg, 1.0 / lam_bg)
        if step_i % 2 == 0:
            path_bg.append((round(step_i * dt_bg, 3), round(s_bg, 4)))

    # Gompertz-Makeham Mortality Horizon T_death (adult horizon starting age 20, max span 85 yr)
    a_mort, b_mort, g_mort = 0.0012, 0.00045, 0.082
    T_max_life = 85.0
    dt_m = 0.02
    n_m = int(round(T_max_life / dt_m))
    # Exact survival S(t) and density f(t) = h(t)*S(t), conditioned on T_death <= T_max_life
    surv = [1.0] * (n_m + 1)
    cum_H = 0.0
    for i in range(1, n_m + 1):
        t_mid = (i - 0.5) * dt_m
        cum_H += (a_mort + b_mort * math.exp(g_mort * t_mid)) * dt_m
        surv[i] = math.exp(-cum_H)
    cdf_m = [(1.0 - surv[i]) / (1.0 - surv[-1]) for i in range(n_m + 1)]
    e_T = 0.0
    e_T2 = 0.0
    for i in range(1, n_m + 1):
        t_mid = (i - 0.5) * dt_m
        dp = cdf_m[i] - cdf_m[i - 1]
        e_T += t_mid * dp
        e_T2 += (t_mid * t_mid) * dp
    sd_T = math.sqrt(e_T2 - e_T * e_T)

    r_str = 0.25
    var_rate_str = 0.36
    theo_death_mean = r_str * e_T
    theo_death_sd = math.sqrt((r_str ** 2) * (sd_T ** 2) + var_rate_str * e_T)

    # Monte Carlo over 10,000 lives (Bilateral Gamma pure-jump stream stopped at T_death)
    x_death_mc = []
    t_death_mc = []
    # Build mortality quantile lookup
    m_bins = 2048
    m_q = [0.0] * (m_bins + 1)
    idx_m = 0
    for b in range(m_bins + 1):
        u = b / m_bins
        while idx_m < n_m and cdf_m[idx_m + 1] < u:
            idx_m += 1
        if idx_m >= n_m:
            m_q[b] = T_max_life
        else:
            c0_m, c1_m = cdf_m[idx_m], cdf_m[idx_m + 1]
            fr = (u - c0_m) / (c1_m - c0_m) if c1_m > c0_m else 0.0
            m_q[b] = (idx_m + fr) * dt_m

    for _ in range(10000):
        td = sample_from_qtable(rng, m_q, n_bins=m_bins)
        gp = rng.gammavariate(c_pos * td, 1.0 / lam_bg)
        gm = rng.gammavariate(c_neg * td, 1.0 / lam_bg)
        x_death_mc.append(gp - gm)
        t_death_mc.append(td)
    mc_td_mean = sum(t_death_mc) / len(t_death_mc)
    mc_xd_mean = sum(x_death_mc) / len(x_death_mc)
    mc_xd_sd = math.sqrt(sum((x - mc_xd_mean) ** 2 for x in x_death_mc) / len(x_death_mc))

    # Histogram of X_{T_death} for Figure 5(b)
    x_min_h, x_max_h, n_hist = -4.0, 34.0, 38
    bw = (x_max_h - x_min_h) / n_hist
    hist_cnts = [0] * n_hist
    for x in x_death_mc:
        b = int((x - x_min_h) / bw)
        if 0 <= b < n_hist:
            hist_cnts[b] += 1
    hist_x = [round(x_min_h + (b + 0.5) * bw, 3) for b in range(n_hist)]
    hist_dens = [round(c / (len(x_death_mc) * bw), 5) for c in hist_cnts]

    print(
        f"  Mortality Horizon (Gompertz-Makeham): E[T_death]={e_T:.2f}y (MC {mc_td_mean:.2f}y), "
        f"SD[T_death]={sd_T:.2f}y"
    )
    print(
        f"    Lifetime X_{{T_death}}: Exact E={theo_death_mean:.3f}, SD={theo_death_sd:.3f} | "
        f"MC E={mc_xd_mean:.3f}, SD={mc_xd_sd:.3f}"
    )

    return {
        "theo_mean_T20": theo_mean_T,
        "theo_sd_T20": round(theo_sd_T, 4),
        "theo_ou_v_mean": round(theo_ou_v_mean, 4),
        "theo_ou_v_sd": round(theo_ou_v_sd, 4),
        "proj_thought": {k: round(v, 4) for k, v in proj_thought.items()},
        "scaling_rows": scaling_rows,
        "bg_stream": {"mean": round(bg_mean, 4), "sd": round(bg_sd, 4)},
        "paths": {
            "t": [p[0] for p in path_limit],
            "th045": [p[1] for p in path_th045],
            "th012": [p[1] for p in path_th012],
            "th004": [p[1] for p in path_th004],
            "donsker_limit": [p[1] for p in path_limit],
            "bilateral_gamma": [p[1] for p in path_bg],
        },
        "mortality": {
            "e_T": round(e_T, 3),
            "sd_T": round(sd_T, 3),
            "theo_mean": round(theo_death_mean, 4),
            "theo_sd": round(theo_death_sd, 4),
            "mc_mean": round(mc_xd_mean, 4),
            "mc_sd": round(mc_xd_sd, 4),
            "hist_x": hist_x,
            "hist_dens": hist_dens,
        },
    }


def main():
    t0 = time.time()
    rng = random.Random(20261213)
    c1 = run_check1_wald_ddm(rng)
    c2 = run_check2_subconscious_incubation(rng)
    c3 = run_check3_coupled_conceptions(rng)
    c4 = run_check4_util_and_bridges(rng)
    c5 = run_check5_stream_of_consciousness(rng)

    out_dir = os.path.dirname(os.path.abspath(__file__))
    out_path = os.path.join(out_dir, "draft4_sim_data.json")
    payload = {
        "check1_wald": c1,
        "check2_incubation": c2,
        "check3_coupled": c3,
        "check4_util_bridges": c4,
        "check5_stream": c5,
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    elapsed = time.time() - t0
    print(f"\nSaved all verified Draft 4 data to {out_path} in {elapsed:.2f}s.")


if __name__ == "__main__":
    main()
