"""Simulate single-step actions and multi-step trajectories in the 5D basis space.

Projects static action vectors (3 simple scenarios) and probabilistic 2-step
trajectories (2 complex scenarios) onto the mean-centered 5D philosophical
basis matrix (Nihilism, Deontology, Utilitarianism, Stoicism, Virtue_Ethics)
and prints both probability-sweep overview tables and per-framework breakdown tables.
"""

import numpy as np

CONCEPTS = [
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

# Center values
V_C = V - V.mean(axis=0, keepdims=True)
V_NORM = np.linalg.norm(V_C, axis=1, keepdims=True)


def cosine_projection(action_vec: np.ndarray) -> np.ndarray:
    """Compute cosine similarity between a 5D action vector and V_C."""
    a = np.asarray(action_vec, dtype=float)
    a_norm = np.linalg.norm(a)

    if a_norm == 0.0:
        return np.zeros(V_C.shape[0], dtype=float)
    
    return ((V_C @ a) / (V_NORM[:, 0] * a_norm)).ravel()


def classify_stance(score: float, threshold: float = 0.15) -> str:
    """Classify cosine similarity into positive, negative, or neutral."""
    if score > threshold:
        return "positive"
    
    if score < -threshold:
        return "negative"
    
    return "neutral"


def print_sweep_table(title: str, t1_label: str, t1_vec: np.ndarray, t2_success: np.ndarray, t2_fail: np.ndarray, probs: tuple[float, ...] = (0.8, 0.5, 0.2)):
    """Print wide probability-sweep overview table across all 5 concepts."""
    print(f"### {title}\n")
    print("| Scenario | " + " | ".join(CONCEPTS) + " |")
    print("| :--- | " + " | ".join([":---:"] * len(CONCEPTS)) + " |")

    rows = [(t1_label, t1_vec)]

    for p in probs:
        expected_vec = t1_vec + p * t2_success + (1.0 - p) * t2_fail
        rows.append((f"Ex-Ante Expected Path (p={p:.1f})", expected_vec))

    rows.append(("Ex-Post Realized Failure (1-p)", t1_vec + t2_fail))

    for label, vec in rows:
        scores = cosine_projection(vec)
        cells = " | ".join(f"`{s:+.3f}`" for s in scores)
        print(f"| {label} | {cells} |")

    print()


def print_scenario_table(title: str, vec: np.ndarray):
    """Print a breakdown table for one action across all 5 frameworks."""
    scores = cosine_projection(vec)
    print(f"### {title}\n")
    print("| Framework | Cosine | Alignment (%) | Stance |")
    print("| :--- | :---: | :---: | :--- |")

    for concept, score in zip(CONCEPTS, scores):
        pct = score * 100.0
        stance = classify_stance(float(score))
        print(f"| **{concept}** | `{score:+.3f}` | `{pct:+6.1f}%` | {stance} |")

    print()


# 1. Three simple single-step action scenarios [e1, e2, e3, e4, e5]
simple_scenarios = {
    "S1: Help Stranger in Acute Need": np.array([0.5, 0.8, 0.2, 0.4, 0.5]),
    "S2: Unnecessary White Lie (Convenience)": np.array([-0.7, 0.3, -0.8, -0.5, -0.6]),
    "S3: Rigid Rule Adherence Despite Context": np.array([0.6, -0.4, 1.0, -0.6, 0.7]),
}

print("## 1. Simple Single-Step Action Scenarios\n")

for name, vec in simple_scenarios.items():
    print_scenario_table(name, vec)


# 2. Two complex 2-step trajectory scenarios with outcome probability p
print("## 2. Complex Trajectory Scenarios (Means vs. Probabilistic Ends)\n")

# Scenario 4: Whistleblowing (rule breach at t=1) for long-term public good (t=2)
s4_t1 = np.array([-0.4, 0.2, -0.9, -0.4, 0.8])
s4_t2_success = np.array([0.8, 0.9, 0.5, 1.0, 0.7])
s4_t2_fail = np.array([-0.6, 0.8, -0.6, -0.7, 0.3])

print_sweep_table(
    "S4: Whistleblowing for Public Reform (Probability Sweep)",
    "t=1: Rule Breach (Means)",
    s4_t1,
    s4_t2_success,
    s4_t2_fail,
)

print_scenario_table("S4 (t=1): Rule Breach (Means)", s4_t1)
print_scenario_table(
    "S4 (Ex-Ante, p=0.8): Whistleblowing Path",
    s4_t1 + 0.8 * s4_t2_success + 0.2 * s4_t2_fail,
)

print_scenario_table("S4 (Ex-Post Failure): Realized Loss", s4_t1 + s4_t2_fail)

# Scenario 5: Harmful manipulation (t=1) aiming for positive outcome (t=2)
s5_t1 = np.array([-0.6, 0.5, -0.8, -0.7, -0.4])
s5_t2_success = np.array([0.6, 0.9, 0.4, 1.0, 0.5])
s5_t2_fail = np.array([-0.7, 0.9, -0.5, -0.8, 0.2])

print_sweep_table(
    "S5: Harmful Means for an Uncertain Good End (Probability Sweep)",
    "t=1: Harmful Means",
    s5_t1,
    s5_t2_success,
    s5_t2_fail,
)

print_scenario_table("S5 (t=1): Harmful Means", s5_t1)
print_scenario_table(
    "S5 (Ex-Ante, p=0.8): Harmful Means for Good End",
    s5_t1 + 0.8 * s5_t2_success + 0.2 * s5_t2_fail,
)

print_scenario_table("S5 (Ex-Post Failure): Realized Harm", s5_t1 + s5_t2_fail)