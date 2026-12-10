# Lesson 1. One Price, One Path

**Question.** Why does a price stop at z = 7 when the optimum is v = 13?

**Paper.** Sections 2.1–2.3; Figure 2; Table 1; equations (2.1)–(2.5).
**Read first.** Branch-and-Price book, Section 3.5 (the TCSPP in compact, extended and column-generation form) and Section 6.2, Illustrations 3–7; Ahuja, Magnanti and Orlin (1993), Chapter 16.
**Lab.** `python teaching/labs/lesson01_one_price.py` (53 numbers, under a second).

![Figure 2](../../paper/build/figs/fig01_network_v6.png)

## The problem

Go from node 1 to node 6 on the network of Figure 2. Each arc has a cost and a time; the total time may not exceed 14. Nine paths connect the two nodes (Table 1 of the paper). Three carry the lesson:

- path a = 1-2-5-6: cost 5, time 15, one minute late;
- path b = 1-3-2-5-6: cost 15, time 10, four minutes early;
- path c = 1-3-2-4-6: cost 13, time 13, the best path on time.

So v = 13. Without the time row this is a shortest path problem; the time row makes it hard.

## Three forms, one difference

The paper writes the problem three ways (Section 2.2). The **arc form** (2.2) has a 0-1 variable per arc and one side row for time. The **path form** (2.3) has a column per path. The **time-space form** builds the limit into the network: a node is (i, τ) with τ ≤ 14, and 18 such pairs are reachable. Every path in it meets the limit, and the shortest costs 13 at once.

The three forms differ only in where the time limit sits. Built into the network, it gives 13 but multiplies the states. Kept as a row, it keeps the network small, and the bound falls to 7. The paper keeps the row and closes the gap from it. Ask students to say, for every later state added, two numbers together: how far the bound rose and how many states it cost.

## The first-order bound

Column generation prices paths at arc cost c\_ij + μt\_ij and stops with 0.8 of path a and 0.2 of path b. The mixture takes 14 minutes on average and costs 7. The price of the time row is μ\* = 2, and z = 7. The gap is 6, 46.2% of v.

The dual view makes the stop visible. Dualize the time row:

```latex
L(\mu)=\min_{p}\; c_p+\mu\,(t_p-14),\qquad \mu\ge 0 .
```

L is the lower envelope of nine lines, one per path. At μ = 2 paths a (slope +1) and b (slope −4) tie at 7, and the mixture 0.8 × 1 + 0.2 × (−4) = 0 is the LP solution. No price does better, because a shortest path has the integrality property (Geoffrion 1974): L at its best equals the LP bound.

## The gap in two parts

For the optimal path c, with one minute of room, at any price μ,

```latex
v-L(\mu)=\underbrace{\mu\,s^{*}}_{\text{price of the room left}}+\underbrace{\big[c_c+\mu(t_c-14)\big]-L(\mu)}_{\text{distance from the cheapest path}} .
```

At μ = 2 the two parts are 2 and 4. A low price makes the second part large: the cheap late path wins. A high price makes the first part large: path c's spare minute is paid for. At every price at least one part is positive, and their sum never falls below 6. That is why prices alone cannot close this gap, and it is the question the next lesson answers.

## What the books already did, and what is new

The book and AMO compute z = 7, v = 13 and the subgradient step on this network. They stop at 7 because their bound is a function of the prices alone. New here: the gap split into two named parts, and the three forms set side by side with the cost of each in states.

## Exercises

1. From Table 1, compute L(μ) at μ = 0, 1, 2, 3, 4. Which price is best, and what is z?
2. Mix 0.8 of path a with 0.2 of path b. What are the time and the cost of the mixture?
3. Split the gap at μ = 2 for the optimal path c, by the two-part formula above.

The lab prints all three answers.

## Common misunderstanding

"A better price search would close the gap." No. The subgradient method, the box step and stabilized column generation all reach z faster; none goes above it (Section 2.3). The limit is in the form of the bound, not in the search.
