# Action Outcomes & Trajectory Projections in the 5D Basis Space

## Calculation:
To evaluate concrete situations in the 5D basis space ($V_c$ spanning axes $e_1$ to $e_5$), each action is encoded as a 5D vector $\vec{a} \in [-1, 1]^5$ and projected onto each philosophical vector $\vec{v}_k^{(c)}$ via cosine similarity:

$$
\Pi_k(\vec{a}) = \text{sim}_{\cos}\left(\vec{v}_k^{(c)}, \vec{a}\right) = \frac{\vec{v}_k^{(c)} \cdot \vec{a}}{\left\Vert{}\vec{v}_k^{(c)}\right\Vert{}_2 \, \Vert{}\vec{a}\Vert{}_2} \in [-1, 1]
$$

- **Stance Labels (positive / neutral / negative):** Stance labels denote directional alignment with a frameworks structural vector rather than an absolute moral claim. For normative frameworks `positive` (cos > 0.15) indicates alignment with that frameworks decision criteria, while `negative` (cos < -0.15) indicates opposition. Values within a heuristic threshold band [-0.15, +0.15] are classified as `neutral` (reflecting near-orthogonality or competing axes components).

- **Special Case - Nihilism:** Because Nihilism rejects objective moral values and rigid normative rules, a `positive` cosine score (e.g., for rule-breaking or manipulative acts) indicates *structural consistency with value-negation and anti-conformity*, not a positive moral judgment.

- **Alignment (%):** Provided for readability, calculated as $\Pi_k(\vec{a}) \times 100\%$, representing a linear scale of cosine similarity onto [-100%, +100%] rather than a probability or fulfillment ratio.

- **Action Encoding & Trajectory Aggregation:** The action coordinates below serve as prototype encodings across $e_1$–$e_5$. For multi-step scenarios, $t$ denotes the discrete sequential decision step (with $t=1$ representing the immediate action/means and $t=2$ representing the subsequent outcome/end state), while $p \in [0, 1]$ represents the ex-ante probability that the intended positive outcome occurs (leaving $1 - p$ as the failure probability). For multi-step scenarios, two-step trajectories are modeled as probability-weighted vector sums ($\vec{a}_{\text{path}} = \vec{a}_{t=1} + p\,\vec{a}_{t=2,\text{succ}} + (1-p)\,\vec{a}_{t=2,\text{fail}}$) as a baseline linear approximation. Later extensions could be step-level constraints or temporal discounting.

## Scope & Individual Value Profiles (Composite Actors)

- **Normative Structure vs. Subjective Biography:** The 5D space models *structural consistency with normative decision principles*, not the psychological or biographical history of an actor. Predicting whether an individual *feels* good or bad about an action would require their entire lived experience, emotional state of the day and lies outside the scope of a low-dimensional decision model and is with a high probability not computable.

- **Modeling Individual Actors as Linear Combinations:** Individual subjectivity can still be represented cleanly inside the same 5D basis space without adding extra dimensions.
Rather than aligning with a single pure philosophy, an individuals personal moral compass $\vec{u}$ is modeled as a weighted linear combination of centered basis vectors:

$$
\vec{u} = \sum_{k=1}^{5} w_k \, \vec{v}_k^{(c)}
$$

- **Evaluating Actions for Composite Profiles:** For example, an actor balancing $60\%$ Deontology and $40\%$ Utilitarianism is represented by $\vec{u} = 0.6\,\vec{v}_{\text{Deontology}}^{(c)} + 0.4\,\vec{v}_{\text{Utilitarianism}}^{(c)}$. Projecting an action onto this composite profile via $\Pi_{\vec{u}}(\vec{a}) = \text{sim}_{\cos}(\vec{u}, \vec{a})$ directly measures whether the action aligns with ($\Pi_{\vec{u}} > 0$), opposes ($\Pi_{\vec{u}} < 0$), or runs orthogonal to ($\Pi_{\vec{u}} \approx 0$, e.g., due to internal tension between duty and utility) that individual's specific value mix—and naturally extends to time-varying weights $w_k(t)$ as personal priorities evolve.

## 1. Simple Single-Step Action Scenarios

### S1: Help Stranger in Acute Need

*Action vector:* $\vec{a}_{S1} = [+0.5, +0.8, +0.2, +0.4, +0.5]$

| Framework | Cosine | Alignment (%) | Stance |
| :--- | :---: | :---: | :--- |
| **Nihilism** | `-0.420` | ` -42.0%` | negative |
| **Deontology** | `-0.353` | ` -35.3%` | negative |
| **Utilitarianism** | `+0.852` | ` +85.2%` | positive |
| **Stoicism** | `-0.147` | ` -14.7%` | neutral |
| **Virtue_Ethics** | `+0.027` | `  +2.7%` | neutral |

### S2: Unnecessary White Lie (Convenience)

*Action vector:* $\vec{a}_{S2} = [-0.7, +0.3, -0.8, -0.5, -0.6]$

| Framework | Cosine | Alignment (%) | Stance |
| :--- | :---: | :---: | :--- |
| **Nihilism** | `+0.887` | ` +88.7%` | positive |
| **Deontology** | `-0.237` | ` -23.7%` | negative |
| **Utilitarianism** | `-0.333` | ` -33.3%` | negative |
| **Stoicism** | `-0.741` | ` -74.1%` | negative |
| **Virtue_Ethics** | `-0.365` | ` -36.5%` | negative |

### S3: Rigid Rule Adherence Despite Context

*Action vector:* $\vec{a}_{S3} = [+0.6, -0.4, +1.0, -0.6, +0.7]$

| Framework | Cosine | Alignment (%) | Stance |
| :--- | :---: | :---: | :--- |
| **Nihilism** | `-0.523` | ` -52.3%` | negative |
| **Deontology** | `+0.796` | ` +79.6%` | positive |
| **Utilitarianism** | `-0.111` | ` -11.1%` | neutral |
| **Stoicism** | `+0.748` | ` +74.8%` | positive |
| **Virtue_Ethics** | `-0.261` | ` -26.1%` | negative |

## 2. Complex Trajectory Scenarios (Means vs. Probabilistic Ends)

### S4: Whistleblowing for Public Reform

*Action vectors:* 
$\vec{a}_{t=1} = [-0.4, +0.2, -0.9, -0.4, +0.8]$  
$\vec{a}_{t=2,\text{succ}} = [+0.8, +0.9, +0.5, +1.0, +0.7]$ \
$\vec{a}_{t=2,\text{fail}} = [-0.6, +0.8, -0.6, -0.7, +0.3]$

#### Overview Across Probability Levels ($p$)

| Scenario | Nihilism | Deontology | Utilitarianism | Stoicism | Virtue_Ethics |
| :--- | :---: | :---: | :---: | :---: | :---: |
| t=1: Rule Breach (Means) | `+0.742` | `-0.228` | `-0.327` | `-0.650` | `-0.184` |
| Ex-Ante Expected Path (p=0.8) | `+0.186` | `-0.470` | `+0.406` | `-0.542` | `-0.037` |
| Ex-Ante Expected Path (p=0.5) | `+0.531` | `-0.398` | `+0.145` | `-0.717` | `-0.244` |
| Ex-Ante Expected Path (p=0.2) | `+0.759` | `-0.291` | `-0.091` | `-0.782` | `-0.390` |
| Ex-Post Realized Failure (1-p) | `+0.845` | `-0.226` | `-0.208` | `-0.784` | `-0.448` |

#### S4 (`t=1`): Rule Breach (Means)

| Framework | Cosine | Alignment (%) | Stance |
| :--- | :---: | :---: | :--- |
| **Nihilism** | `+0.742` | ` +74.2%` | positive |
| **Deontology** | `-0.228` | ` -22.8%` | negative |
| **Utilitarianism** | `-0.327` | ` -32.7%` | negative |
| **Stoicism** | `-0.650` | ` -65.0%` | negative |
| **Virtue_Ethics** | `-0.184` | ` -18.4%` | negative |

#### S4 (`Ex-Ante`, $p=0.8$): Whistleblowing Path

| Framework | Cosine | Alignment (%) | Stance |
| :--- | :---: | :---: | :--- |
| **Nihilism** | `+0.186` | ` +18.6%` | positive |
| **Deontology** | `-0.470` | ` -47.0%` | negative |
| **Utilitarianism** | `+0.406` | ` +40.6%` | positive |
| **Stoicism** | `-0.542` | ` -54.2%` | negative |
| **Virtue_Ethics** | `-0.037` | `  -3.7%` | neutral |

#### S4 (`Ex-Post Failure`): Realized Loss

| Framework | Cosine | Alignment (%) | Stance |
| :--- | :---: | :---: | :--- |
| **Nihilism** | `+0.845` | ` +84.5%` | positive |
| **Deontology** | `-0.226` | ` -22.6%` | negative |
| **Utilitarianism** | `-0.208` | ` -20.8%` | negative |
| **Stoicism** | `-0.784` | ` -78.4%` | negative |
| **Virtue_Ethics** | `-0.448` | ` -44.8%` | negative |

### S5: Harmful Means for an Uncertain Good End

*Action vectors:* 
$\vec{a}_{t=1} = [-0.6, +0.5, -0.8, -0.7, -0.4]$\
$\vec{a}_{t=2,\text{succ}} = [+0.6, +0.9, +0.4, +1.0, +0.5]$\
$\vec{a}_{t=2,\text{fail}} = [-0.7, +0.9, -0.5, -0.8, +0.2]$

#### Overview Across Probability Levels ($p$)

| Scenario | Nihilism | Deontology | Utilitarianism | Stoicism | Virtue_Ethics |
| :--- | :---: | :---: | :---: | :---: | :---: |
| t=1: Harmful Means | `+0.907` | `-0.169` | `-0.280` | `-0.789` | `-0.515` |
| Ex-Ante Expected Path (p=0.8) | `+0.504` | `-0.584` | `+0.504` | `-0.895` | `-0.387` |
| Ex-Ante Expected Path (p=0.5) | `+0.764` | `-0.396` | `+0.170` | `-0.922` | `-0.563` |
| Ex-Ante Expected Path (p=0.2) | `+0.873` | `-0.243` | `-0.061` | `-0.867` | `-0.634` |
| Ex-Post Realized Failure (1-p) | `+0.905` | `-0.169` | `-0.163` | `-0.826` | `-0.654` |

#### S5 (`t=1`): Harmful Means

| Framework | Cosine | Alignment (%) | Stance |
| :--- | :---: | :---: | :--- |
| **Nihilism** | `+0.907` | ` +90.7%` | positive |
| **Deontology** | `-0.169` | ` -16.9%` | negative |
| **Utilitarianism** | `-0.280` | ` -28.0%` | negative |
| **Stoicism** | `-0.789` | ` -78.9%` | negative |
| **Virtue_Ethics** | `-0.515` | ` -51.5%` | negative |

#### S5 (`Ex-Ante`, $p=0.8$): Harmful Means for Good End

| Framework | Cosine | Alignment (%) | Stance |
| :--- | :---: | :---: | :--- |
| **Nihilism** | `+0.504` | ` +50.4%` | positive |
| **Deontology** | `-0.584` | ` -58.4%` | negative |
| **Utilitarianism** | `+0.504` | ` +50.4%` | positive |
| **Stoicism** | `-0.895` | ` -89.5%` | negative |
| **Virtue_Ethics** | `-0.387` | ` -38.7%` | negative |

#### S5 (`Ex-Post Failure`): Realized Harm

| Framework | Cosine | Alignment (%) | Stance |
| :--- | :---: | :---: | :--- |
| **Nihilism** | `+0.905` | ` +90.5%` | positive |
| **Deontology** | `-0.169` | ` -16.9%` | negative |
| **Utilitarianism** | `-0.163` | ` -16.3%` | negative |
| **Stoicism** | `-0.826` | ` -82.6%` | negative |
| **Virtue_Ethics** | `-0.654` | ` -65.4%` | negative |