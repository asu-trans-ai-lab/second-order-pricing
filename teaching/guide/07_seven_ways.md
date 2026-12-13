# Lesson 7. Seven Ways

**Question.** How much of the gap does each of seven ways close?

**Paper.** Sections 4.1–4.3 and 6.1; all six examples; Figures 10–11; Tables 14–15; equation (4.4); Figure 1.
**Read first.** Branch-and-Price book, Sections 6.3–6.4 (dual-optimal inequalities, stabilization), 7.2 (cutting planes), 7.3 (branching).
**Lab.** `python teaching/labs/lesson07_seven_ways.py` (92 numbers, about 30 seconds). It runs `experiments/ablation_seven.py`, `root_solver_six.py` and `branch_gap.py`.

![Figure 11](../../paper/build/figs/fig10_gap_measures_v6.png)

## The seven ways

A planner who meets a gap at the root can close it in seven ways (Section 4.1):

1. **Better prices**, from a subgradient method or stabilized column generation. They reach z at best and close nothing.
2. **A stronger formulation**: build the constraint into the network or write stronger rows. The gap closes before any penalty, but the network or the master grows.
3. **Cuts**, at a solver's root or in the master. Each needs a price and may change the pricing problem.
4. **A stronger relaxation**, Lagrangian decomposition: bounds over convex hulls, and in general does not close the whole gap.
5. **Linearizing the square terms**, the reformulation-linearization technique: the convex hull at its highest level, at a cost that grows fast.
6. **Branching**: split until every leaf is integral or pruned, measured in nodes.
7. **The augmented bound**: at the master's LP prices and over all columns, it closes the whole gap at ρ\_v, with a certificate above ρ\_v, and adds no row to the master.

## One table, one set of measures

Table 14 of the paper sets three of the ways side by side on the six examples, each cell the gap to v after, with the gap closed in parentheses. Examples 1 to 5 are small, 9 to 143 columns, and every way that applies closes their whole gap at the root: they cannot rank the ways. Example 6 separates them. Its three valid inequalities close 59.2% of the gap; Lagrangian decomposition 32.0%; RLT level 1 nothing; plain branching takes 2,387 nodes. The solver's root cuts (HiGHS on the column form) and the augmented bound close all of it, the augmented bound with no new row.

Figure 11(c)–(d) draws the gap left and the gap closed against ρ/ρ\* for every example. Examples 1 and 3 sit on the floor of Lemma 2; blocking and service network design run far above it.

## Where ours stands: the derivation

Figure 10 draws the exact-penalty line and the five places, A to E, where the paper goes further (Section 4.2):

- A: the prices are the master's LP prices, so L(μ) = z and the bound starts at the root bound of branch-and-price;
- B: the joint minimum is a quadratic semi-assignment, solved exactly on the cumulative service state;
- C: a minimizer with r = 0 is optimal, a test to prune or certify at a node;
- D: each miss keeps its own ‖r‖² and priced cost, so the threshold argument gives the smallest penalty ρ\_v, not only a sufficient one;
- E: q is concave in ρ, so below the threshold the gap closed is at least ρ/ρ\*.

That a finite penalty closes the gap of a pure integer program is due to Boland and Eberhard (2015); the elementary threshold argument is taken from Gu et al. (2020) and Wang et al. (2024), not new.

## One branching step

Table 15 takes one step on the examples that keep a gap at the root: the usual split on the most fractional column, against a split on a subunit of interest, one child per column, each child re-priced by its own LP. One step on the subunit leaves no more of the gap than the column split on any example, and far less where the root LP splits one subunit's choice: yard O of Example 4, car flow a→d of Example 5 at double demand. With the augmented bound at 10% of ρ\*, one step closes the whole gap in Examples 3 to 5. Example 6 has nothing to split.

## Place the bound in one node

The branch-price-and-cut reviewer's point: the bound needs an exact joint minimum at every node, and it must not claim to compete with subset-row cuts at scale. Follow one node step by step, as in Figure 1 of the paper and the paragraph "At a node" in Section 2.5: pricing, stabilization, cuts, route enumeration, branching, primal heuristics. Ask students to say, for each step, what is done now, what prices cannot see, and what is added, and to mark which parts are exact (the bound, the certificate) and which are heuristic (the incumbent). The paper replaces none of these steps.

## Exercise

Check the identity (4.4), G(B) = G0[1 − GC(B)], on every example at 10% of ρ\*; the lab prints each.

## Common misunderstanding

"Gap closed of 100% is a bigger result than gap left of 0." They are the same fact. The gap to v before and after are the main measures; the gap closed only changes the denominator.
