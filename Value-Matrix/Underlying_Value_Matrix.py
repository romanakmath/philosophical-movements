"""Compute projection metrics between philosophical frameworks and derived values.

This module projects context-dependent derived value variant vectors onto a
mean-centered 5D philosophical basis matrix across five fundamental axes:
Objectivity (e1), Internal vs. External (e2), Structure vs. Openness (e3),
Present vs. Teleology (e4), and Impulse vs. Reflexivity (e5). It computes
cosine similarity statistics and Euclidean distances, printing formatted
Markdown summary tables.
"""

import numpy as np

# Fundamental philosophical frameworks spanning the 5D basis space
concepts = [
    "Nihilism",
    "Deontology",
    "Utilitarianism",
    "Stoicism",
    "Virtue_Ethics",
]

# Philosophical basis matrix V (rows: concepts, columns: axes e1 to e5)
V = np.array([
    [-1.0,  0.0, -1.0, -1.0,  1.0],
    [ 1.0, -1.0,  1.0, -1.0,  1.0],
    [ 1.0,  1.0,  1.0,  1.0,  1.0],
    [ 1.0, -1.0,  1.0,  0.0,  1.0],
    [ 1.0, -1.0,  0.0,  1.0,  1.0],
], dtype=float)

# Derived value categories, each modeled by three variant sub-vectors (w1, w2, w3)
variants = {
    "Aesthetics_Classical": [
        [0.8, 0.0, 0.9, 0.2, 0.4],
        [0.6, -0.4, 0.7, -0.3, 0.6],
        [0.5, -0.6, 0.4, 0.5, 0.7],
    ],
    "Aesthetics_Dionysian": [
        [-0.8, -0.3, -0.9, -0.8, -0.9],
        [-0.9, 0.2, -0.8, -0.6, -0.7],
        [-0.6, -0.5, -0.7, -0.9, -0.5],
    ],
    "Care_Prosociality": [
        [0.4, 0.8, 0.2, 0.6, 0.3],
        [0.7, 0.2, 0.7, -0.2, 0.4],
        [0.5, -0.3, 0.1, 0.7, 0.6],
    ],
    "Social_Adaptation": [
        [0.0, 1.0, 0.2, 0.3, 0.8],
        [-0.2, 0.9, -0.2, 0.5, 0.6],
        [0.2, 0.8, 0.5, 0.4, 0.7],
    ],
    "Retributive_Sanction": [
        [0.7, 0.6, 0.8, -0.2, -0.6],
        [-0.4, 0.5, -0.5, -0.6, -0.8],
        [0.6, 0.8, 0.7, 0.8, 0.4],
    ],
    "Self_Preservation": [
        [0.3, 0.4, 0.6, 0.9, 0.5],
        [0.4, -0.5, 0.5, 0.7, 0.8],
        [0.2, 0.6, 0.4, 0.8, 0.2],
    ],
}

# Center the basis matrix column-wise to remove uniform baseline offsets
V_c = V - V.mean(axis=0, keepdims=True)
# Precompute L2 norms of the centered concept vectors
v_n = np.linalg.norm(V_c, axis=1, keepdims=True)

derived_names = list(variants.keys())
stats = {d: {} for d in derived_names}

for d_name, w_list in variants.items():
    # Convert variant list to matrix W (shape: 3 x 5) and compute row L2 norms
    W = np.array(w_list, dtype=float)
    w_n = np.linalg.norm(W, axis=1, keepdims=True).T

    # Compute pairwise cosine similarities and Euclidean distances (shape: 5 x 3)
    cos_m = (V_c @ W.T) / (v_n @ w_n)
    dist_m = np.linalg.norm(V_c[:, None, :] - W[None, :, :], axis=2)

    # Aggregate variant-level scores into summary metrics per concept
    for i, c in enumerate(concepts):
        r = cos_m[i]
        # Select the cosine similarity with the largest absolute magnitude
        s_max = float(r[np.argmax(np.abs(r))])
        stats[d_name][c] = {
            "mean": float(np.mean(r)),
            "smax": s_max,
            "span": float(np.max(r) - np.min(r)),
            "dist": float(np.mean(dist_m[i])),
        }

# Global overview table (all derived values x philosophical frameworks)
print("## 1. Global Overview (All Derived Values x Frameworks)\n")
print("| Derived Value | Framework | Mean | SignedMax | Span | MeanDist |")
print("| :--- | :--- | :---: | :---: | :---: | :---: |")
for d_name in derived_names:
    for c in concepts:
        s = stats[d_name][c]
        print(
            f"| **{d_name}** | {c} | `{s['mean']:+.3f}` "
            f"| `{s['smax']:+.3f}` | `{s['span']:.3f}` | `{s['dist']:.3f}` |"
        )

# Per-framework profile breakdown with percentage shares
print("\n## 2. Profile Distribution per Framework\n")
for c in concepts:
    # Clip negative mean similarities to zero before normalizing to 100%
    pos_vals = np.array([max(0.0, stats[d][c]["mean"]) for d in derived_names])
    pos_sum = pos_vals.sum()
    shares = (pos_vals / pos_sum * 100.0) if pos_sum > 0 else np.zeros_like(pos_vals)

    print(f"### {c}\n")
    print("| Derived Value | Mean | SignedMax | Alignment (%) | Positive Profile Share (%) |")
    print("| :--- | :---: | :---: | :---: | :---: |")
    for idx, d_name in enumerate(derived_names):
        s = stats[d_name][c]
        print(
            f"| **{d_name}** | `{s['mean']:+.3f}` | `{s['smax']:+.3f}` "
            f"| `{s['mean']*100:+6.1f}%` | `{shares[idx]:5.1f}%` |"
        )
    print()