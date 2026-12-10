# Lesson 2b. Choosing ρ

**Question.** How is ρ picked when v is unknown, and what does a better incumbent buy?

**Paper.** Section 2.5, "At a node"; Lemma 1 (Section 3.6); Lemma 2, (4.5)–(4.6) and Table 11 (Section 4.4); facility location p5 (Section 6.3).
**Read first.** Branch-and-Price book, Section 6.2 (the subgradient algorithm and its step).
**Lab.** `python teaching/labs/lesson02b_choosing_rho.py` (32 numbers).

The threshold ρ\* = 2(v − z) needs v, and at a node v is not known. This lesson teaches the rule the paper uses and the two lemmas that say what any penalty buys. Doubling and the Newton step appear only as Exercises 4a and 4b: they are ways to search for ρ, and Version 6.4 states neither as part of the method.

## The node rule

At a node the incumbent t takes the place of v. The node is pruned at once if L(μ) ≥ t. Otherwise set

```latex
\rho = 2\,\big(t - L(\mu)\big).
```

By Step 2 of Lesson 2, every choice that misses is then worth at least L(μ) + ρ/2 = t. One joint minimum settles the node: either q ≥ t, or q > t − 1 with integer costs, and the node is pruned; or q < t on a choice with r = 0, a feasible plan cheaper than t, which becomes the incumbent and is optimal at the node.

On Example 1, the incumbent t = 14 of path 1-2-4-5-6 gives ρ = 2(14 − 7) = 14, and the joint minimum returns path c at 13 with r = 0. One node, no branching.

The rule needs three things: integer data (Step 1), L(μ) over all columns, and an exact joint minimum, or a lower bound on it for pruning. A minimum found by a heuristic is an upper estimate and cannot prune.

## Lemma 1: the smallest closing penalty

For each choice that misses, with priced cost pc < v, the square closes on it when ρ ≥ 2(v − pc)/‖r‖². So

```latex
\rho_v=\max\;\frac{2\,(v-pc)}{\|r\|^2}\quad\text{over the choices with } r\neq 0,\; pc<v,
```

and ρ\_v ≤ ρ\* because pc ≥ L(μ) and ‖r‖² ≥ 1. On Example 1 the binding choice is path a, pc = 7, ‖r‖² = 1, so ρ\_v = 12 = ρ\*. In blocking the cheapest one-unit miss costs far more than L, and ρ\_v falls to 62% and 17% of ρ\* (Lesson 5).

## Lemma 2: the floor below the threshold

For each choice the augmented value is affine in ρ, so q\_ρ, their minimum, is concave in ρ. A concave function lies on or above its chord from (0, z) to (ρ\*, v), so

```latex
\mathrm{GC}(q_\rho)\;\ge\;\frac{\rho}{\rho^{*}},\qquad G(q_\rho)\le G_0\Big(1-\frac{\rho}{\rho^*}\Big).
```

Example 1 sits on the floor: q = 7 + ρ/2 is the chord itself. At 10% of ρ\* the gap left is 41.5% and the gap closed 10%; at 50%, 23.1% and 50%. The lab checks the floor at 41 penalties.

## What a better incumbent buys

The rule ties ρ to t. A smaller ρ does not make the joint minimum easier; a better incumbent does, because the pool of columns that can matter is those within t − L(μ) of their subunit's least. On facility location p5 (Section 6.3) the incumbent was 1.4% above L, six to fourteen times the relative gaps of p2 and p4, and the run did not finish in 25 minutes. Teach this as the practical lesson: spend effort on t.

## Exercises

4a. Take the incumbent t = 14 and start at ρ = 1, where the joint minimum is path a (pc = 7, ‖r‖² = 1). Take the step ρ = 2(t − pc)/‖r‖² (Lemma 1 with t in place of v) and solve again.
4b. Double from ρ = 1 with no incumbent. At which ρ does the bound first reach 13?

## Open lab (not in the paper)

Natashia Boland's question: the prices are never updated. Run the multiplier update μ ← μ + ρr on Example 1, starting at μ = 2, and report whether the closing penalty falls. The paper lists this as not yet tried (Section 6.3); every bound stays valid under it.
