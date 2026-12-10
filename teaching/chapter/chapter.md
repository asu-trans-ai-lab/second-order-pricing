---
title: Second-Order Pricing on a Constrained Shortest Path
subtitle: Chapter 1 of a teaching series. The constrained shortest path of Ahuja, Magnanti and Orlin (Chapter 16) and the TCSPP of *Branch-and-Price* (Chapters 6 and 7)
date: Version 8.10, December 10, 2026
abstract: |
  Two textbooks teach Lagrangian relaxation on the same six-node network. With the limit 10 of Ahuja, Magnanti and Orlin, the price alone finds the optimum. With the limit 14 of *Branch-and-Price*, it does not: we return to the problem where Chapters 6 and 7 of that book leave it. The Lagrangian dual stops at 7, the optimum is 13, and the branch-and-bound tree takes five nodes to close the gap. We keep the master's price and change one thing in the pricing problem: the residual of the time constraint is charged by its price and also by its square. Because times are integers, a late path is late by at least one unit, so a finite penalty closes the gap at the root node, and the path that attains the bound with zero residual proves itself optimal. The square is a cost on the time used at the end of the path, so the pricing problem stays a label-setting algorithm on (node, time). Every number in the chapter is printed by one script.
---

::: {.acronyms}
| Symbol | Meaning | In the book |
|:--|:--|:--|
| TCSPP | time constrained shortest path problem | TCSPP |
| ISP | integer subproblem (pricing problem) | ISP |
| $z_{IP}$ | optimal value of the integer program, 13 | $z^\star_{ILP}$ |
| $z_{LP}$ | optimal value of the master LP, 7 | $z^\star_{MP}=z^\star_{LDP}$ |
| $\mu$ | price of a time unit over the limit, $\mu\ge0$ | $-\pi_7$ |
| $z_{LR}(\mu)$ | Lagrangian bound at the price $\mu$ | $LR(\pi_7)$ |
| $r$ | residual of the time constraint, $t_p+s-14$ | |
| $s$ | slack of the time constraint, an integer $\ge 0$ | |
| $\rho$ | penalty on the square of the residual | |
| $z_{AU}(\rho,\mu)$ | augmented bound | |
| $\delta$ | least size of a nonzero residual, 1 here | |
| $\rho^*$ | threshold $(z_{IP}-z_{LR}(\mu))/\delta^2$ | |
| $UB$ | value of the incumbent | $UB$ |
:::

# Introduction {-}

Two textbooks teach Lagrangian relaxation on the same small network. A traveler goes from node 1 to node 6 of Figure 1(a); each arc has a cost and a time. Ahuja, Magnanti and Orlin (1993, Chapter 16) allow 10 time units. They use the problem to teach the Lagrangian bounding principle: price the time, solve a shortest path, and the priced cost is a lower bound; when the priced shortest path meets the limit exactly, it is optimal. With 10 units this happens, and the price alone solves the problem. Desrosiers, Lübbecke, Desaulniers and Gauthier (2026) allow 14 units and follow the problem through two chapters of *Branch-and-Price*. In Chapter 6 the master problem of this time constrained shortest path problem is solved by column generation in five iterations (Illustration 6.1), its Lagrangian function is drawn as the lower envelope of nine lines (Illustration 6.4), and the subgradient algorithm climbs toward its top in 80 iterations (Illustration 6.7). All three stop at the same value, $z^\star_{LDP}=z^\star_{MP}=7$. The optimum is 13. Illustration 6.6 records the gap with the incumbent $UB=15$: the relative gap $(UB-LB)/UB$ is 53.3%, and the book says plainly that the Lagrangian dual alone will not close it. Example 7.1 closes it by branch-and-bound, in five nodes.

This chapter starts at that point and changes one thing. The master problem, its rows and its prices stay as they are. In the pricing problem, the residual of the time constraint is charged twice: once by its price, as before, and once by its square. A price adds up over columns, one column at a time; the square of a residual does not, because a path is late or early as a whole. With integer times a late path is at least one unit late, and a finite penalty lifts the bound from 7 to 13 at the root node. The path that attains 13 with zero residual is then optimal, with no branching.

**Where the problem arises.** A time constrained shortest path is the pricing problem of crew pairing and of vehicle routing with time windows (*Branch-and-Price*, Chapter 5). It is also the problem of one train that must run within a time budget, or of one driver within the hours of service. In every case a master problem prices the shared limits, and the pricing problem returns one column at a time. Chapter 2 of this series takes the second-order price to such transportation problems; Chapter 3 takes it to railroad blocking.

We use the network, the numbers and the path names of *Branch-and-Price*: 1256 is the path 1-2-5-6. The paper that this chapter teaches uses four letters for the paths that matter, and we keep them beside the numbers: L = 1256 is one unit late, L$'$ = 1246 is four units late, E = 13256 is four units early, and O = 13246, one unit early, is the optimum. The book prices the time constraint with $\pi_7\le0$; we write $\mu=-\pi_7\ge0$, so the book's $\pi_7=-2$ is our $\mu=2$.

The ideas are not all new, and we say which are. The penalty on the square of a residual is the augmented Lagrangian of Hestenes (1969) and Powell (1969), treated at length by Bertsekas (1982). That a finite penalty closes the gap of a pure integer program is the result of Feizollahi, Ahmed and Sun (2017). What the paper adds is reading this bound at the LP prices of a node of the branch-and-price tree, computing the joint minimization by a dynamic program on the cumulative use of each linking constraint, merging states without losing the bound, and the algorithm that sets the penalty from the incumbent. This chapter teaches the first and the last on the TCSPP; the others appear in More to Know.

Section 1 shows when the price is enough, with the limit 10, and why it stops at 7 with the limit 14. Section 2 squares the residual. Section 3 shows why a finite penalty is enough. Section 4 prices with the square by label setting. Section 5 sets the penalty from the incumbent at a node and compares the result with the book's tree. Good to Know, More to Know and Examples follow, as in *Branch-and-Price*, then a Summary, Reference Notes and Exercises, as in Ahuja, Magnanti and Orlin.

The script `tcspp.py`, beside this chapter, prints every number used here. It needs only the Python standard library and computes with exact fractions.

# Where the Price Stops

The integer program is
$$
z_{IP}=\min\Big\{\sum_{(i,j)\in A}c_{ij}x_{ij}\;:\;\sum_{(i,j)\in A}t_{ij}x_{ij}\le 14,\;\; x \text{ a path from 1 to 6}\Big\}. \tag{1}
$$
The time constraint is the linking constraint; the paths from 1 to 6 are the columns. A path $p$ has cost $c_p$ and time $t_p$. We write its residual against the limit as
$$
r = t_p + s - 14,\qquad s\in\{0,1,2,\dots\}, \tag{2}
$$
where the slack $s$ is an integer because the times are. A path within the limit may keep its spare time as slack and so reach $r=0$; a late path cannot.

![(a) The network of the TCSPP, each arc labeled (cost, time); the thick path is the optimum 13246 (O). (b) The nine paths at their residual $r=t_p-14$ and cost. An early path may keep its spare time as slack and slide right to $r=0$ at the same cost, as 13246 does.](figs/fig01_two_panels.png){width=100%}

Relaxing the time constraint with the price $\mu\ge0$ gives the Lagrangian bound
$$
z_{LR}(\mu)=\min_{p}\; c_p+\mu\,(t_p-14). \tag{3}
$$
With $\mu\ge0$ the best slack in (3) is $s=0$, so an early path is credited for its spare time. This is the book's Lagrangian function, $LR(\pi_7)=\min_p c_p+(14-t_p)\pi_7$, with $\mu=-\pi_7$.

::: {.prop n="1" kind="Property" sub="Lagrangian bounding principle"}
For every $\mu\ge0$, $z_{LR}(\mu)\le z_{IP}$. If a path attains $z_{LR}(\mu)$, meets the limit, and has $\mu\,(t_p-14)=0$, it is optimal.
:::

::: {.proof}
For a path within the limit, $\mu(t_p-14)\le0$, so its cost is at least its priced cost, which is at least $z_{LR}(\mu)$; hence $z_{IP}\ge z_{LR}(\mu)$. A path that attains $z_{LR}(\mu)$ with $\mu(t_p-14)=0$ costs exactly $z_{LR}(\mu)\le z_{IP}$, and it is feasible; so it is optimal.
:::

Property 1 is the bounding principle and the optimality test of Ahuja, Magnanti and Orlin (1993, Chapter 16), written for this problem.

::: {.illustration n="1" sub="The limit 10"}
Take the limit 10 of Ahuja, Magnanti and Orlin. Each path is now the line $c_p+\mu(t_p-10)$. The lower envelope of the nine lines rises from 3 at $\mu=0$ to 15 at $\mu=2$, and it stays at 15 up to $\mu=4.5$. On that range the cheapest priced path is 13256, which takes exactly 10 units. Its residual is 0, so by Property 1 it is optimal, at cost 15. The price alone has solved the problem.

Figure 2 shows why, on one board of times and costs. The LP bound at a limit $T$ is the height at $T$ of the lower convex hull of the nine points $(t_p,c_p)$: the cheapest mixture of paths whose average time is $T$. The integer optimum at $T$ is the cheapest point at or left of $T$. At $T=10$ the hull has a corner, 13256, and the two curves meet: there is no gap. At $T=14$ the limit falls between the corners 13256 (time 10) and 1256 (time 15). The hull gives 7, the mixture $0.8\cdot1256+0.2\cdot13256$, while the best path within 14 is 13246 at 13, above the hull. The rest of the chapter is about this case.
:::

![The LP bound and the integer optimum as the limit moves. Grey dots: the nine paths at their time and cost. Grey dash-dot: the lower convex hull, which is the LP bound $z_{LP}(T)$ at the limit $T$. Rust dashed: the integer optimum $z_{IP}(T)$, the cheapest path within $T$. At the limit 10 of Ahuja, Magnanti and Orlin they meet at 15; at the limit 14 of *Branch-and-Price* the LP bound is 7 and the optimum is 13.](figs/ch_limits.png){width=72%}

::: {.illustration n="2" sub="TCSPP (cont.)"}
Table 1 lists the nine paths of the network in the order of the book's Table 6.2. Each path is a line $c_p+\mu(t_p-14)$ in the price, of slope equal to its residual at $s=0$. Figure 3 draws the nine lines; it is the book's Figure 6.9 seen in a mirror, since $\mu=-\pi_7$.

| Path | Name | Cost $c_p$ | Time $t_p$ | $t_p-14$ | Line $c_p+\mu(t_p-14)$ |
|:--|:--|--:|--:|--:|:--|
| 1246 | L$'$ | 3 | 18 | 4 | $3+4\mu$ |
| 1256 | L | 5 | 15 | 1 | $5+\mu$ |
| 12456 | | 14 | 14 | 0 | $14$ |
| 13246 | O | 13 | 13 | $-1$ | $13-\mu$ |
| 13256 | E | 15 | 10 | $-4$ | $15-4\mu$ |
| 132456 | | 24 | 9 | $-5$ | $24-5\mu$ |
| 1346 | | 16 | 17 | 3 | $16+3\mu$ |
| 13456 | | 27 | 13 | $-1$ | $27-\mu$ |
| 1356 | | 24 | 8 | $-6$ | $24-6\mu$ |

: The nine paths from node 1 to node 6, with the limit 14. The names in the second column are those of the paper.

The lower envelope of the nine lines is the Lagrangian bound. It has four pieces:
$$
z_{LR}(\mu)=\begin{cases} 3+4\mu, & 0\le\mu\le 2/3 \quad(1246),\\ 5+\mu, & 2/3\le\mu\le 2 \quad(1256),\\ 15-4\mu, & 2\le\mu\le 4.5 \quad(13256),\\ 24-6\mu, & \mu\ge 4.5 \quad(1356).\end{cases} \tag{4}
$$
Its top is $z_{LR}(2)=7$, where 1256 and 13256 tie. This is $z_{LP}$. The path 13246 never reaches the envelope: its line $13-\mu$ lies above $5+\mu$ for $\mu<4$ and above $15-4\mu$ for $\mu>2/3$.
:::

![The Lagrangian function of the TCSPP: one line $c_p+\mu(t_p-14)$ per path, named at its right end, and their lower envelope $z_{LR}(\mu)$, grey dash-dot, with breakpoints at $\mu=2/3$, 2 and 4.5. Its top, 7 at $\mu=2$, is far below the optimum 13 (rust dashed) and the book's incumbent 15 (dotted). Mirror image of the book's Figures 6.9 and 6.10, with $\mu=-\pi_7$.](figs/ch_lines.png){width=78%}

```{=html}
<p class="tryit"><button class="set" data-mu="0" data-rho="0">μ = 0, ρ = 0</button> <button class="set" data-mu="2" data-rho="0">μ = 2, ρ = 0</button> Move the price in the explainer at the top of the page and watch which path is cheapest.</p>
```

The master LP finds the same 7 from the other side. Its solution mixes two paths:
$$
0.8\cdot 1256+0.2\cdot 13256:\qquad \text{time } 0.8\cdot15+0.2\cdot10=14,\qquad \text{cost } 0.8\cdot5+0.2\cdot15=7. \tag{5}
$$
These are the values $\lambda_{1256}=0.8$ and $\lambda_{13256}=0.2$ of the book's Table 6.1. On average the mixture meets the limit exactly. No traveler can drive it.

::: {.illustration n="3" sub="TCSPP (cont.)"}
Figure 1(b) puts each path at its residual and its cost. A price $\mu$ is a straight ruler of slope $-\mu$ laid under all nine points; its height at $r=0$ is $z_{LR}(\mu)$, because a point $(r,c_p)$ lies on or above the ruler of height $z$ exactly when $c_p+\mu r\ge z$. Figure 4(a) shows the ruler at $\mu=0$, 1 and 2, as high as the points allow: 3, 6 and 7.

The best ruler rests on 1256 at $r=1$ and on 13256 at $r=-4$. Between them, at $r=-1$, its height is $7+2=9$. The optimum 13246 sits at $r=-1$ with cost 13, four units above the ruler. To touch 13246, a straight ruler would have to pass above 1256 or above 13256. So no price reaches 13: the gap is the distance from the chord through 1256 and 13256 up to 13246.
:::

![The price on the TCSPP. (a) Rulers of slope $-\mu$ at $\mu=0$, 1 and 2, each as high as the points allow; their heights at $r=0$ are 3, 6 and 7. (b) $z_{LR}(\mu)$ again, as the lower envelope of one line per path; its top, $z_{LP}=7$ at $\mu=2$, is the value of the mixture $0.8\cdot1256+0.2\cdot13256$, the open circle in (a).](figs/fig02_price.png){width=100%}

::: {.note n="1" sub="What the price cannot see"}
A price adds up over the columns of a plan, one column at a time. It charges 1256 for one unit late and credits 13256 for four units early, and on the mixture (5) the charge and the credit cancel. The price has no way to know that the plan is a mixture. This is not a defect of column generation or of the subgradient algorithm: the book's three methods agree on 7 because 7 is the best that any price can certify.
:::

# Squaring the Residual

Keep the price and add the square of the residual, with the slack chosen together with the path:
$$
z_{AU}(\rho,\mu)=\min_{p,\;s\in\{0,1,\dots\}}\; c_p+\mu\,r+\rho\,r^2,\qquad r=t_p+s-14. \tag{6}
$$
On a whole path the square charges a unit late in full: 1256 pays $\rho\cdot1^2$, and 1246 pays $\rho\cdot4^2$. An early path chooses its slack: 13246 may keep $r=-1$ and be credited $\mu$, or raise $r$ to 0 and pay nothing; it takes whichever is cheaper.

::: {.prop n="1"}
For every $\rho\ge0$ and $\mu\ge0$, $z_{LR}(\mu)\le z_{AU}(\rho,\mu)\le z_{IP}$. As a function of $\rho$, $z_{AU}(\rho,\mu)$ is nondecreasing and concave.
:::

::: {.proof}
For every path and slack, $\mu r\ge\mu(t_p-14)$ because $\mu\ge0$ and $s\ge0$, and $\rho r^2\ge0$; so every term of (6) is at least $c_p+\mu(t_p-14)\ge z_{LR}(\mu)$. The optimal path with the slack that brings its residual to 0 is one of the choices in (6), and it costs $z_{IP}$; so the minimum is at most $z_{IP}$. Each choice in (6) is a nondecreasing line in $\rho$ with slope $r^2\ge0$, and the minimum of such lines is nondecreasing and concave.
:::

::: {.illustration n="4" sub="TCSPP (cont.)"}
Fix $\mu=2$, the LP price. Table 2 gives each path's least augmented cost (6) for five penalties, with the residual it chooses. At $\rho=0$ the table is the Lagrangian bound: 1256 and 13256 tie at 7. At $\rho=2$, 13256 can no longer afford its credit: four units early cost it $-8+2\cdot16=24$, more than the 0 it pays with slack 4, so it moves to $r=0$ and costs 15. The late path 1256 cannot move; it pays $7+\rho$. The bound rises 9, 11, 13 at $\rho=2$, 4, 6.

| Path | $\rho=0$ | $\rho=2$ | $\rho=4$ | $\rho=6$ | $\rho=8.08$ |
|:--|--:|--:|--:|--:|--:|
| 1246 (L$'$) | 11 [4] | 43 [4] | 75 [4] | 107 [4] | 140.3 [4] |
| 1256 (L) | **7** [1] | **9** [1] | **11** [1] | **13** [1] | 15.08 [1] |
| 12456 | 14 [0] | 14 [0] | 14 [0] | 14 [0] | 14 [0] |
| 13246 (O) | 11 [$-1$] | 13 [0] | 13 [0] | **13** [0] | **13** [0] |
| 13256 (E) | **7** [$-4$] | 15 [0] | 15 [0] | 15 [0] | 15 [0] |
| 132456 | 14 [$-5$] | 24 [0] | 24 [0] | 24 [0] | 24 [0] |
| 1346 | 22 [3] | 40 [3] | 58 [3] | 76 [3] | 94.72 [3] |
| 13456 | 25 [$-1$] | 27 [0] | 27 [0] | 27 [0] | 27 [0] |
| 1356 | 12 [$-6$] | 24 [0] | 24 [0] | 24 [0] | 24 [0] |
| $z_{AU}(\rho,2)$ | 7 | 9 | 11 | 13 | 13 |

: Least augmented cost $c_p+2r+\rho r^2$ of each path at $\mu=2$, with the residual it chooses in brackets. Bold: the minimizers.

Figure 5(a) draws the same thing on the board of Figure 1(b). The straight ruler of Figure 4(a) is bent: flat on the early side, where slack is free, and curving down on the late side by $\rho r^2$. As $\rho$ grows the bent ruler rises, still resting on 1256; at $\rho=6$ it touches 13246 too. Figure 5(b) draws each path as a line in $\rho$ and the bound as their lower envelope.
:::

![The penalty on the TCSPP at $\mu=2$. (a) The ruler of Figure 4(a), bent by $\rho=2$, 4 and 6: flat on the early side, curved down on the late side. Each bent ruler rests on 1256 (L); at $\rho=6$ it also touches 13246 (O), at its slack. (b) Each path as a line in $\rho$, and $z_{AU}(\rho,2)$ in blue; it meets $z_{IP}=13$ at $\rho^*=6$.](figs/fig03_penalty.png){width=100%}

```{=html}
<p class="tryit"><button class="set" data-mu="2" data-rho="2">μ = 2, ρ = 2</button> <button class="set" data-mu="2" data-rho="4">μ = 2, ρ = 4</button> <button class="set" data-mu="2" data-rho="6">μ = 2, ρ = 6</button> Each button sets the explainer above to a column of Table 2.</p>
```

::: {.note n="2" sub="No factor one half"}
Hestenes, Powell and Bertsekas write the penalty as $(\rho/2)r^2$, because it then has derivative $\rho r$ and the multiplier update reads $\mu\leftarrow\mu+\rho r$. We write $\rho r^2$, so that the threshold of Section 3 reads $(z_{IP}-z_{LR}(\mu))/\delta^2$ with no factor 2. With $(\rho/2)r^2$ the threshold of the TCSPP is 12, as in the older labs of the repository.
:::

::: {.note n="3" sub="Mixtures do not pay"}
Charge the square on the mixture (5) instead of on whole paths. The average residual is $0.8\cdot1+0.2\cdot(-4)=0$, so a penalty on the average residual charges nothing, and over mixtures the bound stays at 7 for every $\rho$. Figure 6(a) draws the penalty over the shares of 1256 and 13246 at $\rho=7$: a bowl whose bottom, 8.7, lies at fractional shares, below 13. The square closes the gap only because (6) charges each whole path: 0.8 of 1256 is not a path. The gain is on 0-1 choices, and on 0-1 choices only.
:::

![The penalty on the shares, and the bound in two stages. (a) The penalty over the shares of 1256 (L) and 13246 (O) at $\mu=2$ and $\rho=7$: a bowl; the thick ring is the level 13, and its bottom, 8.7, lies at the fractional shares 0.5 and 0.36. (b) $z_{AU}(\rho,\mu)$ over the price and the penalty: along $\mu$ at $\rho=0$ it climbs to $z_{LP}=7$, where 1256 and 13256 tie; along $\rho$ at $\mu=2$ it climbs to $z_{IP}=13$, where 1256 and 13246 tie, and stays there.](figs/fig04_bowl_landscape.png){width=100%}

# A Finite Penalty Is Enough

Let $\delta$ be the least size of a nonzero residual over all choices of path and slack. With integer times, every residual is an integer, so $\delta\ge1$; in the TCSPP $\delta=1$, the residual of 1256.

::: {.prop n="2"}
Let
$$
\rho^*=\frac{z_{IP}-z_{LR}(\mu)}{\delta^2}. \tag{7}
$$
For every $\rho\ge\rho^*$, $z_{AU}(\rho,\mu)=z_{IP}$. For every $\rho>\rho^*$, every minimizer of (6) has $r=0$, and its path is optimal.
:::

::: {.proof}
The proof takes three steps.

1. *A nonzero residual is at least one step.* A choice with $r\ne0$ has $r^2\ge\delta^2$.
2. *A nonzero residual costs at least $\rho\delta^2$ above the Lagrangian bound.* Every choice has $c_p+\mu r\ge z_{LR}(\mu)$ (proof of Proposition 1), so a choice with $r\ne0$ costs at least $z_{LR}(\mu)+\rho\delta^2$.
3. *At the threshold, a nonzero residual costs at least the optimum.* For $\rho\ge\rho^*$, step 2 gives every choice with $r\ne0$ a cost of at least $z_{LR}(\mu)+\rho^*\delta^2=z_{IP}$.

A choice with $r=0$ is a path within the limit, so it costs at least $z_{IP}$, and the optimal path with its slack costs exactly $z_{IP}$. Hence $z_{AU}(\rho,\mu)=z_{IP}$. For $\rho>\rho^*$ the inequality of step 3 is strict, so no choice with $r\neq0$ attains the minimum.
:::

::: {.illustration n="5" sub="TCSPP (cont.)"}
At the LP price, $z_{LR}(2)=7$, so
$$
\rho^*=\frac{13-7}{1^2}=6.
$$
At $\rho=6$, 1256 costs $7+6\cdot1^2=13$ and ties with 13246, which costs 13 with slack 1 (Table 2). For every $\rho>6$, 13246 is the only minimizer. Its residual is 0, so it meets the limit, and its cost equals the bound: the bound and a feasible path agree, and the path is optimal. Below 6, 1256 costs $7+\rho<13$, so at $\mu=2$ no smaller penalty reaches 13: here the threshold (7) is exact.
:::

The threshold says how much penalty is enough. The next proposition says how much of the gap a smaller penalty closes.

::: {.prop n="3"}
Let $\mu$ be a price with $z_{LR}(\mu)=z_{LP}$, and $0\le\rho\le\rho^*$. Then
$$
z_{AU}(\rho,\mu)-z_{LP}\;\ge\;\frac{\rho}{\rho^*}\,\big(z_{IP}-z_{LP}\big). \tag{8}
$$
:::

::: {.proof}
By Proposition 1, $z_{AU}(\cdot,\mu)$ is concave; it equals $z_{LP}$ at $\rho=0$ and $z_{IP}$ at $\rho=\rho^*$ by Proposition 2. A concave function lies above its chord, and the chord from $(0,z_{LP})$ to $(\rho^*,z_{IP})$ is the right-hand side of (8) plus $z_{LP}$.
:::

On the TCSPP the bound at $\mu=2$ is $7+\rho$ up to $\rho=6$: it lies on the chord, and (8) holds with equality. A third of the threshold closes a third of the gap.

::: {.illustration n="6" sub="TCSPP (cont.)"}
What if the price is not the LP price? The subgradient algorithm of the book's Illustration 6.7 starts at $\pi_7=0$, where $LR(0)=3$. Table 3 gives, for several prices, the threshold (7) and the least penalty at which the bound actually reaches 13; Figure 7 draws both.

| $\mu$ | 0 | 0.5 | 2/3 | 1 | 1.5 | 2 | 2.5 | 3 | 4 |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| $z_{LR}(\mu)$ | 3 | 5 | 17/3 | 6 | 6.5 | 7 | 5 | 3 | $-1$ |
| $\rho^*(\mu)$ | 10 | 8 | 22/3 | 7 | 6.5 | 6 | 8 | 10 | 14 |
| least $\rho$ | 8 | 7.5 | 22/3 | 7 | 6.5 | 6 | 5.5 | 5 | 4 |

: The threshold $\rho^*(\mu)=(13-z_{LR}(\mu))/1^2$ and the least penalty with $z_{AU}(\rho,\mu)=13$.

Two things are read from the table. First, the threshold is least at the LP price. It is $z_{IP}-z_{LR}(\mu)$ over $\delta^2$, and the LP price is where $z_{LR}$ is greatest. Second, the threshold is a guarantee, not always the least penalty. Between $\mu=2/3$ and 2 the Lagrangian bound is set by 1256, one unit late, and the guarantee is exact. Outside that range it is set by a path four or six units from the limit: 1246 below $2/3$, 13256 and then 1356 above 2. Step 1 of the proof assumes that the path in question is only $\delta$ from the limit, so it overstates what these paths need. Early paths such as 13256 escape the square altogether by their slack. At every price in the table the least penalty is set by 1256, which costs $5+\mu+\rho$ and must reach 13: $\rho=8-\mu$.
:::

![The threshold $\rho^*(\mu)$ of Proposition 2 (black, dashed, open squares) and the least penalty at which $z_{AU}(\rho,\mu)$ reaches 13 (blue, filled circles), against the price. They agree for $2/3\le\mu\le2$, where the Lagrangian bound is set by 1256, one unit late. The threshold is least at the LP price $\mu=2$.](figs/ch_threshold.png){width=62%}

```{=html}
<p class="tryit"><button class="set" data-mu="0" data-rho="8">μ = 0, ρ = 8</button> <button class="set" data-mu="4" data-rho="4">μ = 4, ρ = 4</button> Off the LP price: the bound still reaches 13, at the penalty that 1256 sets.</p>
```

# Pricing with the Square

The book's pricing problem for the TCSPP is a shortest path with reduced arc costs $c_{ij}+\mu t_{ij}$ (Chapter 6), or a shortest path with a time resource when the limit is kept in the subproblem (Chapter 5 and its Exercise 5.9). The square $\rho(t_p+s-14)^2$ is not a sum over arcs. But it depends on the path only through one number, the time used at node 6. So we keep that number as the state of a label, exactly as the resource time is kept in a labeling algorithm, and charge the square once, at the end:
$$
z_{AU}(\rho,\mu)=\min_{n}\;\Big[F(n)+g(n)\Big],\qquad g(n)=\min_{s\ge0}\;\mu\,(n+s-14)+\rho\,(n+s-14)^2, \tag{9}
$$
where $F(n)$ is the least cost of a path that reaches node 6 having used time $n$, and $g(n)$ is the terminal cost. $F$ comes from label setting on the pairs (node, time used); $g$ is computed once for each $n$.

::: {.illustration n="7" sub="TCSPP (cont.)"}
Label setting from node 1 creates 21 labels (node, time). At node 6 there are eight, one for each time at which a path arrives:

| Time $n$ at node 6 | 8 | 9 | 10 | 13 | 14 | 15 | 17 | 18 |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| $F(n)$ | 24 | 24 | 15 | 13 | 14 | 5 | 16 | 3 |
| path | 1356 | 132456 | 13256 | 13246 | 12456 | 1256 | 1346 | 1246 |
| $F(n)+g(n)$ at $\mu=2$, $\rho=6$ | 24 | 24 | 15 | **13** | 14 | **13** | 76 | 107 |

: Labels at node 6 and their totals with the terminal cost (9). At time 13 the label of 13456 (cost 27) is dominated by that of 13246.

At $\mu=2$ and $\rho=6$ the terminal cost is 0 for $n\le14$, where the slack brings the residual to 0, and $2(n-14)+6(n-14)^2$ for $n>14$: 8 at $n=15$, 60 at 17, 104 at 18. The least total is 13, at $n=13$ and at $n=15$: the tie of Illustration 5 seen in the labels. Figure 8 draws the labels on the state network.

The usual dominance rule still holds. Because the slack is free, $g(n)$ is nondecreasing in $n$: a later arrival has fewer slacks to choose from. So a label with no more time and no more cost than another at the same node dominates it, and five of the eight labels at node 6 survive, at times 8, 10, 13, 15 and 18.
:::

![The cumulative service state of the TCSPP. (a) The state network: node against the time used so far; every arc moves right by its time, and grey dots are the states reached. 13256 (E), 13246 (O), 1256 (L) and 1246 (L$'$) end at node 6 at times 10, 13, 15 and 18; the dashed line is the limit, 14. (b) At node 6, with $\mu=2$ and $\rho=6$: filled dots are the priced costs $F(n)+\mu(n-14)$, the dark curve is what the slack and the square add to them, and open dots are the sums $F(n)+g(n)$; 13246 and 1256 tie at 13. (c), (d) The final states merged into cells (More to Know): each shaded band is a cell, valued at the least cost in it plus the least terminal charge in it. Two cells give only 7; four cells give 13.](figs/fig05_state_network.png){width=100%}

::: {.note n="4" sub="Nothing changes in the master"}
The square lives in the pricing problem. The master keeps its rows, its columns and its prices, and no row is added for the penalty. Branching rules on arcs or on paths act on the pricing network as before; the label setting simply runs on the network that the node leaves.
:::

# At a Node of the Tree

The threshold (7) needs $z_{IP}$, which is what we are looking for. At a node we use the incumbent instead. Set
$$
\rho=1.01\,\frac{UB-z_{LR}(\mu)}{\delta^2}. \tag{10}
$$
By step 2 of the proof of Proposition 2, every choice with a residual then costs more than $UB$. One minimization (6) ends the node in one of two ways. Either $z_{AU}\ge UB$, and the node is pruned. Or the minimizer has $r=0$ and costs less than $UB$; it is then a feasible path, every other choice costs at least as much, and it is optimal at the node.

The incumbent may come from another branch and lie below the optimum of this node. Then the first case occurs, and the minimizer may have a residual: the bound proves that the node cannot improve on $UB$, and it gives no plan at the node, nor does it need to. Only when $\rho$ is above the node's own threshold (7), with the node's optimum in place of $UB$, is every minimizer a path with zero residual.

::: {.algo title="Algorithm 1: The augmented bound at one node"}
| **algorithm** augmented bound at a node;
| **begin**
|     solve the master LP at the node; let $\mu$ be its price;
|     **if** $z_{LR}(\mu)\ge UB$ **then** prune the node **and stop**;
|     $\rho:=1.01\,(UB-z_{LR}(\mu))/\delta^2$;
|     compute $z_{AU}(\rho,\mu)$ and a minimizer by label setting on (node, time) with the terminal cost (9);
|     **if** $z_{AU}\ge UB$ **then** prune the node
|     **else** make the minimizer, whose residual is 0, the incumbent: it is optimal at the node;
| **end;**
:::

::: {.illustration n="8" sub="TCSPP (cont.)"}
The book's Illustration 6.6 records the incumbent $UB=15$, from the feasible path 13256. At the root, $z_{LR}(2)=7$, so
$$
\rho=1.01\cdot\frac{15-7}{1^2}=8.08.
$$
The last column of Table 2 gives the minimization: 13246 costs 13 with slack 1, and the next choice is 12456 at 14. The bound is 13, its only minimizer has zero residual, and 13 is less than 15: 13246 is optimal, and the root node is closed. The incumbents that the book meets along the way do the same: $UB=14$ (12456, found at node BB1) gives $\rho=7.07$, and $UB=24$ (1356, found by the subgradient algorithm in its second iteration) gives $\rho=17.17$; both give 13 at 13246.

Figure 9 sets this beside the tree of the book's Example 7.1. The tree branches first on $x_{13}+x_{32}$, then on $x_{12}$, and finds 13 at its fourth node, BB3, after five nodes in all. Both arguments rest on the same fact, that a path is a whole. The tree separates 13246 from the mixture of 1256 and 13256 by arcs; the square separates it by time, because 1256 is one whole unit late.

Suppose instead that this were a child node and a sibling had left the incumbent $UB=10$, below the node's optimum 13. Then $\rho=1.01\cdot(10-7)=3.03$, and the bound is $7+3.03=10.03$, attained by 1256, which is late. The node is pruned, correctly: nothing in it costs less than 10. The late minimizer is not a plan, and the pruning does not need one.
:::

![(a) The branch-and-bound tree of the book's Example 7.1 (its Figure 7.16 and Table 7.3): five nodes, the optimum 13 found at BB3. (b) The root node with the augmented bound: the same price $\mu=2$, the penalty $\rho=8.08$ from the incumbent 15, and the bound 13 attained by 13246 with zero residual.](figs/ch_tree.png){width=100%}

```{=html}
<p class="tryit"><button class="set" data-mu="2" data-rho="8.08">μ = 2, ρ = 8.08 from UB = 15</button> The bound is 13 and 13246 is its only minimizer.</p>
```

::: {.note n="5" sub="Why 1.01"}
At the threshold itself a choice with a residual can tie with the optimum, as 1256 ties with 13246 at $\rho=6$. A label-setting algorithm that back-tracks one minimizer may then return the late path, which proves nothing. A penalty just above the node's own threshold leaves only choices with zero residual at the minimum. When the incumbent lies below the node's optimum, the factor does not make the minimizer feasible, and it does not have to: the node is pruned.
:::

# Good to Know

**The slack must be an integer.** With a continuous slack, 13246 can stop at a small negative residual: at $\mu=2$ its best is $r=-1/\rho$, at cost $13-1/\rho$. The bound is then 12.83 at $\rho=6$, 12.92 at 12, 12.96 at 24 and 12.99 at 100, and it never reaches 13. The residuals near 0 are what $\delta$ excludes. In a problem with real data, scale the data to integers or use the least nonzero residual that the data allow.

**The penalty is set once, and the price stays at the LP price.** The method of multipliers of Hestenes, Powell and Bertsekas updates the price after each minimization, $\mu\leftarrow\mu+2\rho r$ in our scaling, and increases $\rho$ along a sequence. Here there is no sequence. The aim is a bound at one node, and Proposition 2 says one minimization at the LP price is enough when $\rho$ is large enough.

**The LP price makes the threshold least.** Illustration 6 shows why the price should not move: $z_{LR}$ is greatest at the LP price, so the guaranteed threshold is least there.

**The square is a cost on a resource.** With one traveler and one constraint, the square is a terminal cost on the time used, and the pricing problem is the book's labeling algorithm with one more line at the end. The dominance rule survives because the slack makes the terminal cost nondecreasing in the resource.

**A large penalty is not a numerical risk in itself.** The penalty multiplies $r^2$, an integer, and is compared with costs. In the TCSPP it is 8.08 against costs up to 27. The difficulty of the method lies elsewhere, in the joint minimization when several subunits share a constraint.

# More to Know

**Several subunits: prices on pairs.** When several subunits share a linking constraint, its residual is the sum of their residuals, and the square of a sum is not a sum of squares. For two subunits,
$$
\rho\,(r_1+r_2)^2=\rho r_1^2+\rho r_2^2+2\rho\,r_1r_2. \tag{11}
$$
The first two terms are charged to each subunit alone, as in Section 4. The cross term $2\rho r_1 r_2$ is a price on the pair: it charges two late subunits more than the sum of their own squares, and it credits a late subunit paired with an early one. This is the second-order price of the paper's title. With 0-1 choices it reads, for two columns $p$ and $p'$ that may both serve a request that must be served once,
$$
\rho\,(x_p+x_{p'}-1)^2=2\rho\,x_px_{p'}-\rho\,(x_p+x_{p'})+\rho, \tag{12}
$$
where the linear terms lower the price of the request and the cross term is paid only when both columns are chosen.

**The joint minimization.** The minimization (6) over several subunits is a quadratic semi-assignment problem. It need not be formed as a matrix. The subunits choose their columns one after another and carry the cumulative use of each linking constraint, as the single traveler carried its time in Section 4. This is a dynamic program on the cumulative service state; the terminal cost is charged once, on the total.

**One subunit at a time does not reach the joint minimum.** A search that changes one subunit at a time, as the alternating direction method of multipliers does (Yao et al. 2019), stops at a plan where every single change costs more. Under a large penalty every single change that breaks the constraint is expensive, so the search stops above the joint minimum; the paper's Example 5 has an optimum that differs from such a stopping point in six subunits at once (Figure 10).

**Merged states.** When the cumulative states are too many, states can be merged into cells. A cell keeps the least cost of the paths that reach it and is charged the least penalty its box of uses allows. Its value is then never above that of any state in it, so the merged minimum is still a lower bound, between $z_{LR}(\mu)$ and $z_{AU}$. This is the state-space relaxation of Christofides, Mingozzi and Toth (1981). Figure 8(c) and (d) show it on the TCSPP: with two cells at node 6 the bound is 7, and with four it is 13. Which constraints are kept exact decides the bound, not how many cells are kept (Figure 11).

![Why the minimization must be joint: the share of 40 random starting plans from which a search that moves a few subunits at a time stops above the joint minimum. (a) The paper's Examples 5 and 4 at $\rho=1.01\rho^*$: 1 to 4 subunits at a time, and groups of subunits in turn. (b) One subunit at a time on classic instances.](figs/fig12_single_and_groups.png){width=100%}

![The paper's Example 5, a four-yard railroad blocking line: the gap closed by the merged bound as the penalty grows. Blue: the exact dynamic program, $z_{AU}$. The merged bounds are drawn in teal, purple and black, each rule with its own line and marker. Keeping the flow constraints exact loses nothing; merging them whole stops far below.](figs/fig15_envelope.png){width=72%}

# Examples

::: {.example n="1" sub="Two travelers"}
Two travelers cross the TCSPP network and share 28 time units. A plan is a pair of paths; its residual is $t_1+t_2+s-28$. With the price $\mu=2$ each traveler's priced cost is at least 7, so the Lagrangian bound of a pair is 14. Three pairs reach it: 1256 with 13256 (cost 20, time 25), 1256 twice (cost 10, time 30) and 13256 twice (cost 30, time 20). At $\rho=4$ the square lifts them. The pair 1256 twice is two units late, and the square costs $4\cdot2^2=16$, so the pair rises to 30; the two early pairs take their slack and pay their cost, 20 and 30. The pairs that use exactly 28 units, 1256 with 13246 and 1246 with 13256, cost 18 and stay at 18, which is the optimum of the pair problem. Figure 12 draws the cumulative state after each traveler.

The cross term of (11) is visible in 1256 twice: each traveler alone is one unit late and would pay $\rho=4$; together they pay $\rho(1+1)^2=16$, of which $2\rho\cdot1\cdot1=8$ is the price on the pair.
:::

![Two travelers sharing 28 time units, $\mu=2$, $\rho=4$. (a) The state after each traveler; every grey line is one traveler's path. (b) At the end: filled dots are the priced costs of the pairs, the dark curve is the terminal cost, and open dots are their sums. The three pairs priced at 14 are lifted to 30, 20 and 30; the pairs that use 28 stay at 18.](figs/fig06_two_travelers.png){width=100%}

::: {.example n="2" sub="Railroad blocking"}
In railroad blocking, the subunits are the shipments of a region, a column is a sequence of blocks for one shipment, and the linking constraints are the capacities of the yards and of the blocks. The paper computes the augmented bound at the LP prices of the root on four benchmark sets and on regions of the 2026 RAS problem-solving competition data. Figure 13 shows, for every instance with a root gap, the share of the LP gap closed at a tenth of the threshold, at half of it and at the threshold; Figure 14 shows the nodes of branch-and-bound with the LP bound and with the augmented bound. The numbers are in Section 6 of the paper and in its experiments package.
:::

![The share of the LP gap closed at the root, at the LP prices, on every instance with a root gap (the paper's Figure 11). Blue: the augmented bound at $0.1\rho^*$ (triangle), $0.5\rho^*$ (square) and $\rho^*$ (filled circle). Black cross: the root of HiGHS after presolve and cuts, where it was run. Right: the LP gap in % of $z_{IP}$.](figs/fig16_takeaway.png){width=100%}

![Nodes of branch-and-bound with the LP bound (open) and with the augmented bound (filled), log scale (the paper's Figure 14).](figs/fig14_nodes.png){width=100%}

# Summary

The price of a linking constraint gives a lower bound, the Lagrangian bound, and a test of optimality: a priced minimizer that is feasible and has a zero priced term is optimal (Property 1). With the limit 10 the test succeeds at $\mu=2$. With the limit 14 the best price gives 7, which is the LP bound, and no price reaches the optimum 13, because the optimum lies above the lower convex hull of the paths' times and costs (Figure 2).

Adding the square of the residual to the priced cost charges each whole path for its own distance from the limit; a mixture escapes the square, a path cannot. With integer times a late path is at least one unit late, so the penalty $(z_{IP}-z_{LR}(\mu))/\delta^2=6$ lifts the bound to 13 (Proposition 2), and a smaller penalty closes at least its share of the gap (Proposition 3). The square depends only on the time used at the end of the path, so pricing stays a label-setting algorithm with one more cost at the end. At a node, the incumbent sets the penalty, and one minimization prunes the node or finds its optimum (Algorithm 1). On the TCSPP the root node closes; the book's branch-and-bound took five nodes.

# Reference Notes

The TCSPP of this chapter is the running example of Desrosiers, Lübbecke, Desaulniers and Gauthier (2026): Illustrations 6.1 to 6.7 for the master problem, the Lagrangian function and the subgradient algorithm, and Example 7.1 for its branch-and-bound tree. The network is that of Ahuja, Magnanti and Orlin (1993, Figure 16.1), there with the limit 10. Labeling algorithms for shortest paths with resource constraints are in Chapter 5 of the book and in Irnich and Desaulniers (2005).

The augmented Lagrangian, with the square of the residual added to the Lagrangian, is due to Hestenes (1969) and Powell (1969); Bertsekas (1982) is the standard account of it and of the method of multipliers. For integer programs, Feizollahi, Ahmed and Sun (2017) prove that a finite penalty closes the duality gap of a pure integer program; Proposition 2 is that result in the form used here, with the threshold read at the LP prices of a node. Guignard (2003) surveys Lagrangean relaxation, including augmented and proximal forms for integer programs.

The cumulative state is the state of resource-constrained labeling, and merging states while keeping a lower bound is the state-space relaxation of Christofides, Mingozzi and Toth (1981). A search that updates one subunit at a time is the alternating direction method of multipliers as used by Yao et al. (2019) for vehicle routing. Stronger lower bounds that let branch-and-bound guarantee optimality in train timetabling are in Zhou and Zhong (2007). When identical vehicles make the selections symmetric, Niu, Zhou and Tian (2018) split the variables so that each vehicle has its own multipliers.

The paper taught by this chapter is *Branch and Second-Order Pricing for Closing the Gap in Transportation Networks* (Version 8.10, December 2026), in the folder `paper/` of the repository.

**References**

Ahuja, R. K., Magnanti, T. L., Orlin, J. B. (1993). *Network Flows: Theory, Algorithms, and Applications*. Prentice Hall.

Bertsekas, D. P. (1982). *Constrained Optimization and Lagrange Multiplier Methods*. Academic Press.

Christofides, N., Mingozzi, A., Toth, P. (1981). State-space relaxation procedures for the computation of bounds to routing problems. *Networks* 11(2), 145–164.

Desrosiers, J., Lübbecke, M., Desaulniers, G., Gauthier, J. B. (2026). *Branch-and-Price*. Springer, Cham, open access.

Feizollahi, M. J., Ahmed, S., Sun, A. (2017). Exact augmented Lagrangian duality for mixed integer linear programming. *Mathematical Programming* 161(1–2), 365–387.

Guignard, M. (2003). Lagrangean relaxation. *TOP* 11(2), 151–228.

Hestenes, M. R. (1969). Multiplier and gradient methods. *Journal of Optimization Theory and Applications* 4(5), 303–320.

Irnich, S., Desaulniers, G. (2005). Shortest path problems with resource constraints. In Desaulniers, G., Desrosiers, J., Solomon, M. M. (eds.), *Column Generation*, Springer, 33–65.

Niu, H., Zhou, X., Tian, X. (2018). Coordinating assignment and routing decisions in transit vehicle schedules: a variable-splitting Lagrangian decomposition approach for solution symmetry breaking. *Transportation Research Part B* 107, 70–101.

Powell, M. J. D. (1969). A method for nonlinear constraints in minimization problems. In Fletcher, R. (ed.), *Optimization*, Academic Press, 283–298.

Yao, Y., Zhu, X., Dong, H., Wu, S., Wu, H., Tong, L. C., Zhou, X. (2019). ADMM-based problem decomposition scheme for vehicle routing problem with time windows. *Transportation Research Part B* 129, 156–174.

Zhou, X., Zhong, M. (2007). Single-track train timetabling with guaranteed optimality: branch-and-bound algorithms with enhanced lower bounds. *Transportation Research Part B* 41(3), 320–341.

# Exercises {-}

::: {.exercise n="1" sub="The Lagrangian function by hand"}
From Table 1, find the breakpoints of $z_{LR}(\mu)$ and check that its greatest value is 7, at $\mu=2$. In the book's sign, at which values of $\pi_7$ are the breakpoints?
:::

::: {.exercise n="2" sub="The bound at a price below the LP price"}
At $\mu=1$, compute $z_{AU}(\rho,1)$ for $\rho=0$, 2, 4 and 7, and the least $\rho$ at which it reaches 13. Compare with $\rho^*(1)$.
:::

::: {.exercise n="3" sub="A continuous slack"}
Let the slack be any real number $s\ge0$. Show that at $\mu=2$ and $\rho\ge6$ the bound is $13-1/\rho$, and that no finite $\rho$ closes the gap. Which step of the proof of Proposition 2 fails?
:::

::: {.exercise n="4" sub="The chord"}
Prove Proposition 3. On the TCSPP at $\mu=2$, why does (8) hold with equality?
:::

::: {.exercise n="5" sub="Dominance with a terminal cost"}
Show that $g(n)$ in (9) is nondecreasing in $n$ for every $\mu\ge0$ and $\rho\ge0$. List the labels at node 6 that are not dominated. What happens to the dominance rule if the slack is fixed at 0?
:::

::: {.exercise n="6" sub="Other incumbents"}
Set $\rho$ by (10) with $UB=14$ and with $UB=24$, and compute $z_{AU}(\rho,2)$. Does either incumbent leave the root node open?
:::

::: {.exercise n="7" sub="The price on a pair"}
In Example 1, compute the augmented cost of the pairs 1256 with 1256, 1256 with 13246, and 1246 with 1256 at $\mu=2$ and $\rho=4$, and split each into the two travelers' own squares and the cross term of (11).
:::

::: {.exercise n="8" sub="Off the LP price"}
At $\mu=4$ the bound reaches 13 at $\rho=4$, while $\rho^*(4)=14$. Which path sets $z_{LR}(4)$, which path sets the least penalty, and why does the threshold overstate it?
:::

::: {.exercise n="9" sub="The limit 10"}
With the limit 10, show that the Lagrangian bound is 15 for every $\mu$ in $[2,4.5]$ and that 13256 is optimal by Property 1. Why does the price suffice with the limit 10 and not with 14? Use Figure 2.
:::

# Solutions {-}

::: {.solution n="1"}
The envelope changes from 1246 to 1256 where $3+4\mu=5+\mu$, at $\mu=2/3$; from 1256 to 13256 where $5+\mu=15-4\mu$, at $\mu=2$; and from 13256 to 1356 where $15-4\mu=24-6\mu$, at $\mu=4.5$. The values are 17/3, 7 and $-3$. The greatest is 7, at $\mu=2$, where the slope changes sign from $+1$ to $-4$. In the book's sign the breakpoints are $\pi_7=-2/3$, $-2$ and $-4.5$, as in its equation (6.42).
:::

::: {.solution n="2"}
At $\mu=1$, 1256 costs $6+\rho$. Every other choice costs more for every $\rho\ge0$: 1246 costs $7+16\rho$; 13246 costs 13 at $r=0$ or $12+\rho$ at $r=-1$; 13256 costs $11+16\rho$ at $r=-4$ and 15 at $r=0$; the rest cost more. So $z_{AU}(\rho,1)=\min\{6+\rho,\,13\}$: 6, 8, 10 and 13 at $\rho=0$, 2, 4 and 7. It reaches 13 at $\rho=7=(13-6)/1^2=\rho^*(1)$: at this price the threshold is exact, because $z_{LR}(1)$ is set by 1256, one unit late.
:::

::: {.solution n="3"}
With a real slack, 13246 chooses $r\in[-1,\infty)$ and minimizes $13+2r+\rho r^2$ at $r=-1/\rho$, which is in range for $\rho\ge1$; its cost is $13-1/\rho$. For $\rho\ge6$, 1256 costs $7+\rho\ge13$, and the other paths cost more, so the bound is $13-1/\rho<13$. Step 1 fails: a residual can be as small as $1/\rho$, so $\delta=0$.
:::

::: {.solution n="4"}
See the proof after Proposition 3. At $\mu=2$, 1256 is the minimizer for every $\rho\le6$, and its cost $7+\rho$ is a line; the bound is that line, so it coincides with the chord.
:::

::: {.solution n="5"}
For $n\le n'$, every residual available at $n'$, namely $n'+s'-14$ with $s'\ge0$, is also available at $n$, with $s=s'+n'-n\ge0$. So the minimum over the larger set, $g(n)$, is at most $g(n')$. The labels at node 6 that are not dominated are at times 8, 10, 13, 15 and 18, with costs 24, 15, 13, 5 and 3. With the slack fixed at 0, $g(n)=\mu(n-14)+\rho(n-14)^2$ decreases in $n$ below $14-\mu/(2\rho)$, so an early label with less cost can be worse in total; labels at different times must then all be kept.
:::

::: {.solution n="6"}
$UB=14$ gives $\rho=1.01\cdot7=7.07$, and $UB=24$ gives $\rho=1.01\cdot17=17.17$. Both are above $\rho^*=6$, so both give $z_{AU}=13$ at 13246 with zero residual, and both close the root node. A worse incumbent asks for a larger penalty, and the penalty is still finite.
:::

::: {.solution n="7"}
1256 with 1256: cost 10, time 30, residual 2; augmented cost $10+2\cdot2+4\cdot4=30$; the own squares are $4\cdot1+4\cdot1=8$ and the cross term is $2\cdot4\cdot1\cdot1=8$. 1256 with 13246: cost 18, time 28, residual 0 with no slack; augmented cost 18. With slack 0 the residuals are $+1$ and $-1$: the own squares are 4 and 4 and the cross term is $-8$; the pair pays nothing for the square. 1246 with 1256: cost 8, time 33, residual 5; augmented cost $8+10+100=118$; own squares $4\cdot16+4\cdot1=68$, cross term $2\cdot4\cdot4\cdot1=32$.
:::

::: {.solution n="8"}
At $\mu=4$, $z_{LR}(4)=15-16=-1$, set by 13256, four units early. The threshold $(13-(-1))/1=14$ assumes that a path that sets the Lagrangian bound may sit one unit from the limit. But 13256 is early and takes its slack, paying 15 at $r=0$ for every $\rho\ge4$. The least penalty is set by 1256, which costs $5+4+\rho$ and reaches 13 at $\rho=4$.
:::

::: {.solution n="9"}
With the limit 10 the lines are $3+8\mu$ (1246), $5+5\mu$ (1256), 15 (13256), $24-2\mu$ (1356) and five others that lie above these on $[2,4.5]$. The envelope is $5+5\mu$ up to $\mu=2$, then 15 up to $\mu=4.5$, where $24-2\mu$ takes over. On $[2,4.5]$ the minimizer is 13256, which uses exactly 10 units, so $\mu(t_p-10)=0$ and Property 1 makes it optimal. In Figure 2 the point of 13256 is a corner of the lower convex hull, and the limit 10 falls on it; the limit 14 falls between two corners, so the cheapest mixture lies below every path within the limit.
:::
