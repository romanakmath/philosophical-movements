"""Value Matrix Script.

Builds a discrete {-1, 0, +1} value matrix across five philosophical concepts
and seven features. On start, the user chooses whether to export
the baseline matrix directly or update entries interactively via the terminal
before writing the resulting table and definitions to a Markdown file.
"""

from pathlib import Path
import numpy as np

FEATURES = [
    "Objective Validity",
    "Consequences",
    "Duty",
    "Universalizability",
    "Virtue",
    "External Goods",
    "Affect Control",
]

FEATURE_DEFINITIONS = {
    "Objective Validity": (
        "Whether binding, mind-independent, standards of right and wrong exist "
        "(+1: affirmed, 0: non-central/ambiguous, -1: rejected)."
    ),
    "Consequences": (
        "Whether moral validity is determined by external outcomes and states of affairs "
        "(+1: outcome-based, 0: secondary/not a primary criterion, -1: outcome-independent)."
    ),
    "Duty": (
        "Whether action validity relies on obligatory "
        "rules or categorical duties "
        "(+1: duty-centered, 0: secondary/not primary, -1: rejected)."
    ),
    "Universalizability": (
        "Whether a valid principle must apply equally across actors or rational beings "
        "(+1: universalized, 0: context/role-bound, -1: rejected/perspectival)."
    ),
    "Virtue": (
        "Whether validity centers on stable character traits and excellence of the actor "
        "(+1: character-centered, 0: derived/secondary, -1: rejected)."
    ),
    "External Goods": (
        "Whether normative validity depends on external conditions, circumstances, or resources "
        "(+1: dependent/relevant, 0: neutral/not primary, -1: indifferent/independent)."
    ),
    "Affect Control": (
        "Whether action is guided by rational regulation or restraint of emotional impulses and passions "
        "(+1: active regulation, 0: not a primary criterion, -1: rejected)."
    ),
}

CONCEPTS = [
    "Nihilism",
    "Deontology",
    "Utilitarianism",
    "Stoicism",
    "Virtue Ethics",
]

# Baseline weighting matrix (rows: CONCEPTS, columns: FEATURES)
matrix = np.array([
    [-1,  0, -1, -1, -1,  0,  0],
    [ 1, -1,  1,  1,  0, -1,  0],
    [ 1,  1, -1,  1,  0,  1,  0],
    [ 1, -1,  0,  1,  1, -1,  1],
    [ 1,  0,  0,  0,  1,  1,  0],
])


def pick_index(items: list[str], label: str) -> int:
    """Prompt the user for a valid zero-based item index."""
    for idx, name in enumerate(items):
        print(f"{idx}: {name}")

    while True:
        raw = input(f"{label} index: ").strip()
        if raw.isdigit() and int(raw) < len(items):
            return int(raw)
        
        print(f"Enter a number from 0 to {len(items) - 1}.")


def write_markdown(mat: np.ndarray, output_path: Path) -> None:
    """Write the value matrix and feature definitions to a Markdown file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    header = "| Concepts | " + " | ".join(FEATURES) + " |\n"

    sep = "| :--- | " + " | ".join([":---:"] * len(FEATURES)) + " |\n"

    # Format non-zero entries with explicit '+' or '-' signs, keeping 0 unsigned
    rows = "".join(
        f"| **{concept}** | " + " | ".join(f"{v:+d}" if v != 0 else "0" for v in row) + " |\n"
        for concept, row in zip(CONCEPTS, mat)
    )

    defs_section = "\n## Feature Definitions\n\n" + "\n".join(
        f"- **{feat}:** {FEATURE_DEFINITIONS[feat]}" for feat in FEATURES
    ) + "\n"

    output_path.write_text("# Value-Matrix\n\n" + header + sep + rows + defs_section, encoding="utf-8")


valid_values = {-1, 0, 1}
output_file = Path("philosophical-movements/Value-Matrix") / "value_matrix.md"

while True:
    change_choice = input("Change any values? (y/n): ").strip().lower()

    if change_choice in {"y", "n"}:
        break

    print("Please enter 'y' or 'n'.")

if change_choice == "n":
    write_markdown(matrix, output_file)
    print(f"Saved current matrix to {output_file}.")
else:
    while True:
        c_idx = pick_index(CONCEPTS, "Concept")
        f_idx = pick_index(FEATURES, "Feature")

        while True:
            raw_val = input("Value (-1, 0 or +1): ").strip()

            # Validate input directly against the allowed discrete string tokens
            if raw_val in {"-1", "0", "1", "+1"}:
                matrix[c_idx, f_idx] = int(raw_val)
                break

            print("Only enter -1, 0 or +1.")

        # Full row rank guarantees linear independence across all philosophical concepts
        rank = np.linalg.matrix_rank(matrix)
        is_linearly_independent = bool(rank == len(CONCEPTS))
        print(f"Current rank: {rank}/{len(CONCEPTS)}")
        print(f"Linearly independent: {is_linearly_independent}")

        if not is_linearly_independent:
            print("Warning: rows are linearly dependent.")

        while True:
            save_choice = input("Save to Markdown now? (y/n): ").strip().lower()
            if save_choice in {"y", "n"}:
                break

            print("Please enter 'y' or 'n'.")

        if save_choice == "y":
            write_markdown(matrix, output_file)
            print(f"Saved to {output_file}.")
            break