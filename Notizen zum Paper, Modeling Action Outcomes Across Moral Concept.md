# Notizen zum Paper, Modeling Action Outcomes Across Moral Conceptions via Generalized Brownian Bridges

MP = H is itself a projection of the all powerful universal space.

## Clarify the scope of the paper

Prefer a smaller scope. What is essential and what can be separated for future work?
Essential is the model covering all the subtleties.

It should be good readable and useful in the end.

Conclusion should be - one can efficiently model Action Outcomes Across Moral Conceptions with our Generalized Brownian Bridge model
and derive useful conclusions which are in particular:
...

- Auf einzelnes Leben, nicht Gruppen.
- Am besten bei dem Paper auf das Modellieren konzentrieren, die meisten Implikationen und Folgerungen können wir im separatem Paper veröffentlichen.



Konkrete Ziele:

- Gegeben eine Philosophie und Aktion bestimme, ob das eine gute oder schlechte ist und quantifiziere.
- Gegeben ein Akteur - bestimme seine Moral Conception basierend auf seinen Aktionen in unterschiedlichen Philosophien.

The goal is to identify the archetype/understand his belief system and predict his behavior.

Are all archetypes perfectly predictable, if not, which are better predictable?

## Moriz

- Philosophische Richtungen anschauen
- Finiter Raum zu Hilbertraum, ändert sich etwas hinsichtlich der Analyse?
- Gütekriterien herausfinden
- Das Verhältnis der Gütekriterien wie Ästethik
- Vergleichstabelle der Gütekriterien
- Wort statt Agent, Individuum oder Actor
- Modellierung untersuchen
- Simulationen erzeugen, praktische Verifizierung
- Kann man zusätzlich interessante Aufschlüsse durch unser Model bekommen?
- What is the relation between actions and intent, are both important, or just actions? Good actions out of bad intent?
- Deterministische Funktion vs Brownsche Brücke, wieso modellieren wir stochastisch, welche philosophische und mathematische Implikationen macht es? Alleine für unsichere Vorhersage und Risikoabschätzung ist es natürlicher das ganze als Abfolge von Zufallsvariablen zu modellieren wenn man sowieso später das ganze als solches betrachtet.
- The real moral state is the expected value of the process variables, not the value of the variable. We need to argument clearly what the advantages are.
- Szenarien untersuchen mit unterschiedlichen Aktionen, einer schlechten, einer guten unter unterschiedlichen Philosophien

## Roman

- Modellierung untersuchen
- Kann man zusätzlich interessante Aufschlüsse durch unser Model bekommen?
- What is the relation between actions and intent, are both important, or just actions? Good actions out of bad intent?
- Deterministische Funktion vs Brownsche Brücke, wieso modellieren wir stochastisch, welche philosophische und mathematische Implikationen macht es? Alleine für unsichere Vorhersage und Risikoabschätzung ist es natürlicher das ganze als Abfolge von Zufallsvariablen zu modellieren wenn man sowieso später das ganze als solches betrachtet.
- The real moral state is the expected value of the process variables, not the value of the variable. We need to argument clearly what the advantages are.

## Grundwerte potenziell

- Aesthetics/Order-chaos (Symmetry, certain structures which we find appealing)
- Health/longevity
- Love/help/healing, prevention of suffering.
- Wrath, judgement. Wish and action to bring something in order.
- Joy
- Power
- Rationality, logical sequences? Part of the aesthetics
- Improvement, action for improvement of other values?
- Spirituality, Search for truth.
- Individuality?
- Consistency, low monitor, high monitor?

TODO: Look at Maslows pyramid and we need to be able to deduct form our values all values of the pyramid.
TODO: Look for advanced psychological value modelling aside from Maslow and we should be able to build all these values from our values.

## Critics on philosophical models


| Dimension                | Secular Daoism (*Daojia*)                                    | Religious Daoism (*Daojiao*)                                    |
| ------------------------ | ------------------------------------------------------------ | --------------------------------------------------------------- |
| **View of the Universe** | A self-generating, impersonal natural order.                 | A cosmos populated by deities, spirits, and immortals.          |
| **Goal of Harmony**      | Psychological peace, adaptability, and ecological balance.   | Spiritual salvation, longevity, and physical immortality.       |
| **Core Practices**       | Mindfulness, simplicity, non-attachment, and *wu wei*.      | Liturgical rituals, prayer, talismans, and internal alchemy.    |
| **Approach to Death**    | Accepted calmly as a natural phase of cosmic transformation. | Actively resisted or transcended through spiritual cultivation. |

Accepted calmly as a natural phase of cosmic transformation ist eine bessere Position als Actively resisted or transcended through spiritual cultivation!

## Improvement needs, Anmerkungen

[RSI Unleashed: AI Rewrites Its Own Weights (WSP)](https://www.youtube.com/watch?v=tRGGAFfL8Hg)
Optimales Handeln ist ähnlich zum RSI Problem in der Hinsicht, dass man versucht das beste Modell anhand von Entscheidungen über die Architektur und der Gewichte über die Zeit zu erreichen.

L2(Ξ, ν) does is a bad variable choice. We need to avoid Ξ variable.
Aber im Paper https://arxiv.org/pdf/2609.01166 wird es ebenfalls verwendet!
Nonparametric inference for density-dependent
McKean–Vlasov diffusions
The present research is devoted to the nonparametric estimation of a densitydependent drift coefficient in a multivariate McKean–Vlasov diffusion from independent observations at a common time, as well as the stationary density.
Under certain assumptions on the (known) potential, we reduce the problem to
the one-dimensional one and construct a sieve maximum-likelihood estimator
based on sparse ReQU neural networks subject to structural and Hölder constraints.

The central question is whether — and at what rates — the densitydependent function Ξ and the induced stationary density 𝜋Ξ can be reconstructed
from this stationary or near-stationary experiment.
Let 𝑝𝑡 denote the Lebesgue density of 𝑋𝑡
. We study the McKean–Vlasov stochastic
differential equation
d𝑋𝑡 = −Ξ(𝑝𝑡(𝑋𝑡))∇𝑉(𝑋𝑡) d𝑡 +
√
2 d𝑊𝑡
, 𝑋0

Emphasize and clarify the meaning of the Markov property in the philosophical sense.
See conversation "Can you elaborate and tell me what Monotone Gamma" in Google AI.

Bayesian filtering Zt = E[Z | Ftζ ] over the full past trajectory is too complicated for us! It is easier and better for us as humans to regard it as a Markov process, even though we use our memory, we preserve our memory.
So in reality we humans DO Bayesian filtering when we make the decisions.

We need a numerical simulation, an example to follow a certain philosophy according to these models #moriz

Understand what D. Optimal stopping under unknown pinning. means, intriguing.

Deduction of philosophical concepts from mathematics:
Phase II: Ikeda–Watanabe dominance
A shorter life can be a more fullfilling and better life.

Very important, show Assumption 1 (Foreseeable Responsibility Boundary). An agent is morally and causally accountable for
the control policy ut and waypoint selections zi that are Ft-measurable
The external forces press your agent downward in primitive conceptions. (Illness, etc.)
But, based on your conception also nothing happens if you have the right conception or it is even an improvement.

Investigate, understand and elaborate on
When a cooperative pattern is vulnerable to unilateral exploitation, π can be socially optimal yet fail to be a Nash equilibrium unless supported by institutional drift or reciprocity constraints.

Separate paper probably:
5.2
Conditional Two-Agent Decisions Without Communication (Blue vs. Red Button)

Kurze und prägnante Beschreibung wie hier https://arxiv.org/pdf/2606.06272
Generative Flow Networks (GFlowNets) are a
framework for sampling structured objects via
stochastic trajectories in a directed graph. In this
work, we establish a theoretical connection between non-acyclic GFlowNets and optimal transport (OT).
Die Beschreibung sollte verständlich sein.

The priority and interrelation of the virtues and vices is oftentimes not exactly defined in the philosophy.
One can only do some assumptions.
What are the axis of Nietzsche, Aesthetical sense, what else? How does it relate to his other aspired qualities?
Mathematics defines the lines cleanly while philosophy has blurry lines which often lead to misconception.
We don't know the proportion, but we know what is good and what is bad. And this is enough mostly. Monotonicity of processes dependent on their space.

## Wissenschaftliche Prinzipien

Gütekriterien für wissenschaftliche Theorie:

- Ist es überprüfbar?
- Ist es praktischer Natur oder Theoretischer Natur?
- Kann es evtl. in der nahen Zukunft in die Praxis umgesetzt werden?
- Hübsche kreative Theorie kann hilfreich sein, aber alleine ohne Anwendung bleibt sie einfach eine wahre Aussage wie 1+1=2 ohne einer Wirkung.
- Stets Ausschau halten wieso man etwas auf die bestimmte Art und Weise modelliert und ob das nicht eleganter geht. Ausserdem schauen, ob bestimmte wichtige Details fehlen, weggelassen wurden. Was passiert, wenn man ein einfacheres Model nimmt, was wenn komplizierteres?
  Beispiel:
  Very well, can you please argument why we chose H = Hcore ⊕ Hperiph, Mt(i) = Mc(oi)re,t ⊕ Mp(ie)riph,t,
  (2) modeling. I am sure there are different ways how we could model incomplete information about the Brownian Bridge of the other person. Usually we as people do some kind of Bayesian filtering, albeit only with the experiences we make with the person or what we hear and know about the person's past.
  I want to understand the trade offs and why a certain model is better analyzable and depicts the truth well.

Explain the decoupling of the main paper and the preliminary results in the appendix to save space in the main paper.

## Clarification for Moriz

- Expected value function differentiation vs differentiation of the random variable. Differentiation of the random variable is more difficult.
- Mathematical work is a logical sequence, like a Markov process, you just check the last state, the last conditions and make the deductions. You never come back to the origin, you can do that, but this is unyielding unrewarding process, you simply trust the mathematics and the previous truths and build on top of it.
- Alpöge principle - the result is important, not the means. It doesn't matter whether it was written by an ape buttler, a human or an AI as long as useful fundamental truths are propagated.
- Mathematic prose is also valid, see [cambridge.org](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/B4E89D5E3B27A944099C5451F83A2C74/S2050508617000051a.pdf/cle-percolations.pdf). Jason Miller is famous for it, University of Cambridge specializing in modern probability theory.
- My principles - research is fun and spiritually fullfilling, but not the main purpose, not essential.
- If interested in reinforcement learning he should check out Prof. Dr. Denis Belomestny [Google Scholar](https://scholar.google.com/citations?user=WFjIBlcAAAAJ&hl=en)

[Google Scholar](https://scholar.google.com/citations?view_op=view_citation&hl=en&user=WFjIBlcAAAAJ&sortby=pubdate&citation_for_view=WFjIBlcAAAAJ:yZoBfgUKqwcC)
https://arxiv.org/pdf/2105.02135
UVIP: Model-Free Approach to Evaluate Reinforcement
Learning Algorithms

## Potential extensions of work

- Can people realize mid-term that their conception is flawed? A sudden conception fall occurs and in their new conception they realize they are somewhere completely in a different position compared to what they thought. Conceptual drifts vs a stable conception, what is better for the well-being? Depends strongly on the stable conception.
- Don't deny the reality. Denying the reality has bad consequences.
- Inescapable biological decay and at the same time spiritual growth results in growth. One needs to put some effort.
- Reibung temporärer Druck nach unten durch externes Druckfeld, aber mit den richtigen Entscheidungen kommst du nach oben.
- Does there exist a positive deceipt? Probably yes. But do not overinterpret and overuse it.
- What should you do if you don't know the right path? Similar to nietzsche or common sense rule a more chaotic movement to stabilize and get a clear powerful direction.
- Einfluss von Elternhaus und Liebe, Sozialleben


We need to transcribe the texts according to their moral value.

The texts are the only information we have.

Philosophical works set the values, while the works to be evaluated are evaluated by those set values.

Amplitude is as important as direction.


### Additional interesting philosophies

American billionaire philosophy
[Атлант расправил плечи](https://www.youtube.com/shorts/lSWomAsoC7I)
