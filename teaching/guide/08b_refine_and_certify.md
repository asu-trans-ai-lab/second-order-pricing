# Lesson 8b. Refine and Certify

**Question.** Where must a merge be refined, and when does a node close?

**Paper.** Section 5.2, Lemma M(b)–(c) and Algorithm 2; Section 6.3; Table 18.
**Read first.** Righini and Salani (2008), decremental state-space relaxation; Tsitsiklis and Van Roy (1996); Branch-and-Price book, Section 7.5 (arc-flow fixing, p. 493; column enumeration of Baldacci et al. 2008, pp. 499–500).
**Lab.** `python teaching/labs/lesson08b_refine_and_certify.py` (37 numbers, about 6 seconds). It codes Exercises 10 and 11 in full and runs `experiments/gap_solve.py` on two OR-Library instances.

This is where the most likely misunderstanding of Algorithm 2 sits. The two exercises of this lesson come from the external review of Version 5, which reproduced the method independently.

## Lemma M(b)–(c): what a merge understates

Back-track the choice x̂ from the least final cell. Its value U satisfies q̂ ≤ q ≤ U, and

```latex
U-\hat q_\rho(\mu)=\sum_i \Delta_i,\qquad \Delta_i = h_i(\hat n_i)-\min_{\ell_i\le n\le u_i} h_i(n)\;\le\;\lambda_i\,w_i ,
```

where n̂\_i is x̂'s use of row i, w\_i the cell's width on row i and λ\_i the largest step of h\_i inside it. Δ\_i is what the cell understates on row i. (c) If x̂ is feasible and costs q̂, it is optimal.

## Algorithm 2: merge and refine

1. Solve the root LP for L and μ.
2. Run a beam search with every row exact; its best feasible choice is the incumbent t.
3. Set ρ = 2(t − L). Then q = v, and if t > v the minimizer is an optimal choice.
4. Start with every row merged. Compute q̂, back-track x̂ and U, and make exact the rows with Δ\_i > 0. Repeat until the bound meets a feasible cost: q̂ ≥ t proves t optimal, and q̂ = U < t makes x̂ optimal. Drop a cell whose cost plus a lower bound on its completion exceeds t.

Two rules in Step 4 are easy to get wrong, and the exercises show each.

## Exercise 10: refine where the merge understates, not where the plan misses

Example 1 with μ = 2, t = 15, ρ = 16, the time row merged into one cell holding uses 10 to 15. Paths a (use 15) and b (use 10) tie at priced cost 7, and the back-track returns b. The time row's penalty beyond its price is h(n) = 2(14 − n) for n ≤ 14 and h(15) = 8.

- **The old stop test:** b is feasible, so stop and report 15. Wrong: v = 13.
- **Lemma M:** q̂ = 7, since the cell holds use 14, where h = 0. U = 15. Δ = h(10) − 0 = 8 > 0, so the time row is made exact; the bound becomes 13 on path c, with r = 0, a certificate.

The readers' feedback of 8 December asked to add the square row by row, by complementary slackness. On a slack inequality row with a positive price, h\_i = μ\_i × slack, so Δ\_i > 0 is the complementary-slackness miss: here Δ = 8 = 2 × 4.

On equality rows with right side 1, as in generalized assignment, h\_i is zero at one use only, so "the row is not met exactly once" and "Δ\_i > 0" are the same test. That is why `gap_solve.py` and `cfl/cfl_solve.py`, which refine the rows not met once, follow Version 6.4. Inequality rows are where the two rules differ; the lab's function `merged_bound` codes the inequality-row case.

## Exercise 11: a forcing row missed part way prunes nothing

μ = 0, L = 5, t = 6, ρ = 2. A car flow's route uses two blocks not yet built and costs 5; a later yard builds both at cost 0. Charging both interim misses gives 5 + 2 × ρ/2 = 7 > 6 and prunes a completion of cost 5. The right completion bound is the least h over the final uses the later columns can still reach, 0 here, so the bound stays 5. On every exact row other than equality rows with right side 1, the bound reads h at the lowest reachable final use, so a row missed part way prunes nothing while a later column can still meet it.

## The pool rule, and route enumeration within the gap

Never generate a column whose reduced cost exceeds its subunit's least by more than t − L: a choice that uses it is worth more than t, so it can neither prune nor improve. Baldacci, Christofides and Mingozzi (2008) use the same argument to enumerate routes. To a branch-and-price reader, Algorithm 2 is route enumeration with a gap bound whose final set-partitioning program is replaced by the merged dynamic program. The lab lists the pool of Example 1 at t = 14 and t = 13.

## Table 18: generalized assignment without a solver

After the root LP no solver is called; the beam keeps B = 300 cells; cells are counted, not seconds. On c515-1 (5 machines, 15 tasks) L = 260, the beam finds 261, and six rounds prove 261 with a certificate, tracking 12 of 15 rows, at most 102 cells in a round. On c520-2 four rounds prove 269. In class use these two; c525-1 takes several minutes. The generalized assignment instances are solved as minimization; OR-Library lists their optima for maximization.

**Where it stops.** Rows met once merge little: at the end most rows are tracked, since one unit on such a row is worth the whole gap at ρ\*. The incumbent sets the size (facility location p5, Lesson 2b).

## Exercises

10. The nine-path tie above. What did the old stop test report, and what does Δ say?
11. The forcing row above. Should the route be pruned part way?
