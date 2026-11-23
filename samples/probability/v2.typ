#set page(width: 25.4cm, height: 14.29cm, margin: (x: 1.6cm, top: 1.4cm, bottom: 1.8cm), footer: context {
  set text(size: 11pt, fill: gray)
  grid(columns: (1fr, 1fr, 1fr), align: (left, center, right),
    [Probability and Statistics -- Bocconi University], [28 October 2026],
    [#counter(page).display() / #counter(page).final().first()])
})
#set text(font: "Libertinus Serif", size: 20pt)
#set par(leading: 0.7em)
#show heading.where(level: 1): set text(size: 30pt, fill: rgb("#0b3d91"))
#show heading.where(level: 1): set block(below: 0.9em)
#set list(spacing: 0.9em)
#v(3cm)
= Probability and Statistics
#text(size: 24pt)[Lecture 3: Probability foundations and random variables]
#v(1fr)
Prof. A. Rossi \ Bocconi University

#pagebreak()
= Outline
- Events and the axioms of probability
- Conditional probability and Bayes' theorem
- Random variables and their moments
- Common distributions
- Limit theorems

#pagebreak()
= Sample spaces and events
- The sample space $Omega$ is the set of all possible outcomes.
- An event $A$ is a subset of $Omega$.
- Example: rolling a die gives $Omega = {1, 2, 3, 4, 5, 6}$ and the event "even" is $A = {2, 4, 6}$.

#pagebreak()
= Axioms of probability
A probability $P$ assigns to every event a number such that
$ P(A) >= 0, quad P(Omega) = 1 $
$ P(A union B) = P(A) + P(B) quad "if" A inter B = emptyset $

#pagebreak()
= The complement rule
For any event $A$,
$ P(A^c) = 1 - P(A) $
- Useful when "at least one" is easier to compute as "not none".
- Example: probability of at least one six in four throws is $1 - (5/6)^4 approx 0.52$.

#pagebreak()
= Inclusion-exclusion
For two events that may overlap,
$ P(A union B) = P(A) + P(B) - P(A inter B) $
- Adding $P(A)$ and $P(B)$ counts the overlap twice.
- Subtract it once to correct.

#pagebreak()
= Conditional probability
The probability of $A$ given that $B$ has occurred is
$ P(A | B) = P(A inter B) / P(B), quad P(B) > 0 $
- We restrict attention to the outcomes in $B$.
- Think of $B$ as the new sample space.

#pagebreak()
= Multiplication rule
Rearranging the definition gives
$ P(A inter B) = P(A | B) P(B) = P(B | A) P(A) $
- Extends to chains: $P(A inter B inter C) = P(A) P(B | A) P(C | A inter B)$.

#pagebreak()
= Independence
Two events are independent if knowing one tells us nothing about the other:
$ P(A inter B) = P(A) P(B) $
- Equivalent: $P(A | B) = P(A)$.
- Independent is not the same as disjoint.

#pagebreak()
= Law of total probability
If $B_1, dots, B_n$ partition $Omega$, then
$ P(A) = sum_(i=1)^n P(A | B_i) P(B_i) $
- Split a hard problem into easy cases.

#pagebreak()
= Bayes' theorem
$ P(B_j | A) = (P(A | B_j) P(B_j)) / (sum_(i=1)^n P(A | B_i) P(B_i)) $
- Prior $P(B_j)$, likelihood $P(A | B_j)$, posterior $P(B_j | A)$.
- Reverses the direction of conditioning.

#pagebreak()
= Example: a medical test
- A disease affects 1% of the population.
- The test detects it with probability 0.95 (sensitivity).
- It gives a false alarm with probability 0.05.
- You test positive. How worried should you be?

#pagebreak()
= Example: a medical test, with numbers
$ P(D | +) = (0.95 dot 0.01) / (0.95 dot 0.01 + 0.05 dot 0.99) approx 0.16 $
- Only about 16% of positive results are true cases.

#pagebreak()
= Common mistake: base rate neglect
- People answer "95%" because they remember the sensitivity.
- They forget that the disease is rare.
- Always ask: how many people have it before the test?

#pagebreak()
= Exercise break
Out of 10 000 people, how many test positive and how many of them are ill?
Work in pairs for five minutes, then we compare.

#pagebreak()
= Random variables
A random variable is a function $X: Omega -> RR$.
- Discrete: finitely or countably many values, described by $p(x) = P(X = x)$.
- Continuous: described by a density $f(x)$ with $P(a <= X <= b) = integral_a^b f(x) d x$.

#pagebreak()
= Expectation
$ E[X] = sum_x x p(x) quad "or" quad E[X] = integral_(-oo)^(oo) x f(x) d x $
- Linearity: $E[a X + b Y] = a E[X] + b E[Y]$, always.

#pagebreak()
= Variance
$ "Var"(X) = E[(X - mu)^2] = E[X^2] - (E[X])^2 $
- Measures spread around the mean $mu = E[X]$.
- $"Var"(a X + b) = a^2 "Var"(X)$.

#pagebreak()
= Bernoulli and binomial
$ P(X = k) = binom(n, k) p^k (1 - p)^(n - k), quad k = 0, 1, dots, n $
- Number of successes in $n$ independent trials with success probability $p$.
- $E[X] = n p$ and $"Var"(X) = n p (1 - p)$.

#pagebreak()
= Poisson distribution
$ P(X = k) = (e^(-lambda) lambda^k) / k!, quad k = 0, 1, 2, dots $
- Counts of rare events in a fixed interval.
- $E[X] = "Var"(X) = lambda$.

#pagebreak()
= Continuous distributions: density
- The density is not a probability: it can exceed 1.
- Areas under $f$ are probabilities.
- The cumulative distribution function is $F(x) = P(X <= x)$.

#pagebreak()
= Uniform and exponential
- Uniform on $[a, b]$: $f(x) = 1 / (b - a)$.
- Exponential with rate $lambda$: $f(x) = lambda e^(-lambda x)$ for $x >= 0$.
- Memoryless: $P(X > s + t | X > s) = P(X > t)$.

#pagebreak()
= The normal distribution
$ f(x) = 1 / (sigma sqrt(2 pi)) e^(-(x - mu)^2 / (2 sigma^2)) $
- Bell-shaped, symmetric around $mu$.
- About 95% of the mass lies within two standard deviations.

#pagebreak()
= Standardisation
If $X tilde N(mu, sigma^2)$ then
$ Z = (X - mu) / sigma tilde N(0, 1) $
- Look up $P(Z <= z)$ in the table.

#pagebreak()
= Law of large numbers
For i.i.d. $X_1, X_2, dots$ with mean $mu$,
$ overline(X)_n = 1/n sum_(i=1)^n X_i -> mu quad "as" n -> oo $
- Averages stabilise.

#pagebreak()
= Central limit theorem
$ sqrt(n) (overline(X)_n - mu) / sigma -> N(0, 1) $
- Holds whatever the original distribution, as long as the variance is finite.
- Explains why the normal appears everywhere.

#pagebreak()
= Summary
- Probability rules: complement, inclusion-exclusion, total probability.
- Bayes reverses conditioning.
- Expectation is linear; variance is not.
- Averages become normal for large $n$.

#pagebreak()
= Reading and exercises
- Textbook chapters 2 and 3.
- Exercise sheet 3, problems 1 to 8.
- Next lecture: estimation and confidence intervals.
