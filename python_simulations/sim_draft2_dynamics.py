"""Reproducible verification and figure generation for phil_movements_draft2.tex.

Uses only the Python 3 standard library (math, random, time).
Verifies:
  0. Analytical identities for Tapered Bridge-IOU (exact kernel vs. 2D quadrature,
     exact transition Phi/Q vs. Euler-Maruyama SDE, exact mid-life prior at t0).
  1. Experiment 1: Kantian Volatility-Boundary Tax & Jensen expectation-projection
     gap across Draft 1 benchmark actions (unclipped R^8 vs. clipped [-1,1]^8).
  2. Experiment 2: Out-of-sample forecasting & Empirical-Bayes calibration across
     four regimes (Straight-Line EVMS, Smooth C^1 Habituation, Rough PRV, Jump Shock),
     comparing Matérn-3/2 GP, EVMS, EVMS+Jump, PRV-BMA, T-IOU-BMA, T-IOU+Jump, and
     AdaBridge+Jump (Unified Nested GP-Bridge BMA with GLR jump switching).
  3. Experiment 3: Prior-free step-betrayal and quadratic-curvature chameleon SNR
     across observation noise scales (EVMS vs. Tapered Bridge-IOU vs. PRV).
  4. Experiment 4: Dynamic 20-year life decision-making across four canonical
     8D strategies evaluated under all five Draft 1 philosophical conceptions
     (Continuous Strict Kant, Utilitarianism, Virtue Ethics, Stoicism, Active Nihilism).
  5. Experiment 5: Concrete trajectory extrapolation curves (mean and 95% credible
     bands) on a C^1 habituation sample for pgfplots visualization.
"""

import math
import random
import time


# ==============================================================================
# Linear Algebra & Kalman Filtering Helpers (Zero-Dependency Pure Python)
# ==============================================================================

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


def kf_step_1d(mu, P, H, R, y):
    d = len(mu)
    HP = [sum(H[j] * P[j][k] for j in range(d)) for k in range(d)]
    S = sum(HP[j] * H[j] for j in range(d)) + R
    innov = y - sum(H[j] * mu[j] for j in range(d))
    K = [HP[j] / S for j in range(d)]
    mu_new = [mu[j] + K[j] * innov for j in range(d)]
    P_new = [[P[i][j] - K[i] * HP[j] for j in range(d)] for i in range(d)]
    ll = -0.5 * (math.log(2.0 * math.pi * S) + (innov * innov) / S)
    return mu_new, P_new, ll


# ==============================================================================
# Draft 1 Action Space & Normative Operators
# ==============================================================================

W_RAW = {
    "Kant":   [0.3, 1.0, 1.0, 0.5, 0.0, 0.4, 1.0, 0.2],
    "Util":   [1.0, 0.1, 0.1, 0.4, 0.0, 0.2, 0.0, 0.2],
    "Virtue": [0.6, 0.6, 0.6, 1.0, 0.2, 0.8, 0.9, 0.3],
    "Stoic":  [0.4, 0.6, 0.7, 0.4, 0.0, 1.0, 0.9, 0.7],
    "Nihil":  [0.0, 0.3, 0.4, 0.9, 1.0, 0.4, 0.4, 0.0],
}

W_HAT = {
    k: [x / math.sqrt(sum(y * y for y in v)) for x in v]
    for k, v in W_RAW.items()
}


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def pi_kant_strict(a, theta2=0.25, theta3=0.50, theta7=0.40,
                   delta=0.25, kmax=1.0, beta=3.0):
    ell = dot(a, W_HAT["Kant"])
    b2, b3, b7 = a[1], a[2], a[6]
    m_perm = min(b2 + theta2, b3 + theta3, b7 + theta7)
    d = max(0.0, -m_perm)
    if m_perm <= 0.0:
        chi = 0.0
    elif m_perm >= delta:
        chi = 1.0
    else:
        u = m_perm / delta
        chi = 3.0 * u * u - 2.0 * u * u * u
    g = max(0.0, b7)
    p = kmax * math.tanh(beta * d)
    val = chi * max(0.0, ell) * g + min(0.0, ell, -p)
    return val, (m_perm < 0.0)


# ==============================================================================
# Analytical Verification: Tapered Bridge-IOU Kernel, Transition, & Prior
# ==============================================================================

def cov_int_ou(t1, t2, kappa, sigma_v):
    a, b = min(t1, t2), max(t1, t2)
    if a <= 0.0:
        return 0.0
    return (sigma_v ** 2 / (2.0 * kappa ** 2)) * (
        2.0 * a
        - (1.0 - math.exp(-kappa * a)
           + math.exp(-kappa * (b - a))
           - math.exp(-kappa * b)) / kappa
    )


def unified_exact_step(mu, P, t1, t2, T_horizon, kappa, sv, sm):
    """Exact Gaussian transition for state [m_t, Z, v_t] over [t1, t2]."""
    d = t2 - t1
    if d <= 0.0:
        return mu, P
    a = (T_horizon - t2) / (T_horizon - t1)
    b = d / (T_horizon - t1)
    fac = 1.0 - t2 / T_horizon
    ek = math.exp(-kappa * d)
    e2k = ek * ek
    cv = fac * (1.0 - ek) / kappa if sv > 0.0 else 0.0
    Phi = [[a, b, cv], [0.0, 1.0, 0.0], [0.0, 0.0, ek]]
    q_prv = (sm ** 2) * d * (T_horizon - t2) / (T_horizon - t1)
    if sv > 0.0:
        q_vv = (sv ** 2) * (1.0 - e2k) / (2.0 * kappa)
        q_mv = fac * (sv ** 2 / (2.0 * kappa ** 2)) * ((1.0 - ek) ** 2)
        q_mm = q_prv + (fac ** 2) * (sv ** 2 / (kappa ** 2)) * (
            d - 2.0 * (1.0 - ek) / kappa + (1.0 - e2k) / (2.0 * kappa)
        )
    else:
        q_vv = 0.0
        q_mv = 0.0
        q_mm = q_prv
    Q = [[q_mm, 0.0, q_mv], [0.0, 0.0, 0.0], [q_mv, 0.0, q_vv]]
    return mat_vec(Phi, mu), mat_add(mat_mul(mat_mul(Phi, P), mat_T(Phi)), Q)


def verify_analytical_identities():
    print("=" * 72)
    print("CHECK 0: Analytical Identities for Tapered Bridge-IOU")
    print("=" * 72)
    kap, sv, T = 0.35, 0.25, 20.0
    t1, t2 = 4.5, 7.2
    nq = 350
    du, dw = t1 / nq, t2 / nq
    qsum = 0.0
    for i in range(nq):
        u = (i + 0.5) * du
        for j in range(nq):
            w = (j + 0.5) * dw
            qsum += (sv ** 2 / (2.0 * kap)) * math.exp(-kap * abs(u - w)) * du * dw
    k_ex = cov_int_ou(t1, t2, kap, sv)
    print(f"Kernel k_IOU(4.5, 7.2): exact={k_ex:.8f} vs 2D-quad={qsum:.8f}")

    # Transition Phi, Q vs Euler-Maruyama SDE (M=12,000)
    rng = random.Random(42)
    mu0 = [0.2, 0.8, -0.1]
    P0 = [[0.0] * 3 for _ in range(3)]
    mu_ex, P_ex = unified_exact_step(mu0, P0, 3.0, 7.5, T, kap, sv, 0.0)
    M_em = 12000
    n_em = 450
    h_em = 4.5 / n_em
    ms, vs = [], []
    for _ in range(M_em):
        m, Z, v = mu0[0], mu0[1], mu0[2]
        for s in range(n_em):
            ts = 3.0 + s * h_em
            m = m + ((Z - m) / (T - ts) + (1.0 - ts / T) * v) * h_em
            v = v - kap * v * h_em + sv * math.sqrt(h_em) * rng.gauss(0.0, 1.0)
        ms.append(m)
        vs.append(v)
    mm, mv = sum(ms) / M_em, sum(vs) / M_em
    vm = sum((x - mm) ** 2 for x in ms) / M_em
    vv = sum((x - mv) ** 2 for x in vs) / M_em
    cmv = sum((ms[i] - mm) * (vs[i] - mv) for i in range(M_em)) / M_em
    print(f"Transition mean_m: exact={mu_ex[0]:.5f} vs EM={mm:.5f} | mean_v: exact={mu_ex[2]:.5f} vs EM={mv:.5f}")
    print(f"Transition Var_m : exact={P_ex[0][0]:.5f} vs EM={vm:.5f} | Cov_mv: exact={P_ex[0][2]:.5f} vs EM={cmv:.5f} | Var_v: exact={P_ex[2][2]:.5f} vs EM={vv:.5f}")

    # Mid-life missing-history prior at t0 = 5.0 (M=12,000)
    t0 = 5.0
    sx0, sz, r0z = 0.7, 0.9, 0.2
    a0, b0 = 1.0 - t0 / T, t0 / T
    pxx_evms = (a0 ** 2) * (sx0 ** 2) + (b0 ** 2) * (sz ** 2) + 2 * a0 * b0 * r0z * sx0 * sz
    pxz_evms = a0 * r0z * sx0 * sz + b0 * (sz ** 2)
    pmm_t0 = pxx_evms + (a0 ** 2) * cov_int_ou(t0, t0, kap, sv)
    pmv_t0 = a0 * (sv ** 2 / (2.0 * kap ** 2)) * (1.0 - math.exp(-kap * t0))
    pvv_t0 = (sv ** 2) / (2.0 * kap)
    n_s = 200
    dt_s = t0 / n_s
    ek = math.exp(-kap * dt_s)
    sd_v = math.sqrt(pvv_t0 * (1.0 - ek * ek))
    m_arr, z_arr, v_arr = [], [], []
    for _ in range(M_em):
        u1, u2 = rng.gauss(0.0, 1.0), rng.gauss(0.0, 1.0)
        x0 = sx0 * u1
        z = 0.3 + sz * (r0z * u1 + math.sqrt(1.0 - r0z * r0z) * u2)
        v = math.sqrt(pvv_t0) * rng.gauss(0.0, 1.0)
        int_v = 0.0
        for _ in range(n_s):
            v_next = ek * v + sd_v * rng.gauss(0.0, 1.0)
            int_v += 0.5 * (v + v_next) * dt_s
            v = v_next
        m_arr.append(a0 * x0 + b0 * z + a0 * int_v)
        z_arr.append(z)
        v_arr.append(v)

    def scov(xs, ys):
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / len(xs)

    print(f"Mid-life P(t0=5): Var_m={pmm_t0:.5f} (MC {scov(m_arr,m_arr):.5f}), Cov_mZ={pxz_evms:.5f} (MC {scov(m_arr,z_arr):.5f}), Cov_mv={pmv_t0:.5f} (MC {scov(m_arr,v_arr):.5f}), Var_v={pvv_t0:.5f} (MC {scov(v_arr,v_arr):.5f})")


# ==============================================================================
# Experiment 1: Kantian Volatility-Boundary Tax & Jensen Expectation Gap
# ==============================================================================

def run_experiment_1():
    print("\n" + "=" * 72)
    print("EXPERIMENT 1: Kantian Volatility-Boundary Tax (Unclipped R^8 & Clipped [-1,1]^8)")
    print("=" * 72)
    actions = {
        "#1 Help out of duty":         [0.9,  0.3,  0.2, -0.1, 0.0,  0.7,  1.0,  0.2],
        "#2 Spontaneous rescue":       [0.9,  0.3,  0.1, -0.2, 0.1, -0.4,  0.2,  0.0],
        "#5 Fair pricing (profit)":    [0.2,  0.2,  0.5,  0.2, 0.0,  0.5,  0.0,  0.4],
        "#18a Peaceful disobedience":  [0.6,  0.8,  0.7, -0.2, 0.7,  0.8,  0.9, -0.7],
        "#18c-buf (b3=-0.25)":         [0.9,  0.8, -0.25, -0.4, 0.5, 0.7,  0.9, -0.7],
        "#18c-wall (b3=-0.50)":        [0.9,  0.8, -0.50, -0.4, 0.5, 0.7,  0.9, -0.7],
        "#18c Covert rescue (b3=-0.6)":[0.9,  0.8, -0.60, -0.4, 0.5, 0.7,  0.9, -0.7],
    }
    rng = random.Random(2026)
    N = 100000
    for name, m in actions.items():
        det_k, _ = pi_kant_strict(m)
        det_u = dot(m, W_HAT["Util"])
        row = f"{name:30s} | detK={det_k:+.3f} detU={det_u:+.3f}"
        for sig in [0.10, 0.25, 0.45]:
            sk_u, pf_u, su_u = 0.0, 0, 0.0
            sk_c, pf_c = 0.0, 0
            for _ in range(N):
                noise = [sig * rng.gauss(0.0, 1.0) for _ in range(8)]
                a_u = [mj + nj for mj, nj in zip(m, noise)]
                a_c = [max(-1.0, min(1.0, val)) for val in a_u]
                vk_u, fb_u = pi_kant_strict(a_u)
                vk_c, fb_c = pi_kant_strict(a_c)
                sk_u += vk_u
                su_u += dot(a_u, W_HAT["Util"])
                if fb_u:
                    pf_u += 1
                sk_c += vk_c
                if fb_c:
                    pf_c += 1
            ek_u = sk_u / N
            ek_c = sk_c / N
            eu_u = su_u / N
            row += (
                f" || s={sig:.2f}: Unc={ek_u:+.3f}(g={ek_u-det_k:+.3f},Pf={100*pf_u/N:4.1f}%)"
                f" Clp={ek_c:+.3f}(Pf={100*pf_c/N:4.1f}%) U={eu_u:+.3f}"
            )
        print(row)


# ==============================================================================
# Experiment 2: Forecasting & Empirical-Bayes Regression Across 4 Regimes
# ==============================================================================

def run_matern32_bma(obs_t, obs_y, h_list, R_obs):
    cands = [(3.0, 0.8), (6.0, 0.8), (12.0, 1.0), (20.0, 1.0)]
    lls, all_preds = [], []
    mean_prior = 0.15
    for ell, sf in cands:
        lam = math.sqrt(3.0) / ell
        Pstat = [[sf * sf, 0.0], [0.0, (lam * sf) ** 2]]
        mu = [0.0, 0.0]
        P = [[sf * sf, 0.0], [0.0, (lam * sf) ** 2]]
        t_prev = 0.0
        total_ll = 0.0
        for t, y in zip(obs_t, obs_y):
            d = t - t_prev
            el = math.exp(-lam * d)
            Phi = [[el * (1.0 + lam * d), el * d], [-lam * lam * el * d, el * (1.0 - lam * d)]]
            FPF = mat_mul(mat_mul(Phi, Pstat), mat_T(Phi))
            Q = [[Pstat[i][j] - FPF[i][j] for j in range(2)] for i in range(2)]
            mu = mat_vec(Phi, mu)
            P = mat_add(mat_mul(mat_mul(Phi, P), mat_T(Phi)), Q)
            mu, P, ll = kf_step_1d(mu, P, [1.0, 0.0], R_obs, y - mean_prior)
            total_ll += ll
            t_prev = t
        lls.append(total_ll)
        preds = []
        m_cur, P_cur, tc = mu, P, t_prev
        for h in h_list:
            tf = t_prev + h
            d = tf - tc
            el = math.exp(-lam * d)
            Phi = [[el * (1.0 + lam * d), el * d], [-lam * lam * el * d, el * (1.0 - lam * d)]]
            FPF = mat_mul(mat_mul(Phi, Pstat), mat_T(Phi))
            Q = [[Pstat[i][j] - FPF[i][j] for j in range(2)] for i in range(2)]
            m_f = mat_vec(Phi, m_cur)
            P_f = mat_add(mat_mul(mat_mul(Phi, P_cur), mat_T(Phi)), Q)
            preds.append((mean_prior + m_f[0], P_f[0][0]))
            m_cur, P_cur, tc = m_f, P_f, tf
        all_preds.append(preds)
    mll = max(lls)
    ws = [math.exp(ll - mll) for ll in lls]
    Z = sum(ws)
    ws = [w / Z for w in ws]
    out = []
    for idx in range(len(h_list)):
        mean = sum(w * all_preds[k][idx][0] for k, w in enumerate(ws))
        var = sum(w * (all_preds[k][idx][1] + (all_preds[k][idx][0] - mean) ** 2) for k, w in enumerate(ws))
        out.append((mean, math.sqrt(max(1e-12, var))))
    return out


def run_evms(obs_t, obs_y, h_list, T_horizon, R_obs):
    mu = [0.0, 0.3]
    P = [[0.64, 0.0], [0.0, 1.0]]
    for t, y in zip(obs_t, obs_y):
        mu, P, _ = kf_step_1d(mu, P, [1.0 - t / T_horizon, t / T_horizon], R_obs, y)
    t_last = obs_t[-1]
    preds = []
    for h in h_list:
        tf = t_last + h
        hf = [1.0 - tf / T_horizon, tf / T_horizon]
        mean = hf[0] * mu[0] + hf[1] * mu[1]
        var = (hf[0] ** 2) * P[0][0] + 2.0 * hf[0] * hf[1] * P[0][1] + (hf[1] ** 2) * P[1][1]
        preds.append((mean, math.sqrt(max(1e-12, var))))
    return preds


def run_evms_jump(obs_t, obs_y, h_list, T_horizon, R_obs, z_thresh=3.5):
    def seg_ll(ts, ys, prior_v=1.0):
        mu = [0.0, 0.3]
        P = [[prior_v, 0.0], [0.0, prior_v]]
        ll = 0.0
        for t, y in zip(ts, ys):
            mu, P, dll = kf_step_1d(mu, P, [1.0 - t / T_horizon, t / T_horizon], R_obs, y)
            ll += dll
        return ll, mu, P

    base_ll, _, _ = seg_ll(obs_t, obs_y, 0.8)
    best_ll = -1e18
    best_post = None
    for c in range(8, len(obs_t) - 6):
        ll1, _, _ = seg_ll(obs_t[:c], obs_y[:c], 0.8)
        ll2, mu2, P2 = seg_ll(obs_t[c:], obs_y[c:], 1.5)
        if ll1 + ll2 > best_ll:
            best_ll = ll1 + ll2
            best_post = (mu2, P2)
    if best_ll - base_ll > 0.5 * (z_thresh ** 2):
        mu2, P2 = best_post
        t_last = obs_t[-1]
        preds = []
        for h in h_list:
            tf = t_last + h
            hf = [1.0 - tf / T_horizon, tf / T_horizon]
            mean = hf[0] * mu2[0] + hf[1] * mu2[1]
            var = (hf[0] ** 2) * P2[0][0] + 2.0 * hf[0] * hf[1] * P2[0][1] + (hf[1] ** 2) * P2[1][1]
            preds.append((mean, math.sqrt(max(1e-12, var))))
        return preds
    return run_evms(obs_t, obs_y, h_list, T_horizon, R_obs)


def run_bridge_bma(obs_t, obs_y, h_list, cands, T_horizon, R_obs, start_t=0.0, prior_x0=0.64):
    lls, all_preds = [], []
    for kap, sv, sm in cands:
        var_v0 = (sv ** 2) / (2.0 * kap) if sv > 0.0 else 0.0
        mu = [0.0, 0.3, 0.0]
        P = [[prior_x0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, var_v0]]
        t_prev = start_t
        total_ll = 0.0
        for t, y in zip(obs_t, obs_y):
            mu, P = unified_exact_step(mu, P, t_prev, t, T_horizon, kap, sv, sm)
            mu, P, ll = kf_step_1d(mu, P, [1.0, 0.0, 0.0], R_obs, y)
            total_ll += ll
            t_prev = t
        lls.append(total_ll)
        preds = []
        m_cur, P_cur, tc = mu, P, t_prev
        for h in h_list:
            tf = t_prev + h
            m_f, P_f = unified_exact_step(m_cur, P_cur, tc, tf, T_horizon, kap, sv, sm)
            preds.append((m_f[0], P_f[0][0]))
            m_cur, P_cur, tc = m_f, P_f, tf
        all_preds.append(preds)
    mll = max(lls)
    ws = [math.exp(ll - mll) for ll in lls]
    Z = sum(ws)
    ws = [w / Z for w in ws]
    out = []
    for idx in range(len(h_list)):
        mean = sum(w * all_preds[k][idx][0] for k, w in enumerate(ws))
        var = sum(w * (all_preds[k][idx][1] + (all_preds[k][idx][0] - mean) ** 2) for k, w in enumerate(ws))
        out.append((mean, math.sqrt(max(1e-12, var))))
    return out, ws


def run_bridge_jump(obs_t, obs_y, h_list, cands, T_horizon, R_obs, z_thresh=3.5):
    def seg_ll(ts, ys, st, px0):
        kap, sv, sm = 0.30, 0.12, 0.00
        mu = [0.0, 0.3, 0.0]
        P = [[px0, 0.0, 0.0], [0.0, 1.2, 0.0], [0.0, 0.0, (sv ** 2) / (2.0 * kap)]]
        tp = st
        ll = 0.0
        for t, y in zip(ts, ys):
            mu, P = unified_exact_step(mu, P, tp, t, T_horizon, kap, sv, sm)
            mu, P, dll = kf_step_1d(mu, P, [1.0, 0.0, 0.0], R_obs, y)
            ll += dll
            tp = t
        return ll

    base_ll = seg_ll(obs_t, obs_y, 0.0, 0.64)
    best_s = -1e18
    best_c = None
    for c in range(8, len(obs_t) - 6):
        ll1 = seg_ll(obs_t[:c], obs_y[:c], 0.0, 0.64)
        ll2 = seg_ll(obs_t[c:], obs_y[c:], obs_t[c] - 0.25, 2.0)
        if ll1 + ll2 > best_s:
            best_s = ll1 + ll2
            best_c = c
    if best_s - base_ll > 0.5 * (z_thresh ** 2):
        preds, ws = run_bridge_bma(
            obs_t[best_c:], obs_y[best_c:], h_list, cands, T_horizon, R_obs,
            start_t=obs_t[best_c] - 0.25, prior_x0=2.0
        )
        return preds, ws, True
    preds, ws = run_bridge_bma(obs_t, obs_y, h_list, cands, T_horizon, R_obs)
    return preds, ws, False


def run_experiment_2():
    print("\n" + "=" * 72)
    print("EXPERIMENT 2: Out-of-Sample Forecasting & Calibration (M=600, sigma_pt=0.15)")
    print("=" * 72)
    T_horizon = 20.0
    dt = 0.25
    N_obs = 40
    sigma_pt = 0.15
    R_obs = sigma_pt ** 2
    obs_t = [(k + 1) * dt for k in range(N_obs)]
    h_list = [0.5, 1.0, 3.0]

    cands_prv = [(0.30, 0.00, 0.001), (0.30, 0.00, 0.10), (0.30, 0.00, 0.20), (0.30, 0.00, 0.35)]
    cands_tiou = [(0.30, 0.001, 0.00), (0.30, 0.12, 0.00), (0.35, 0.25, 0.00), (0.45, 0.45, 0.00)]
    cands_ada = [
        (0.30, 0.00, 0.00),   # EVMS exact
        (0.30, 0.12, 0.00),   # T-IOU mild
        (0.35, 0.25, 0.00),   # T-IOU moderate
        (0.45, 0.45, 0.00),   # T-IOU strong
        (0.30, 0.00, 0.10),   # PRV mild
        (0.30, 0.00, 0.20),   # PRV moderate
        (0.30, 0.00, 0.35),   # PRV strong
    ]

    rng = random.Random(2026)
    M = 600
    regimes = [
        "Regime A: Straight-Line EVMS",
        "Regime B: Smooth C^1 Habituation Curve",
        "Regime C: Rough PRV Diffusion (sigma_m=0.20)",
        "Regime D: Mid-Life Jump Shock (|Delta|=1.0 at t=7)",
    ]
    models = ["Matern32-GP", "EVMS", "EVMS+Jump", "PRV-BMA", "T-IOU-BMA", "T-IOU+Jump", "AdaBridge+Jump"]

    for reg_idx, reg_name in enumerate(regimes):
        errs = {m: {h: [] for h in h_list} for m in models}
        covs = {m: {h: 0 for h in h_list} for m in models}
        w_evms = w_tiou = w_prv = 0.0
        j_trig = 0
        for _ in range(M):
            x0 = rng.gauss(0.0, 0.7)
            z = rng.gauss(0.3, 0.9)
            if reg_idx == 0:
                grid = [(1.0 - t / T_horizon) * x0 + (t / T_horizon) * z for t in [k * dt for k in range(1, 61)]]
            elif reg_idx == 1:
                gamma = 0.22
                turn = rng.gauss(0.0, 0.45)
                grid = [
                    x0 + (z - x0) * (1.0 - math.exp(-gamma * t)) + turn * math.sin(math.pi * t / 14.0)
                    for t in [k * dt for k in range(1, 61)]
                ]
            elif reg_idx == 2:
                sm = 0.20
                x_cur = x0
                grid = []
                t_prev = 0.0
                for k in range(1, 61):
                    t = k * dt
                    a = (T_horizon - t) / (T_horizon - t_prev)
                    b = (t - t_prev) / (T_horizon - t_prev)
                    sd = sm * math.sqrt((t - t_prev) * (T_horizon - t) / (T_horizon - t_prev))
                    x_cur = a * x_cur + b * z + rng.gauss(0.0, sd)
                    grid.append(x_cur)
                    t_prev = t
            else:
                jump = rng.choice([-1.0, 1.0])
                z2 = z + jump * 0.5
                grid = []
                for k in range(1, 61):
                    t = k * dt
                    if t < 7.0:
                        grid.append((1.0 - t / T_horizon) * x0 + (t / T_horizon) * z)
                    else:
                        x7_pre = (1.0 - 7.0 / T_horizon) * x0 + (7.0 / T_horizon) * z + jump
                        grid.append((1.0 - (t - 7.0) / (T_horizon - 7.0)) * x7_pre + ((t - 7.0) / (T_horizon - 7.0)) * z2)

            obs_y = [grid[k] + rng.gauss(0.0, sigma_pt) for k in range(N_obs)]
            y_true_f = [grid[N_obs + int(h / dt) - 1] for h in h_list]

            prv_p, _ = run_bridge_bma(obs_t, obs_y, h_list, cands_prv, T_horizon, R_obs)
            tiou_p, _ = run_bridge_bma(obs_t, obs_y, h_list, cands_tiou, T_horizon, R_obs)
            tiou_jp, _, _ = run_bridge_jump(obs_t, obs_y, h_list, cands_tiou, T_horizon, R_obs)
            ada_jp, ws_ada, trig = run_bridge_jump(obs_t, obs_y, h_list, cands_ada, T_horizon, R_obs)

            w_evms += ws_ada[0] / M
            w_tiou += sum(ws_ada[1:4]) / M
            w_prv += sum(ws_ada[4:7]) / M
            if trig:
                j_trig += 1

            pm = {
                "Matern32-GP": run_matern32_bma(obs_t, obs_y, h_list, R_obs),
                "EVMS": run_evms(obs_t, obs_y, h_list, T_horizon, R_obs),
                "EVMS+Jump": run_evms_jump(obs_t, obs_y, h_list, T_horizon, R_obs),
                "PRV-BMA": prv_p,
                "T-IOU-BMA": tiou_p,
                "T-IOU+Jump": tiou_jp,
                "AdaBridge+Jump": ada_jp,
            }
            for mn in models:
                for idx, h in enumerate(h_list):
                    pm_val, psd_val = pm[mn][idx]
                    errs[mn][h].append((pm_val - y_true_f[idx]) ** 2)
                    if abs(pm_val - y_true_f[idx]) <= 1.95996 * psd_val:
                        covs[mn][h] += 1

        print(f"\n--- {reg_name} ---")
        for mn in models:
            s = f"  {mn:15s}: "
            for h in h_list:
                s += f"h={h:.1f}yr {math.sqrt(sum(errs[mn][h])/M):.4f} ({100*covs[mn][h]/M:4.1f}%) | "
            print(s)
        print(f"  AdaBridge weights: w_EVMS={w_evms:.2f}, w_TIOU={w_tiou:.2f}, w_PRV={w_prv:.2f}, jump_rate={100*j_trig/M:.1f}%")


# ==============================================================================
# Experiment 3: Prior-Free Step & Curvature Detectors (EVMS vs T-IOU vs PRV)
# ==============================================================================

def run_experiment_3():
    print("\n" + "=" * 72)
    print("EXPERIMENT 3: Prior-Free Step & Curvature Detector SNR")
    print("=" * 72)
    T_r = 30.0
    sigma_m = 0.20
    kappa = 0.30
    sigma_v = 0.10
    Mq = 800
    for label, s_win, mode in [
        ("Step Betrayal (s=2yr, Jump=0.5)", 2.0, "step"),
        ("Quadratic Curvature (s=4yr, Mask=1.5)", 4.0, "curv"),
    ]:
        du = s_win / Mq
        us = [(i + 0.5) * du for i in range(Mq)]
        if mode == "step":
            kern = [
                (4.0 / math.sqrt(s_win)) * ((1.0 if u >= 0.5 * s_win else 0.0) - 0.5 - 0.75 * (2.0 * u / s_win - 1.0))
                for u in us
            ]
            sig = abs(sum(kern[i] * (1.0 if us[i] >= 0.5 * s_win else 0.0) * du * 0.50 for i in range(Mq)))
        else:
            kern = [math.sqrt(5.0 / s_win) * 0.5 * (3.0 * ((2.0 * u / s_win - 1.0) ** 2) - 1.0) for u in us]
            sig = abs(sum(kern[i] * 0.90 * math.exp(-0.77 * us[i]) * 1.5 * du for i in range(Mq)))

        # PRV Fubini variance
        g_prv = sum(
            (sum(kern[i] * (T_r - us[i]) * du for i in range(j, Mq)) / (T_r - us[j])) ** 2 * du
            for j in range(Mq)
        )
        vp = (sigma_m ** 2) * g_prv

        # Tapered Bridge-IOU exact variance via Fubini integration of stationary OU velocity
        H_w = [sum(kern[i] * (1.0 - us[i] / T_r) * du for i in range(j, Mq)) for j in range(Mq)]
        var_tiou = 0.0
        for j1 in range(Mq):
            for j2 in range(Mq):
                var_tiou += (
                    H_w[j1] * H_w[j2] * ((sigma_v ** 2) / (2.0 * kappa)) * math.exp(-kappa * abs(us[j1] - us[j2])) * du * du
                )

        print(f"{label} | Signal={sig:.5f} | PRV_std={math.sqrt(vp):.5f} | TIOU_std={math.sqrt(var_tiou):.5f} | ratio={math.sqrt(vp/var_tiou):.2f}x")
        for so in [0.40, 0.20, 0.10, 0.05, 0.02]:
            print(
                f"  sigma_obs={so:.2f} -> EVMS={sig/so:5.2f} | "
                f"T-IOU={sig/math.sqrt(so**2 + var_tiou):5.2f} | "
                f"PRV={sig/math.sqrt(so**2 + vp):5.2f}"
            )


# ==============================================================================
# Experiment 4: Dynamic 20-Year Decision Strategies Across 5 Philosophies
# ==============================================================================

def traj_S1(t):
    f = 1.0 - math.exp(-0.22 * t)
    x0 = [0.4, 0.25, 0.10, 0.1, 0.0, 0.5, 0.4, 0.2]
    z = [0.8, 0.65, 0.65, 0.5, 0.3, 0.8, 0.9, 0.2]
    return [(1.0 - f) * a + f * b for a, b in zip(x0, z)]


def traj_S2(t):
    base = traj_S1(t)
    bump = math.exp(-((t - 7.0) / 2.2) ** 2)
    base[0] += 0.55 * bump
    base[2] -= 1.30 * bump
    base[7] -= 0.70 * bump
    return base


def traj_S3(t):
    base = traj_S1(t)
    dip = math.exp(-((t - 7.0) / 2.5) ** 2)
    base[1] -= 0.45 * dip
    base[2] -= 0.45 * dip
    base[5] -= 0.60
    return base


def traj_S4(t):
    f = 1.0 - math.exp(-0.20 * t)
    x0 = [0.2, 0.2, 0.3, 0.4, 0.3, 0.3, 0.3, -0.1]
    z = [0.5, 0.5, 0.5, 0.7, 0.9, 0.6, 0.7, -0.6]
    return [(1.0 - f) * a + f * b for a, b in zip(x0, z)]


def run_experiment_4():
    print("\n" + "=" * 72)
    print("EXPERIMENT 4: 20-Year Dynamic Life Strategies Across 5 Philosophies")
    print("=" * 72)
    rng = random.Random(777)
    ts = [(k + 0.5) * 0.25 for k in range(80)]
    strats = [
        ("S1: Principled Integrity", traj_S1, 0.10),
        ("S2: Covert Util. Shortcut", traj_S2, 0.10),
        ("S3: High-Vol Reactive", traj_S3, 0.40),
        ("S4: Iconoclastic Creator", traj_S4, 0.12),
    ]
    N_in = 1000
    for name, fn, sig_act in strats:
        char_sc = {p: 0.0 for p in ["Kant", "Util", "Virtue", "Stoic", "Nihil"]}
        enac_sc = {p: 0.0 for p in ["Kant", "Util", "Virtue", "Stoic", "Nihil"]}
        forb_char = 0.0
        forb_enac = 0.0
        for t in ts:
            m = fn(t)
            vk, fb = pi_kant_strict(m)
            char_sc["Kant"] += vk / len(ts)
            if fb:
                forb_char += 1.0 / len(ts)
            for p in ["Util", "Virtue", "Stoic", "Nihil"]:
                char_sc[p] += dot(m, W_HAT[p]) / len(ts)
            sk = 0.0
            sfb = 0
            s_lin = {p: 0.0 for p in ["Util", "Virtue", "Stoic", "Nihil"]}
            for _ in range(N_in):
                a = [mj + sig_act * rng.gauss(0.0, 1.0) for mj in m]
                vk_e, fb_e = pi_kant_strict(a)
                sk += vk_e
                if fb_e:
                    sfb += 1
                for p in ["Util", "Virtue", "Stoic", "Nihil"]:
                    s_lin[p] += dot(a, W_HAT[p])
            enac_sc["Kant"] += (sk / N_in) / len(ts)
            forb_enac += (sfb / N_in) / len(ts)
            for p in ["Util", "Virtue", "Stoic", "Nihil"]:
                enac_sc[p] += (s_lin[p] / N_in) / len(ts)
        print(f"{name:28s} (sig={sig_act:.2f}):")
        print(
            f"  Char Pi(m_t) : Kant={char_sc['Kant']:+.3f} (Pf={100*forb_char:4.1f}%) | "
            f"Util={char_sc['Util']:+.3f} | Virt={char_sc['Virtue']:+.3f} | "
            f"Stoic={char_sc['Stoic']:+.3f} | Nihil={char_sc['Nihil']:+.3f}"
        )
        print(
            f"  Enact E[Pi]  : Kant={enac_sc['Kant']:+.3f} (Pf={100*forb_enac:4.1f}%) | "
            f"Util={enac_sc['Util']:+.3f} | Virt={enac_sc['Virtue']:+.3f} | "
            f"Stoic={enac_sc['Stoic']:+.3f} | Nihil={enac_sc['Nihil']:+.3f}"
        )

    # Print pgfplots coordinates at t=0, 1, ..., 20 for Kant Strict, Util, and Nihil (character curves)
    print("\n--- Plot Coordinates: Strategy Curves (t=0..20, step 1.0) ---")
    t_grid = [0.5 * k for k in range(41)]
    for phil in ["Kant", "Util", "Nihil"]:
        print(f"Philosophy = {phil}:")
        for sname, fn, _ in strats:
            pts = []
            for t in t_grid:
                m = fn(t)
                v = pi_kant_strict(m)[0] if phil == "Kant" else dot(m, W_HAT[phil])
                pts.append(f"({t:.1f},{v:.3f})")
            print(f"  {sname}: " + " ".join(pts))


# ==============================================================================
# Experiment 5: Concrete Sample Extrapolation Plot for pgfplots
# ==============================================================================

def run_experiment_5():
    print("\n" + "=" * 72)
    print("EXPERIMENT 5: Sample Smooth C^1 Extrapolation Curves for pgfplots")
    print("=" * 72)
    T_horizon = 20.0
    dt = 0.25
    N_obs = 40
    sigma_pt = 0.15
    R_obs = sigma_pt ** 2
    obs_t = [(k + 1) * dt for k in range(N_obs)]
    h_grid = [0.5 * k for k in range(1, 13)]  # +0.5 .. +6.0 yr -> t = 10.5 .. 16.0

    rng = random.Random(314)
    x0 = -0.30
    z = 1.15
    gamma = 0.22
    turn = 0.42
    true_all = [
        (0.25 * k, x0 + (z - x0) * (1.0 - math.exp(-gamma * 0.25 * k)) + turn * math.sin(math.pi * 0.25 * k / 14.0))
        for k in range(1, 65)
    ]
    obs_y = [true_all[k][1] + rng.gauss(0.0, sigma_pt) for k in range(N_obs)]

    cands_prv = [(0.30, 0.00, 0.001), (0.30, 0.00, 0.10), (0.30, 0.00, 0.20), (0.30, 0.00, 0.35)]
    cands_tiou = [(0.30, 0.001, 0.00), (0.30, 0.12, 0.00), (0.35, 0.25, 0.00), (0.45, 0.45, 0.00)]

    evms_p = run_evms(obs_t, obs_y, h_grid, T_horizon, R_obs)
    mat_p = run_matern32_bma(obs_t, obs_y, h_grid, R_obs)
    prv_p, _ = run_bridge_bma(obs_t, obs_y, h_grid, cands_prv, T_horizon, R_obs)
    tiou_p, _ = run_bridge_bma(obs_t, obs_y, h_grid, cands_tiou, T_horizon, R_obs)

    print("True curve (every 0.5yr): " + " ".join(f"({t:.2f},{y:.3f})" for t, y in true_all if abs(t * 2 - round(t * 2)) < 1e-6))
    print("Obs pts (every 0.5yr): " + " ".join(f"({obs_t[k]:.2f},{obs_y[k]:.3f})" for k in range(1, N_obs, 2)))
    for label, preds in [("EVMS", evms_p), ("Matern32", mat_p), ("PRV", prv_p), ("T-IOU", tiou_p)]:
        mean_pts = " ".join(f"({10.0 + h:.1f},{m:.3f})" for h, (m, sd) in zip(h_grid, preds))
        up_pts = " ".join(f"({10.0 + h:.1f},{m + 1.96 * sd:.3f})" for h, (m, sd) in zip(h_grid, preds))
        lo_pts = " ".join(f"({10.0 + h:.1f},{m - 1.96 * sd:.3f})" for h, (m, sd) in zip(h_grid, preds))
        print(f"{label:8s} mean: {mean_pts}")
        print(f"{label:8s} +95 : {up_pts}")
        print(f"{label:8s} -95 : {lo_pts}")


def run_walkthrough_util_demo():
    """Verify worked single-act example and generate pgfplots coordinates for Section 2."""
    print("\n" + "=" * 72)
    print("WALKTHROUGH DEMO: Linear Utilitarian Action -> EVMS vs T-IOU / AdaBridge")
    print("=" * 72)
    T = 20.0
    sigma_act = 0.12
    R_act = sigma_act ** 2
    a1 = [0.9, 0.3, 0.2, -0.1, 0.0, 0.7, 1.0, 0.2]   # Draft 1 #1 Help out of duty
    a5 = [0.2, 0.2, 0.5, 0.2, 0.0, 0.5, 0.0, 0.4]    # Draft 1 #5 Fair pricing
    a10 = [0.9, 0.2, -0.9, 0.0, 0.1, 0.6, 0.8, -0.3] # Draft 1 #10 Lie to murderer
    a20 = [-0.8, -0.6, -1.0, 0.1, 0.0, 0.4, -0.9, -0.4] # Draft 1 #20 Betray partner
    for lbl, a in [("#1", a1), ("#5", a5), ("#10", a10), ("#20", a20)]:
        print(f"  {lbl:3s}: Pi_Util={dot(a, W_HAT['Util']):+.4f} | Pi_Kant_strict={pi_kant_strict(a)[0]:+.4f}")

    # Worked 1-step update at t1 = 5.0 from prior (X0=0.45, Z=0.55, v0=0)
    t1 = 5.0
    y1 = dot(a1, W_HAT["Util"])
    h1 = [1.0 - t1 / T, t1 / T]
    pred_prior = h1[0] * 0.45 + h1[1] * 0.55
    e1 = y1 - pred_prior
    mu_ev, P_ev, _ = kf_step_1d([0.45, 0.55], [[0.16, 0.0], [0.0, 0.36]], h1, R_act, y1)
    kap, sv = 0.35, 0.25
    mu_t0, P_t0 = unified_exact_step([0.45, 0.55, 0.0], [[0.16, 0.0, 0.0], [0.0, 0.36, 0.0], [0.0, 0.0, sv**2 / (2.0 * kap)]], 0.0, t1, T, kap, sv, 0.0)
    mu_t1, P_t1, _ = kf_step_1d(mu_t0, P_t0, [1.0, 0.0, 0.0], R_act, y1)
    print(f"\nWorked 1-step at t1=5.0: y1={y1:.4f}, pred={pred_prior:.4f}, e1={e1:+.4f}")
    print(f"  EVMS  post: X0={mu_ev[0]:.4f}, Z={mu_ev[1]:.4f}, m(5)={(1-5/T)*mu_ev[0]+(5/T)*mu_ev[1]:.4f}")
    print(f"  T-IOU post: m(5)={mu_t1[0]:.4f}, Z={mu_t1[1]:.4f}, v(5)={mu_t1[2]:+.4f}")
    for tf in [5.0, 8.0, 12.0, 20.0]:
        h = tf - t1
        ev_v = (1.0 - tf / T) * mu_ev[0] + (tf / T) * mu_ev[1]
        chord = ((T - tf) / (T - t1)) * mu_t1[0] + (h / (T - t1)) * mu_t1[1]
        arc = (1.0 - tf / T) * ((1.0 - math.exp(-kap * h)) / kap) * mu_t1[2] if h > 0 else 0.0
        print(f"    t={tf:4.1f}: EVMS={ev_v:.4f} | T-IOU chord={chord:.4f} + arc={arc:+.4f} = {chord+arc:.4f}")

    # Visual Panels (b) and (c): quarterly observations on (0, 10], forecast on [10.0, 20.0]
    dt = 0.25
    N_obs = 40
    sigma_pt = 0.10
    R_obs = sigma_pt ** 2
    obs_t = [(k + 1) * dt for k in range(N_obs)]
    h_grid = [0.5 * k for k in range(1, 21)] # t = 10.5 .. 20.0
    cands_ada = [
        (0.30, 0.00, 0.00),
        (0.30, 0.12, 0.00),
        (0.35, 0.25, 0.00),
        (0.45, 0.45, 0.00),
        (0.30, 0.00, 0.10),
        (0.30, 0.00, 0.20),
        (0.30, 0.00, 0.35),
    ]

    # Panel (b): Smooth C^1 Utilitarian trajectory (seed 24)
    rng_b = random.Random(24)
    x0_b, z_b = 0.47, 0.55
    m_c, v_c = x0_b, 0.0
    path_b = [(0.0, x0_b)]
    for k in range(1, 81):
        for _ in range(5):
            t_now = (k - 1) * dt + _ * (dt / 5.0)
            if t_now < T - 1e-6:
                m_c += ((z_b - m_c) / (T - t_now) + (1.0 - t_now / T) * v_c) * (dt / 5.0)
            v_c += -0.35 * v_c * (dt / 5.0) + 0.25 * math.sqrt(dt / 5.0) * rng_b.gauss(0.0, 1.0)
        path_b.append((k * dt, m_c))
    oy_b = [y + rng_b.gauss(0.0, sigma_pt) for _, y in path_b[1 : N_obs + 1]]

    mu_ev_b = [0.0, 0.3]
    P_ev_b = [[0.64, 0.0], [0.0, 1.0]]
    for t, y in zip(obs_t, oy_b):
        mu_ev_b, P_ev_b, _ = kf_step_1d(mu_ev_b, P_ev_b, [1.0 - t / T, t / T], R_obs, y)
    evms_b = run_evms(obs_t, oy_b, h_grid, T, R_obs)

    mu_ti = [0.0, 0.3, 0.0]
    P_ti = [[0.64, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, (0.25 ** 2) / (2.0 * 0.35)]]
    tp = 0.0
    for t, y in zip(obs_t, oy_b):
        mu_ti, P_ti = unified_exact_step(mu_ti, P_ti, tp, t, T, 0.35, 0.25, 0.0)
        mu_ti, P_ti, _ = kf_step_1d(mu_ti, P_ti, [1.0, 0.0, 0.0], R_obs, y)
        tp = t
    ada_b, w_b, jp_b = run_bridge_jump(obs_t, oy_b, h_grid, cands_ada, T, R_obs, z_thresh=3.5)

    print(f"\nPanel (b) Smooth Surge: EVMS (X0={mu_ev_b[0]:.3f}, Z={mu_ev_b[1]:.3f}), TIOU (m10={mu_ti[0]:.3f}, Z={mu_ti[1]:.3f}, v10={mu_ti[2]:+.3f})")
    print(f"Panel (b) Ada weights={[round(w,3) for w in w_b]}, jump={jp_b}")
    print("B_true  : " + " ".join(f"({t:.1f},{y:.3f})" for t, y in path_b if abs(t * 2 - round(t * 2)) < 1e-6))
    print("B_obs   : " + " ".join(f"({obs_t[k]:.2f},{oy_b[k]:.3f})" for k in range(1, N_obs, 2)))
    print("B_evms  : " + " ".join(f"({t:.1f},{(1-t/T)*mu_ev_b[0]+(t/T)*mu_ev_b[1]:.3f})" for t in [0.0] + [10.0 + h for h in h_grid]))
    print("B_evms+ : " + f"(10.0,{((1-10/T)*mu_ev_b[0]+(10/T)*mu_ev_b[1]):.3f}) " + " ".join(f"({10.0+h:.1f},{m+1.96*sd:.3f})" for h, (m, sd) in zip(h_grid, evms_b)))
    print("B_evms- : " + f"(10.0,{((1-10/T)*mu_ev_b[0]+(10/T)*mu_ev_b[1]):.3f}) " + " ".join(f"({10.0+h:.1f},{m-1.96*sd:.3f})" for h, (m, sd) in zip(h_grid, evms_b)))
    chord_pts = [(10.0, mu_ti[0])] + [(10.0 + h, ((T - (10.0 + h)) / (T - 10.0)) * mu_ti[0] + (h / (T - 10.0)) * mu_ti[1]) for h in h_grid]
    print("B_chord : " + " ".join(f"({t:.1f},{y:.3f})" for t, y in chord_pts))
    tiou_pts = [(10.0, mu_ti[0])] + [(10.0 + h, ((T - (10.0 + h)) / (T - 10.0)) * mu_ti[0] + (h / (T - 10.0)) * mu_ti[1] + (1.0 - (10.0 + h) / T) * ((1.0 - math.exp(-0.35 * h)) / 0.35) * mu_ti[2]) for h in h_grid]
    print("B_tiou  : " + " ".join(f"({t:.1f},{y:.3f})" for t, y in tiou_pts))
    print("B_ada   : " + f"(10.0,{mu_ti[0]:.3f}) " + " ".join(f"({10.0+h:.1f},{m:.3f})" for h, (m, sd) in zip(h_grid, ada_b)))
    print("B_ada+  : " + f"(10.0,{mu_ti[0]:.3f}) " + " ".join(f"({10.0+h:.1f},{m+1.96*sd:.3f})" for h, (m, sd) in zip(h_grid, ada_b)))
    print("B_ada-  : " + f"(10.0,{mu_ti[0]:.3f}) " + " ".join(f"({10.0+h:.1f},{m-1.96*sd:.3f})" for h, (m, sd) in zip(h_grid, ada_b)))

    # Panel (c): Abrupt Action Shock at t = 6.0
    def m_jump3(t):
        if t <= 6.0:
            return (1.0 - t / T) * 0.47 + (t / T) * 0.95
        return (1.0 - (t - 6.0) / (T - 6.0)) * (-0.35) + ((t - 6.0) / (T - 6.0)) * (-0.15)

    rng_c = random.Random(303)
    oy_c = [m_jump3(t) + rng_c.gauss(0.0, sigma_pt) for t in obs_t]
    mu_ev_c = [0.0, 0.3]
    P_ev_c = [[0.64, 0.0], [0.0, 1.0]]
    for t, y in zip(obs_t, oy_c):
        mu_ev_c, P_ev_c, _ = kf_step_1d(mu_ev_c, P_ev_c, [1.0 - t / T, t / T], R_obs, y)
    evms_c = run_evms(obs_t, oy_c, h_grid, T, R_obs)
    evmsj_c = run_evms_jump(obs_t, oy_c, h_grid, T, R_obs, z_thresh=3.5)
    ada_c, w_c, jp_c = run_bridge_jump(obs_t, oy_c, h_grid, cands_ada, T, R_obs, z_thresh=3.5)
    print(f"\nPanel (c) Jump Shock: EVMS (X0={mu_ev_c[0]:.3f}, Z={mu_ev_c[1]:.3f}), Ada jump={jp_c}, weights={[round(w,3) for w in w_c]}")
    print("C_true1 : " + " ".join(f"({0.5*k:.1f},{m_jump3(0.5*k):.3f})" for k in range(0, 13)))
    print("C_true2 : " + " ".join(f"({6.0+0.5*k:.1f},{m_jump3(6.0001 if k==0 else 6.0+0.5*k):.3f})" for k in range(0, 29)))
    print("C_obs   : " + " ".join(f"({obs_t[k]:.2f},{oy_c[k]:.3f})" for k in range(1, N_obs, 2)))
    print("C_evms  : " + " ".join(f"({t:.1f},{(1-t/T)*mu_ev_c[0]+(t/T)*mu_ev_c[1]:.3f})" for t in [0.0] + [10.0 + h for h in h_grid]))
    print("C_evmsJ : " + f"(6.25,{evmsj_c[0][0] - (evmsj_c[1][0]-evmsj_c[0][0])*(10.5-6.25)/0.5:.3f}) " + " ".join(f"({10.0+h:.1f},{m:.3f})" for h, (m, sd) in zip(h_grid, evmsj_c)))
    # Anchor C_ada at t=10.0 from post-jump fit at c=24
    ada_10, _, _ = run_bridge_jump(obs_t, oy_c, [0.0], cands_ada, T, R_obs, z_thresh=3.5)
    print("C_ada   : " + f"(10.0,{ada_10[0][0]:.3f}) " + " ".join(f"({10.0+h:.1f},{m:.3f})" for h, (m, sd) in zip(h_grid, ada_c)))
    print("C_ada+  : " + f"(10.0,{ada_10[0][0]+1.96*ada_10[0][1]:.3f}) " + " ".join(f"({10.0+h:.1f},{m+1.96*sd:.3f})" for h, (m, sd) in zip(h_grid, ada_c)))
    print("C_ada-  : " + f"(10.0,{ada_10[0][0]-1.96*ada_10[0][1]:.3f}) " + " ".join(f"({10.0+h:.1f},{m-1.96*sd:.3f})" for h, (m, sd) in zip(h_grid, ada_c)))


if __name__ == "__main__":
    t_start = time.time()
    verify_analytical_identities()
    run_experiment_1()
    run_experiment_2()
    run_experiment_3()
    run_experiment_4()
    run_experiment_5()
    run_walkthrough_util_demo()
    print(f"\nCompleted all verifications in {time.time() - t_start:.2f}s.")
