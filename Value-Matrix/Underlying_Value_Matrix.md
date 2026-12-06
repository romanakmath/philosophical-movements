# Overview of all derived values
This document specifies the projection of six derived value categories onto five philosophical frameworks inside a shared 5-dimensional basis space. Each philosophical concept is defined by a base coordinate vector, while each derived value is represented by three context-dependent variant sub-vectors to capture intra-category variance rather than reducing complex concepts to single static points.

The projection is computed from a $5 \times 5$ philosophical basis matrix spanned by the following fundamental axes:

- **Objectivity** ($e_1$)
- **Internal vs. External** ($e_2$)
- **Structure vs. Openness** ($e_3$)
- **Present vs. Teleology** ($e_4$)
- **Impulse vs. Reflexivity** ($e_5$)

---

## Base Matrix & Parameter Vector Definitions

### 1. Philosophical Basis Matrix ($V \in \mathbb{R}^{5 \times 5}$)

Each row defines the base coordinate vector $\mathbf{v}_i$ of a philosophical framework across the five underlying fundamental axes ($e_1$ to $e_5$).

| Philosophical Framework | $e_1$ | $e_2$ | $e_3$ | $e_4$ | $e_5$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Nihilism** | `-1.0` | `0.0` | `-1.0` | `-1.0` | `+1.0` |
| **Deontology** | `+1.0` | `-1.0` | `+1.0` | `-1.0` | `+1.0` |
| **Utilitarianism** | `+1.0` | `+1.0` | `+1.0` | `+1.0` | `+1.0` |
| **Stoicism** | `+1.0` | `-1.0` | `+1.0` | `0.0` | `+1.0` |
| **Virtue_Ethics** | `+1.0` | `-1.0` | `0.0` | `+1.0` | `+1.0` |

---

### 2. Derived Value Parameter Vectors (`variants`)

Each derived value category is represented by three variant sub-vectors ($\mathbf{w}_1, \mathbf{w}_2, \mathbf{w}_3$) in the same 5D basis space spanned by $\mathbf{e}_1, \dots, \mathbf{e}_5$, capturing context-dependent manifestations across different instantiations:

| Derived Value Category | Variant | $e_1$ | $e_2$ | $e_3$ | $e_4$ | $e_5$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Aesthetics_Classical** | Variant 1 ($\mathbf{w}_1$) | `+0.8` | `0.0` | `+0.9` | `+0.2` | `+0.4` |
| | Variant 2 ($\mathbf{w}_2$) | `+0.6` | `-0.4` | `+0.7` | `-0.3` | `+0.6` |
| | Variant 3 ($\mathbf{w}_3$) | `+0.5` | `-0.6` | `+0.4` | `+0.5` | `+0.7` |
| **Aesthetics_Dionysian** | Variant 1 ($\mathbf{w}_1$) | `-0.8` | `-0.3` | `-0.9` | `-0.8` | `-0.9` |
| | Variant 2 ($\mathbf{w}_2$) | `-0.9` | `+0.2` | `-0.8` | `-0.6` | `-0.7` |
| | Variant 3 ($\mathbf{w}_3$) | `-0.6` | `-0.5` | `-0.7` | `-0.9` | `-0.5` |
| **Care_Prosociality** | Variant 1 ($\mathbf{w}_1$) | `+0.4` | `+0.8` | `+0.2` | `+0.6` | `+0.3` |
| | Variant 2 ($\mathbf{w}_2$) | `+0.7` | `+0.2` | `+0.7` | `-0.2` | `+0.4` |
| | Variant 3 ($\mathbf{w}_3$) | `+0.5` | `-0.3` | `+0.1` | `+0.7` | `+0.6` |
| **Social_Adaptation** | Variant 1 ($\mathbf{w}_1$) | `0.0` | `+1.0` | `+0.2` | `+0.3` | `+0.8` |
| | Variant 2 ($\mathbf{w}_2$) | `-0.2` | `+0.9` | `-0.2` | `+0.5` | `+0.6` |
| | Variant 3 ($\mathbf{w}_3$) | `+0.2` | `+0.8` | `+0.5` | `+0.4` | `+0.7` |
| **Retributive_Sanction** | Variant 1 ($\mathbf{w}_1$) | `+0.7` | `+0.6` | `+0.8` | `-0.2` | `-0.6` |
| | Variant 2 ($\mathbf{w}_2$) | `-0.4` | `+0.5` | `-0.5` | `-0.6` | `-0.8` |
| | Variant 3 ($\mathbf{w}_3$) | `+0.6` | `+0.8` | `+0.7` | `+0.8` | `+0.4` |
| **Self_Preservation** | Variant 1 ($\mathbf{w}_1$) | `+0.3` | `+0.4` | `+0.6` | `+0.9` | `+0.5` |
| | Variant 2 ($\mathbf{w}_2$) | `+0.4` | `-0.5` | `+0.5` | `+0.7` | `+0.8` |
| | Variant 3 ($\mathbf{w}_3$) | `+0.2` | `+0.6` | `+0.4` | `+0.8` | `+0.2` |

---

## Projection Metrics Overview per Philosophical Framework

All metrics below are computed between the **mean-centered** philosophical basis vectors $\mathbf{v}_i^{(c)}$ and the **uncentered** variant vectors $\mathbf{w}_m$ (see *Calculation Methodology* for exact formulas; scalar metrics are rounded to 3 decimal places, percentages to 1 decimal place):

**Metric Definitions:**
* **Mean Cosine Similarity (`Mean`):** Arithmetic mean of cosine similarities between the mean-centered philosophical vector $\mathbf{v}_{c,i}$ and the three variant vectors $\mathbf{w}_j$.
* **Peak Signed Cosine Similarity (`SignedMax`):** Cosine similarity value with the largest absolute magnitude across the three variants.
* **Intra-Category Cosine Span (`Span`):** Spread ($\max - \min$) of cosine similarities across the three variants.
* **Mean Euclidean Distance (`MeanDist`):** Average $\ell_2$ distance in 5D space between $\mathbf{v}_i^{(c)}$ and $\mathbf{w}_m$.
* **Directional Alignment (`Alignment (%)`):** Percentage representation of `Mean` ($\text{Mean} \times 100$).
* **Positive Profile Share (`Positive Profile Share (%)`):** Relative weight of positively aligned derived values ($\max(0, \text{Mean})$) normalized to $100\%$ per concept.

---

### Table 3.1: Nihilism — Derived Value Alignment Profile

| Derived Value | Mean Cosine Similarity | Peak Signed Cosine (`SignedMax`) | Intra-Category Span | Mean Euclidean Distance | Directional Alignment (%) | Positive Profile Share (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Aesthetics_Classical** | `-0.746` | `-0.895` | `0.270` | `3.410` | `-74.6%` | `0.0%` |
| **Aesthetics_Dionysian** | `+0.808` | `+0.889` | `0.135` | `1.445` | `+80.8%` | `100.0%` |
| **Care_Prosociality** | `-0.603` | `-0.691` | `0.248` | `3.177` | `-60.3%` | `0.0%` |
| **Social_Adaptation** | `-0.089` | `-0.367` | `0.525` | `2.791` | `-8.9%` | `0.0%` |
| **Retributive_Sanction** | `-0.174` | `+0.697` | `1.368` | `2.890` | `-17.4%` | `0.0%` |
| **Self_Preservation** | `-0.638` | `-0.703` | `0.160` | `3.325` | `-63.8%` | `0.0%` |

---

### Table 3.2: Deontology — Derived Value Alignment Profile

| Derived Value | Mean Cosine Similarity | Peak Signed Cosine (`SignedMax`) | Intra-Category Span | Mean Euclidean Distance | Directional Alignment (%) | Positive Profile Share (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Aesthetics_Classical** | `+0.426` | `+0.724` | `0.546` | `1.375` | `+42.6%` | `89.7%` |
| **Aesthetics_Dionysian** | `+0.049` | `+0.268` | `0.440` | `2.032` | `+4.9%` | `10.3%` |
| **Care_Prosociality** | `-0.057` | `+0.515` | `1.029` | `1.774` | `-5.7%` | `0.0%` |
| **Social_Adaptation** | `-0.485` | `-0.738` | `0.448` | `2.272` | `-48.5%` | `0.0%` |
| **Retributive_Sanction** | `-0.024` | `+0.318` | `0.617` | `1.965` | `-2.4%` | `0.0%` |
| **Self_Preservation** | `-0.297` | `-0.550` | `0.583` | `2.094` | `-29.7%` | `0.0%` |

---

### Table 3.3: Utilitarianism — Derived Value Alignment Profile

| Derived Value | Mean Cosine Similarity | Peak Signed Cosine (`SignedMax`) | Intra-Category Span | Mean Euclidean Distance | Directional Alignment (%) | Positive Profile Share (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Aesthetics_Classical** | `+0.132` | `+0.442` | `0.531` | `2.078` | `+13.2%` | `5.3%` |
| **Aesthetics_Dionysian** | `-0.625` | `-0.824` | `0.418` | `3.100` | `-62.5%` | `0.0%` |
| **Care_Prosociality** | `+0.529` | `+0.944` | `0.680` | `1.516` | `+52.9%` | `21.3%` |
| **Social_Adaptation** | `+0.742` | `+0.810` | `0.127` | `1.252` | `+74.2%` | `29.9%` |
| **Retributive_Sanction** | `+0.437` | `+0.914` | `1.064` | `1.602` | `+43.7%` | `17.6%` |
| **Self_Preservation** | `+0.644` | `+0.944` | `0.759` | `1.369` | `+64.4%` | `25.9%` |

---

### Table 3.4: Stoicism — Derived Value Alignment Profile

| Derived Value | Mean Cosine Similarity | Peak Signed Cosine (`SignedMax`) | Intra-Category Span | Mean Euclidean Distance | Directional Alignment (%) | Positive Profile Share (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Aesthetics_Classical** | `+0.734` | `+0.794` | `0.100` | `0.841` | `+73.4%` | `58.4%` |
| **Aesthetics_Dionysian** | `-0.450` | `-0.669` | `0.408` | `2.164` | `-45.0%` | `0.0%` |
| **Care_Prosociality** | `+0.267` | `+0.560` | `0.747` | `1.223` | `+26.7%` | `21.3%` |
| **Social_Adaptation** | `-0.371` | `-0.644` | `0.559` | `1.832` | `-37.1%` | `0.0%` |
| **Retributive_Sanction** | `-0.064` | `-0.629` | `0.939` | `1.698` | `-6.4%` | `0.0%` |
| **Self_Preservation** | `+0.255` | `+0.606` | `0.644` | `1.331` | `+25.5%` | `20.3%` |

---

### Table 3.5: Virtue Ethics — Derived Value Alignment Profile

| Derived Value | Mean Cosine Similarity | Peak Signed Cosine (`SignedMax`) | Intra-Category Span | Mean Euclidean Distance | Directional Alignment (%) | Positive Profile Share (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Aesthetics_Classical** | `+0.199` | `+0.565` | `0.629` | `1.580` | `+19.9%` | `25.7%` |
| **Aesthetics_Dionysian** | `-0.312` | `-0.383` | `0.125` | `2.332` | `-31.2%` | `0.0%` |
| **Care_Prosociality** | `+0.215` | `+0.732` | `0.956` | `1.460` | `+21.5%` | `27.8%` |
| **Social_Adaptation** | `-0.123` | `-0.220` | `0.195` | `1.923` | `-12.3%` | `0.0%` |
| **Retributive_Sanction** | `-0.236` | `-0.515` | `0.658` | `2.093` | `-23.6%` | `0.0%` |
| **Self_Preservation** | `+0.375` | `+0.554` | `0.304` | `1.412` | `+37.5%` | `48.5%` |

---

## Calculation:

### 1. Column-Wise Centering of the Basis Matrix ($V_c$)

Starting from base matrix $V$ with $N = 5$ philosophical concepts and $d = 5$ axes, we compute the mean per axis $j$ across all concepts and subtract it:

$$\bar{v}_{\cdot, j} = \frac{1}{N} \sum_{i=1}^{N} v_{i,j}$$

$$v_{i,j}^{(c)} = v_{i,j} - \bar{v}_{\cdot, j}$$

Centering $V$ into $V_c$ removes uniform baseline offsets across frameworks (such as $e_5 = +1.0$ in the static basis) and shifts the center of mass of the philosophical frameworks to the origin $\mathbf{0}$. The variant vectors $\mathbf{w}_m$ remain uncentered so that their absolute directional orientation in the 5D axis space is preserved.

### 2. Dot Product Between Centered Concepts and Variants

For each concept vector $\vec{v}_i^{(c)}$ and each variant weight vector $\vec{w}_m$ of a derived value, we compute the dot product:

$$\vec{v}_i^{(c)} \cdot \vec{w}_m = \sum_{k=1}^{d} v_{i,k}^{(c)} \, w_{m,k}$$

This measures the raw directional alignment for each concept (`concept i`, `variant m`) pair before normalizing by vector length.

### 3. Euclidean ($\ell_2$) Norms

To normalize the dot product into cosine similarity, we compute the Euclidean ($\ell_2$) norm for each centered concept vector $\vec{v}_i^{(c)}$ and each variant vector $\vec{w}_m$:

$$\Vert{}\vec{x}\Vert{}_2 = \sqrt{\sum_{k=1}^{d} x_k^2}$$

This captures the magnitude of each vector in the 5D space so directional alignment is not confounded by vector length.

### 4. Cosine Similarity per Variant (`cos_m`)

We divide the dot product by the product of both Euclidean norms:

$$\text{sim}_{\cos}\!\left(\vec{v}_i^{(c)}, \vec{w}_m\right) = \frac{\vec{v}_i^{(c)} \cdot \vec{w}_m}{\Vert{}\vec{v}_i^{(c)}\Vert{}_2 \, \Vert{}\vec{w}_m\Vert{}_2} \in [-1, +1]$$

This produces a length-invariant directional score $s_{i,m}$ for each concept $i$ and variant $m$ (`+1.0` = aligned, `0.0` = orthogonal, `-1.0` = opposite).

### 5. Euclidean Distance per Variant (`dist_m`)

In parallel, we compute the straight-line Euclidean distance in 5D space between centered concept $\vec{v}_i^{(c)}$ and variant $\vec{w}_m$:

$$d_2\!\left(\vec{v}_i^{(c)}, \vec{w}_m\right) = \left\Vert{}\vec{v}_i^{(c)} - \vec{w}_m\right\Vert{}_2 = \sqrt{\sum_{k=1}^{d} \left(v_{i,k}^{(c)} - w_{m,k}\right)^2}$$

This preserves magnitude and positional differences in 5D space, complementing angular cosine similarity.

### 6. Aggregation Across $K$ Variants ($K = 3$)

For each concept $i$ and derived value, we condense the $K$ variant cosine scores $s_{i,1}, \dots, s_{i,K}$ and distances $d_{i,1}, \dots, d_{i,K}$ into four summary metrics:

**Mean:**

$$\bar{s}_i = \frac{1}{K} \sum_{m=1}^{K} s_{i,m}$$

Captures the average directional tendency across all variants.

**SignedMax:**

$$s_{i,\max} = s_{i,\, m^*}, \quad \text{where } m^* = \arg\max_{m \in \{1,\dots,K\}} \left\vert{}s_{i,m}\right\vert{}$$

Selects a variant with the largest absolute magnitude and preserves its sign, highlighting positive or negative alignment.

**Span:**

$$\text{Span}_i = \max_{m \in \{1,\dots,K\}} s_{i,m} - \min_{m \in \{1,\dots,K\}} s_{i,m}$$

Measures the spread across variants, indicating sensitivity to how a derived value is instantiated.

**MeanDist:**

$$\overline{d}_i = \frac{1}{K} \sum_{m=1}^{K} d_2\!\left(\vec{v}_i^{(c)}, \vec{w}_m\right)$$

Gives the average 5D Euclidean distance across all variants.

### 7. Percentage Conversions per Concept

From the aggregated Mean values $\bar{s}_i$ across all $M = 6$ derived values for a given concept, we compute two percentage views:

**Alignment (%):**

$$\text{Alignment}_i = 100\% \cdot \bar{s}_i \in [-100\%, +100\%]$$

Expresses the mean cosine similarity directly on a percentage scale.

**Positive Profile Share (%):**

$$\bar{s}_i^+ = \max(0, \bar{s}_i), \qquad P_i = \frac{\bar{s}_i^+}{\sum_{r=1}^{M} \bar{s}_r^+} \cdot 100\%$$

Normalizes only non-negative mean affinities to `100%` (or `0%` if all are non-positive) to show how a concept's positive value weight is distributed across derived values.


## Notes
**Role of the *Impulse vs. Reflexivity* Axis ($e_5$):** In the static philosophical basis matrix $V$, every ideal-typical framework is initialized at $e_5 = +1.0$ (deliberative/reflective). After column-wise centering, $v_{i,5}^{(c)} = 0.0$ for all $i$, meaning $e_5$ contributes zero weight to the static cosine dot products ($\mathbf{v}_i^{(c)} \cdot \mathbf{w}_m$) while still contributing squared offsets $(0 - w_{m,5})^2$ to `MeanDist`. In dynamic simulations, $e_5$ remains essential for modeling edge cases and an actor's gradual development of reflexivity over time.