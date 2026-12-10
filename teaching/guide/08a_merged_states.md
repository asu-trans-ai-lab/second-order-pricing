# Lesson 8a. Merged States Give a Bound

**Question.** Which rows can be merged without losing the bound?

**Paper.** Sections 5.1–5.3; Example 5; Figure 9; Table 12; equations (5.1)–(5.2); Proposition 4; Lemma M(a).
**Read first.** Branch-and-Price book, Section 5.1 (the ng-relaxation); Christofides, Mingozzi and Toth (1981); Bertsekas (2019) on aggregation.
**Lab.** `python teaching/labs/lesson08a_merged_states.py` (37 numbers, about 6 seconds).

## The joint minimum as sequential decisions

The pairs of K need not be formed. K comes from a few rows, and the square depends on each row only through its total use. So the subunits can choose one after another, carrying only the cumulative use of the linking rows:

- a node (t, n) says the first t subunits have chosen, with cumulative use n; the origin is (0, 0);
- an arc from (t − 1, n) to (t, n + a\_p) means subunit t chooses column p, at cost c\_p;
- a final arc from (N, n) pays Σ\_i g\_i(n\_i), with g\_i(n) = μ\_i(n − b\_i) + (ρ/2)(n − b\_i)² and the best integer slack on a G row.

**Proposition 4.** (a) q\_ρ(μ) is the length of a shortest path from the origin to the sink, by Bellman's forward equation. (b) At stage t the nodes number at most the product, over the rows, of the uses the first t subunits can reach. (c) Split the subunits into groups; let each group compute a menu "use of the rows it shares with other groups → least value"; combine the menus by a shortest path over the shared rows only. The result is still q.

This is the cumulative service state of Mahmoudi and Zhou (2016), carried from one subunit to the next. Figure 9 (Lesson 4) draws it on Example 3.

On Example 5 the exact network has 38,078 states. Grouped by yard it needs 354 states inside the yards plus 1,815 over the shared rows, with the same q.

## Merged states

Split each row's value so the linear part rides on the reduced costs and only a nonnegative part reads the counts:

```latex
g_i(n) = \mu_i (n - b_i) + h_i(n), \qquad h_i \ge 0 \text{ convex}, \qquad \bar c_p = c_p + \mu^\top a_p .
```

A rule κ sends each node to a cell that keeps the least cost of the paths reaching it and the box [ℓ, u] of their uses. Then

```latex
\hat q_\rho(\mu) = \min_{\text{final cells}} \Big[\, \text{cost} + \sum_i \min_{\ell_i \le n \le u_i} h_i(n) \Big] - \mu^\top b .
```

**Lemma M(a).** L(μ) ≤ q̂\_ρ(μ) ≤ q\_ρ(μ) for every rule κ. Every path meets a cell with no larger cost whose box holds its use, and h ≥ 0.

## Table 12: the rows merged, not the count of cells, set the bound

At ρ = 1.01ρ\* on Example 5:

| Merging rule | Cells | Bound (gap closed) | Back-tracked choice |
| --- | --- | --- | --- |
| No merging | 38,078 | 556,000 (100%) | optimal, certificate |
| Value cells, ε up to half the gap | 37,886 | 556,000 (100%) | optimal, certificate |
| Flow rows exact, volume rows in bands of 32 | 34,334 | 556,000 (100%) | optimal, certificate |
| All rows in bands of 4 | 18,761 | 554,346.2 (96.1%) | feasible, 556,000 |
| All rows in bands of 8 | 9,456 | 513,508.2 (0%) | feasible, 556,000 |
| Flow rows merged whole | 37,886 | 529,843.4 (38.4%) | infeasible |

Keeping the 15 flow rows exact (uses −1, 0, 1) keeps the whole bound; merging them loses most of it. Value cells and whole flow rows keep the same number of cells and far different bounds. A 0-1 row, whose one unit costs ρ/2, the whole gap at ρ\*, should stay exact; a row with a wide range of use can be banded.

## The same number of cells, far different bounds

Figure 1 sets the merging rules side by side. In panel (a), Example 5 at ρ = 1.01ρ\*, each point is one rule: the states it builds, as a share of the exact program, against the gap it closes. Cells cut by the cost-to-go and whole flow rows both build 37,886 states; the first keeps the whole bound, the second closes 38.4% of the gap. In panel (b), the generalized assignment instance c0520\_2, each refinement of Algorithm 2 keeps more tasks exact; the merged bound rises step by step and meets the beam-search incumbent, a certificate, with 18 of the 20 tasks exact.

![Figure 1. (a) Example 5: gap closed against states built, for merging by equal width, by cost-to-go and by one row kind. (b) Instance c0520\_2: the merged bound against the tasks kept exact.](../figs/agg_strength.png)

The figure is drawn by `python teaching/figures/fig_agg_strength.py`: panel (a) from the saved outputs of `experiments/agg_ex5.py` and `experiments/agg_ex5_value.py`, panel (b) recomputed with `gap_solve.run("c0520_2")`. The dashboard's tab "Merged states" gives Table 12 and the value cells.

## Least value against average value

Dimitri Bertsekas's reading: Lemma M is the hard aggregation of Bertsekas (2019) with the cell's average replaced by its least value, a state-space relaxation (Christofides, Mingozzi and Toth 1981). In approximate dynamic programming, aggregation approximates the value function; here each cell keeps its least value, so the merged program gives a lower bound. Any rule, a learned one included, keeps the bound valid. The incumbent from a beam search is a heuristic; nothing is claimed for its quality.

**Open lab.** Replace the least value of a cell by the average of its members in `experiments/agg_ex5.py` (function `run`), on bands of 4 and 8, and set the two values side by side. Say which one is a bound and why the other is not.

## Readers' feedback: group by yard

The railroad blocking group asked to group yard clusters by the size of the cross-group state. That is Proposition 4(c): Example 5 grouped by yard has 9 crossing rows and 14 internal ones, and menus of 15, 24 and 4 entries.

## Common misunderstanding

"Fewer cells means a weaker bound." The last two rows of Table 12 have almost the same cells as no merging and lose most of the bound, while bands of 4 halve the cells and keep 96.1%. Which rows are merged decides.
