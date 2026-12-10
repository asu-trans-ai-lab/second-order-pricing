---
title: Second-Order Pricing on Railroad Blocking
subtitle: Chapter 3 of a teaching series. Yards that form blocks, car flows that use them, and the RAS 2026 competition data
date: Version 8.10, December 10, 2026
abstract: |
  A railroad blocking plan says which blocks each yard builds and which sequence of blocks each car flow rides. Yards and car flows are different subunits; they meet in forcing rows, a flow may use a block only if its yard builds it. This chapter follows one small example the whole way, three yards and nine paths from Barnhart, Jin and Vance (2000), the way Chapter 1 followed one constrained shortest path. With one forcing row per flow and block, the LP prices make every path tie and the LP bound is the optimum, 17. With the rows summed over flows, as large models must write them, a quarter-built block carries a whole flow, and the LP stops at 10. The square of the residual charges each plan that leans on an unbuilt block; the bound climbs from 10 to 17 and certifies the best plan from a penalty of 6, below its threshold 7. A dynamic program over the seven subunits finds it. The chapter then moves to a four-yard line of the RAS 2026 competition data, where two flows on one segment compete, asks which constraints must stay exact, and ends with the regions of the RAS network up to the national instance.
---

::: {.acronyms}
| Symbol | Meaning |
|:--|:--|
| $k$, $d^k$ | a car flow, and its number of cars |
| $p$ | a block sequence of a car flow (its column) |
| $a$, $i(a)$ | a block, and the yard that forms it |
| $S$ | a set of outbound blocks of a yard (its column) |
| $B(i)$ | the most outbound blocks yard $i$ can form |
| $VC(i)$ | the most cars yard $i$ can reclassify |
| $m_a$ | the minimum volume of block $a$ |
| $\tau_{ip}$ | 1 if sequence $p$ changes blocks at yard $i$ |
:::

# Introduction {-}

Cars bound for many destinations arrive at a classification yard. The yard sorts them into blocks, groups of cars that travel together to the block's destination, where they may be sorted again. A blocking plan decides which blocks each yard builds and which sequence of blocks each car flow rides. Yards have a limited number of sorting tracks, so each can build only a few blocks, and a block is worth building only if enough cars ride it.

Blocking plans were built by Bodin et al. (1980) and Van Dyke (1986), bounded by Lagrangian relaxation (Keaton 1989, 1992), solved by branch-and-price (Newton, Barnhart and Vance 1998) and by a Lagrangian heuristic with subgradient optimization (Barnhart, Jin and Vance 2000, BJV), and, at real scale, by very large neighborhood search (Ahuja, Jha and Liu 2007). The INFORMS Railway Applications Section released the network and traffic of its 2026 problem-solving competition (Li and Zhou 2026); this chapter uses it.

What makes blocking a natural home for the second-order price is that two kinds of subunits meet. A yard chooses a set of blocks; a car flow chooses a sequence of blocks. Neither can be priced alone without losing what the other does. In routing (Chapter 2) two customers who ride together do so inside one column, where the pricing problem sees it. In blocking the yard and the car flow are different subunits, and only the square of a shared residual sees them together.

Section 1 writes the model on columns. Sections 2 to 7 follow one small example step by step: the plans by hand, the prices with rows per flow and with rows summed, the square, the dynamic program, and what changes when one condition changes. Section 8 moves to a four-yard line of the RAS data, Section 9 asks which constraints may be merged, and Section 10 runs the regions of the RAS network, up to the national instance. Good to Know, More to Know, a Summary, Reference Notes and Exercises follow.

# The Blocking Model on Columns

Let car flow $k$ of $d^k$ cars choose a block sequence $p$, and yard $i$ choose a set $S$ of at most $B(i)$ outbound blocks, so that the track limit stays inside the yard's columns. With $p\ni a$ meaning that block $a$ is in sequence $p$, the constraints of BJV, written on columns, and the minimum volume of the RAS rules are
$$
\begin{aligned}
D_K:&\;\textstyle\sum_p x_p^k=1 &&\forall k\\
D_Y:&\;\textstyle\sum_S y_S^i=1,\;\;|S|\le B(i) &&\forall i\\
G^f:&\;\textstyle\sum_{p\ni a}x_p^k-\sum_{S\ni a}y_S^{i(a)}\le0 &&\forall a,k\quad\text{(forcing)}\\
G^\ell:&\;m_a\textstyle\sum_{S\ni a}y_S^{i(a)}-\sum_k\sum_{p\ni a}d^kx_p^k\le0 &&\forall a\quad\text{(minimum volume)}\\
H:&\;\textstyle\sum_k\sum_p d^k\tau_{ip}\,x_p^k\le VC(i) &&\forall i\quad\text{(cars reclassified at }i\text{)}
\end{aligned} \tag{1}
$$
The forcing row lets a car flow use block $a$ only if yard $i(a)$ forms it; the minimum-volume row asks that a formed block carry at least $m_a$ cars. The two rows point in opposite directions, so a yard and a car flow enter them with opposite signs. The capacity of a line segment is another $H$ row, counting every car whose trip covers the segment.

| BJV | In words | Here |
|:-----|:----------------------------------------|:------------------------------|
| (1) | cost of each car flow's block sequence | $c_p$ of the car flow's column |
| (2) | a block used by a car flow is built, one row per block and car flow | $G^f$, forcing |
| (2$'$) | the same, summed over car flows: weaker | Sections 3 to 6 show what it loses and how the square recovers it |
| (3) | each car flow takes one block sequence | $D_K$ |
| (4) | a yard builds at most $B(i)$ blocks | inside the yard's columns |
| (5) | a yard classifies at most $VC(i)$ cars | $H$ |
| (6) | a car flow may split | not allowed: a car flow is not split (RAS rule) |
| (7) | a block is built or not | $y_S^i\in\{0,1\}$ |
| — | a built block carries its minimum volume (RAS rules) | $G^\ell$ |

: The constraints of Barnhart, Jin and Vance (2000), their numbering, and ours.

# Three Yards, Nine Paths

The model of Section 1 has many rows of several kinds. Before any of them meets real data, we take the smallest instance that still has a gap, and carry it to the end. It is the example in Appendix B of BJV.

Yard O sends four car flows: flow 1 of 2 cars to A, flow 2 of 1 car to B, flow 3 of 3 cars to C and flow 4 of 4 cars to D. Seven blocks may be built: OA, OB, OC, OD out of O, AB out of A, and BC, BD out of B. Yard O has tracks for 2 blocks, A for 1 and B for 1. Each block a car rides is one handling, so a path costs its cars times its number of blocks. There is no minimum volume and no limit on cars reclassified: the only linking rows are the forcing rows.

![The running example three times. (a) The LP plan with the forcing rows summed over flows: yard O builds OC with weight ½, OA and OD with weight ¼, OB and OD with weight ¼; every flow rides its direct block; cost 10. (b) The cheapest plan that leans on one unbuilt block: flow 4 rides OD, which O does not build; cost 11, one unit of residual. (c) The best plan: O builds OA and OD, A builds AB, B builds BC; cost 17. Thick blue: built; thin blue: built in part; dotted black: used but not built; dashed grey: not built, not used. A number on a block names the flows that ride it.](figs/ch3_three_plans.png){width=100%}

::: {.illustration n="1" sub="Nine paths and sixteen yard columns"}
Each flow's columns are its paths from O (Table 2). Flow 1 has one path, flow 2 two, flows 3 and 4 three each: nine paths. Each yard's columns are the sets of its outbound blocks within its tracks: O has 11 (none, one of four, or two of four), A has 2 and B has 3, sixteen in all. A joint choice takes one column of each of the seven subunits; there are $18\times66=1{,}188$ of them.
:::

| Flow | Cars | Path | Blocks | Cost |
|:--|--:|:--|:--|--:|
| 1 | 2 | O–A | OA | 2 |
| 2 | 1 | O–B | OB | 1 |
| 2 | 1 | O–A–B | OA AB | 2 |
| 3 | 3 | O–C | OC | 3 |
| 3 | 3 | O–B–C | OB BC | 6 |
| 3 | 3 | O–A–B–C | OA AB BC | 9 |
| 4 | 4 | O–D | OD | 4 |
| 4 | 4 | O–B–D | OB BD | 8 |
| 4 | 4 | O–A–B–D | OA AB BD | 12 |

: The nine paths of the running example. Cost: cars times blocks. Source: `bjv_trace.py`, section 1.

::: {.illustration n="2" sub="The best plan, by hand"}
Flow 1 has one path, so O must build OA, and O has one track left. Try each choice for it. With OD, flow 4 rides OD at 4; flows 2 and 3 go through A and B, at 2 and 9, with A building AB and B building BC; with flow 1 at 2 the plan costs 17 (Figure 1(c)). With OC, flow 3 rides OC at 3, and flow 4 goes through A and B at 12, with B building BD: 19. With OB, flows 3 and 4 both need a block out of B, which builds only one: no plan. The optimum is $z_{IP}=17$.
:::

Every flow wants its direct block, at a total of $2+1+3+4=10$, and O can build only two of the four. The gap between 10 and 17 is what yard O's tracks cost. The next sections ask how much of it a price can see.

# Rows Summed: Where the Price Stops

BJV write the forcing rows summed over the flows, one row per block: $\sum_k u^k_a-4\,y_a\le0$, where $u^k_a$ is 1 if flow $k$ rides block $a$, $y_a$ is 1 if the block is built, and 4 is the number of flows. Seven rows replace fourteen. Large models write them this way because one row per flow and block grows with the product of the two.

::: {.illustration n="3" sub="The LP plan with rows summed"}
The LP mixes yard O's columns: $\{OC\}$ with weight ½, $\{OA,OD\}$ with ¼ and $\{OB,OD\}$ with ¼. Block OA is then built ¼, OB ¼, OC ½ and OD ½; A builds AB and B builds BD. Every flow rides its direct block (Figure 1(a)). Each summed row holds: on OA, $1-4\cdot\tfrac14=0$; on OC, $1-4\cdot\tfrac12=-1$. Yard O builds $\tfrac32$ blocks of the 2 it may, and the plan costs 10.
:::

The bound side is as short. At the price $\mu=0$ the Lagrangian takes each subunit's cheapest column: each flow its direct path, each yard any set at no cost. Its value is $2+1+3+4=10$. A plan of 10 and a bound of 10 make $z_{LP}=10$, a gap of 7, or 41.2% of the optimum.

Could a price do better? A price $\mu$ on a summed row charges each flow that rides the block $\mu$, and credits the yard that builds it $4\mu$. With the same $\mu$ on every row, the flows pay $4\mu$ and the yards collect $16\mu$: $\mu=\tfrac12$ gives a bound of 4, $\mu=1$ gives $-2$. The price helps the yards more than it charges the flows, and the best price is 0.

The plan escapes because a summed row was written for four flows. A quarter of block OA carries a whole flow, since $1\le4\cdot\tfrac14$. The next section writes the rows one per flow, where it cannot.

# Rows per Flow: Where the Price Does Not Stop

With one row per flow and block, $u^k_a-y_a\le0$, block OD built ½ lets only half of flow 4 through: $1-\tfrac12=\tfrac12>0$. The LP can no longer build a quarter of a block for a whole flow.

::: {.illustration n="4" sub="Prices that make every path tie"}
The LP prices are 6 on flow 1's use of OA, 6 on flow 3's use of OC, 6 on flow 4's use of OD, and 1, 3 and 2 on the use of OB by flows 2, 3 and 4. Add each price to the cost of the path that uses the block (Table 3). Flow 2's two paths both cost 2; flow 3's three paths all cost 9; flow 4's two shorter paths cost 10. Each block out of O now returns 6 to the yard that builds it: $6=1+3+2$ on OB. Yard O builds two blocks and collects 12. The bound is $8+2+9+10-12=17$, and the plan of Illustration 2 costs 17: $z_{LP}=z_{IP}=17$.
:::

| Flow | Path | Cost | Price on its blocks | Priced cost |
|:--|:--|--:|--:|--:|
| 1 | O–A | 2 | 6 | 8 |
| 2 | O–B | 1 | 1 | 2 |
| 2 | O–A–B | 2 | 0 | 2 |
| 3 | O–C | 3 | 6 | 9 |
| 3 | O–B–C | 6 | 3 | 9 |
| 3 | O–A–B–C | 9 | 0 | 9 |
| 4 | O–D | 4 | 6 | 10 |
| 4 | O–B–D | 8 | 2 | 10 |
| 4 | O–A–B–D | 12 | 0 | 12 |

: Rows per flow: each path's cost plus the LP prices on its blocks. Source: `bjv_trace.py`, section 4.

The price closes the gap when every flow has its own row: the price on a block is split among the flows that would use it, and the yard collects the sum. Large models cannot afford these rows. The next section keeps the summed rows and adds the square.

# Squaring the Residual

A plan whose flows ride a block the yard does not build leaves a residual on the summed row: $r_a=\max\{0,\;\sum_ku^k_a-4y_a\}$, the integer slack taking up any room. With integer data each nonzero residual is at least 1, so $\delta=1$ and the threshold of the paper is $\rho^*=(z_{IP}-z_{LR}(\mu))/\delta^2=(17-10)/1=7$. The augmented bound at $\mu=0$ is
$$
z_{AU}(\rho)=\min\Bigl\{\,\sum_k c_{p_k}+\rho\sum_a r_a^2\Bigr\},
$$
the minimum over all 1,188 joint choices.

::: {.illustration n="5" sub="The cheapest plan for each amount of residual"}
Group the joint choices by $\sum_ar_a^2$ and keep the cheapest of each group (Table 4). With no residual the cheapest is the best plan, 17. With one unit, it is 11: O builds OA and OC, A builds AB, flows 1 and 2 go through A, flow 3 rides OC, and flow 4 rides OD, which nobody built (Figure 1(b)). With two to four units it is 10: every flow direct, with fewer blocks built.
:::

| $\sum_a r_a^2$ | 0 | 1 | 2 | 3 | 4 |
|:--|--:|--:|--:|--:|--:|
| Cheapest plan | 17 | 11 | 10 | 10 | 10 |
| Its line | 17 | $11+\rho$ | $10+2\rho$ | $10+3\rho$ | $10+4\rho$ |

: Rows summed: the cheapest joint choice for each sum of squared residuals. Larger sums cost no less than 10 and never set the bound. Source: `bjv_trace.py`, section 5.

::: {.illustration n="6" sub="The bound as the penalty grows"}
Each group is a line in $\rho$; the bound is their lower envelope (Figure 2). At $\rho=0$ it is 10. Up to $\rho=1$ the cheapest line is $10+2\rho$; from 1 to 6 it is $11+\rho$, so the bound reads 12, 13, 14, 15, 16. At $\rho=6$, $11+6=17$ ties the best plan, and from there on the bound is 17. A plan with zero residual attains it, so the bound certifies the plan: $\rho_{\min}=6$, below the threshold 7.
:::

![Rows summed: the augmented bound $z_{AU}(\rho)$ (blue) is the lower envelope of one line per group of Table 4. It leaves the LP bound 10 at $\rho=0$, bends at $(1,12)$, and meets the optimum 17 at $\rho_{\min}=6$, before the threshold $\rho^*=7$.](figs/ch3_lines.png){width=72%}

The threshold says when the bound must close; $\rho_{\min}$ says when it does here. The difference is the cheapest plan with one unit of residual: it costs 11, not 10, so the square needs only $17-11=6$ to overtake it. The next section finds the minimum without listing the 1,188 joint choices.

# One Subunit at a Time

The minimum over joint choices is a dynamic program over the seven subunits, as the labels of Chapter 1 were a dynamic program over the nodes. Take the yards first, then the flows. A state records the blocks built so far and how many flows ride each block. At the end each state adds $\rho\sum_ar_a^2$.

::: {.illustration n="7" sub="Seven stages at ρ = 7"}
After yard O there are 11 states, one per column; after A, 22; after B, 66. Flow 1 has one path and adds no state. Flows 2, 3 and 4 multiply the states by their paths, less the states that coincide (Table 5). Among the 792 final states the least value at $\rho=7$ is 17, reached with zero residual: the plan of Illustration 2, with its certificate.
:::

| Stage | O | A | B | 1 | 2 | 3 | 4 |
|:--|--:|--:|--:|--:|--:|--:|--:|
| Columns | 11 | 2 | 3 | 1 | 2 | 3 | 3 |
| States after it | 11 | 22 | 66 | 66 | 132 | 330 | 792 |

: The dynamic program over the subunits, yards first. A state: the blocks built and the number of flows on each block. Source: `bjv_trace.py`, section 6.

On this example the states save little, since each flow adds its own use to every block. The square, though, sees only $r_a$: on a built block no flow count matters, and on an unbuilt one only the count. Section 9 builds on this: on the four-yard line, merging states that the square cannot tell apart is what keeps the program small.

# Change One Condition

A result is understood when we know what breaks it. Change one condition at a time.

**Rows per flow.** The LP bound is already 17 (Illustration 4); the square has nothing to add. The square earns its place where the rows had to be summed.

**Yard O builds three blocks.** O builds OA, OC and OD, A builds AB, and flow 2 goes through A: the optimum falls to 11. The LP with rows summed stays at 10, and the threshold falls to 1. More tracks at O leave less for the square to recover.

**Yard O builds one block.** It must be OA, for flow 1; flows 3 and 4 then both need a block out of B, which builds one. There is no plan, and no bound is needed.

The running example has no minimum volume and no line capacity, so two flows never compete for anything: every pair cost of a yard and a flow is a credit. The next section takes a line of the RAS data where flows also compete.

# A Four-Yard Line of the RAS Data

The paper's Example 5 is a four-yard line of the RAS 2026 data with every type of row: nine $D$ rows (six car flows and three yards), forcing and minimum-volume $G$ rows, and two $H$ rows, for the cars reclassified at yard b and the cars over segment b–c. There are 23 linking rows and 23,040 joint choices. Each car flow also has a column that leaves it unserved at \$5 per car-mile of its shortest path, which keeps every demand level feasible.

::: {.illustration n="8" sub="The four-yard line at normal demand"}
At normal demand, $z_{LP}=513{,}508$ and $z_{IP}=556{,}000$. The LP forms half blocks that carry less than their minimum volume: half a yard decision and half a car flow balance each row on average. The augmented bound closes the gap with a certificate from $\rho_{\min}=26{,}157$, below the threshold $42{,}492$. At double demand the gap is 17.3%, and the bound closes it from 17% of its threshold (Table 6).
:::

{{T:rail_root}}

: The rail examples at the root node, at the LP prices: the LP gap, the threshold, the least priced cost $\bar c$ of a choice with a one-step residual (it sets $\rho_{\min}$), $\rho_{\min}$ as a percentage of $\rho^*$, the gap closed at 10% and 50% of $\rho^*$, and the nodes of branch-and-bound with the LP bound and with the augmented bound at $1.01\rho^*$. Example 4 is the running example of Sections 2 to 7, with the rows summed; Example 6 is the service network design of More to Know. Source: the paper's Table 6(a).

::: {.illustration n="9" sub="Yard b: build, merge, compete"}
Car flow a$\to$c is reclassified at yard b onto block b$\to$c, which car flow b$\to$c uses from its origin. Let $y$ be the column of yard b that forms block b$\to$c, $p$ the column of car flow a$\to$c, and $q$ the column of car flow b$\to$c. In units of 50 cars, forming and using the block complement each other: $K_{yp}=-29\rho$ and $K_{yq}=-43\rho$. The two car flows load the same minimum-volume row and the same segment, so $K_{pq}=+12\rho$.

The signs read as operations. The yard and each flow merge; the two flows compete. At normal demand the two requests still complement each other, since serving either one opens the corridor b$\to$c$\to$d and the other uses it. At double demand they compete, since yard b cannot classify both flows or segment b–c cannot carry both (Figure 3).
:::

![The four-yard line, yard b as the yard of interest. Top left, normal demand: serving a$\to$c, b$\to$c or both makes yards b and c form the corridor b$\to$c$\to$d, with 800, 850 or 950 cars on b$\to$c against its minimum of 700. Top right, double demand: serving both overflows yard b or segment b–c. Bottom: the constraints that the three columns share, in units of 50 cars, and their entries of $K$, in units of $\rho$.](figs/fig09_yard_b.png){width=100%}

# What Must Stay Exact

The exact dynamic program on the four-yard line visits 38,078 states when the nine subunits are taken in sequence. Merging states (Chapter 1, More to Know) cuts the count and keeps a lower bound, but the bound depends on which constraints are merged. Table 7 compares merging rules at $\rho=1.01\rho^*$, and Figure 4 follows them as the penalty grows.

{{T:merging}}

: What stays exact on the four-yard line at normal demand, $\rho=1.01\rho^*$ ($z_{LR}(\mu)=513{,}508.2$, $z_{IP}=556{,}000$). Upper part: merging rules. Middle: grouping by yard with the shared totals exact. Lower part: the penalty applied only to the constraints inside each group of subunits, the constraints shared between groups priced at $\mu$; random groups are means over 30 draws. Source: the paper's Table 8(a).

Three readings. Keeping the 15 flow constraints exact, with uses $-1$, 0 and 1, loses nothing, even with the volume rows in bands of 32. Merging the flow constraints whole stops at 38.4% of the gap, and its back-tracked choice is infeasible. Grouping the subunits by yard keeps the bound at 556,000 with $354+1{,}815$ states, when the groups pass their shared totals exactly; when they pass only the LP prices, the bound falls back to 513,508. What has to pass between groups is the shared total, not its price.

![The four-yard line at normal demand: the gap closed by each merging rule as the penalty grows. Blue: the exact dynamic program, $z_{AU}$. The merged bounds are drawn in teal, purple and black, each rule with its own line and marker. Value cells, cut with $\varepsilon$ at half the gap, stay at $z_{LP}$ through $0.5\rho^*$ while their number grows from 9 at $\rho=0$ to 12,683.](figs/fig15_envelope.png){width=72%}

**One subunit at a time.** Table 8 starts a search from 40 random plans and moves a few subunits at a time, with the multipliers and the penalty held fixed. One subunit at a time reaches the joint minimum from 10% of the starts. Exchange over every group of four reaches it from 68%. Group-by-group minimization reaches it from 92% only when one group holds the six subunits that must move together: yard b changes its block, yard c forms block c$\to$d, and four car flows move onto the new blocks. The dynamic program needs no such choice.

{{T:groups}}

: The four-yard line: moving subunits in groups, from 40 random starts at the LP prices and $\rho=1.01\rho^*$. Source: the generated table `tab_groups` of the paper's experiments package.

# The Regions of the RAS Network

![The RAS 2026 network, yards by level, drawn from its node file; light grey dots are track nodes. Solid rectangle: Alabama and Georgia; dashed: Georgia and northeast Florida.](figs/fig11_ras_regions.png){width=80%}

**Two five-yard regions.** Alabama and Georgia, and Georgia and northeast Florida, have 10 and 12 car flows, 35 and 42 block sequences, and 20 and 19 candidate blocks. HiGHS solves each complete 0-1 program in under 0.1 seconds and gives a reference optimum. The augmented bound closes most of the gap well below the threshold; for Alabama and Georgia the largest penalty run was half the threshold, where it closed 98.4% of the gap.

**The Southeast region.** The Southeast has 72 car flows, 126 candidate blocks, 380 block sequences and 681 linking rows. Table 9 runs it at 0.5, 1.0 and 2.0 times the demand. The joint minimization is a 0-1 program with the square written exactly by chords, solved by HiGHS.

{{T:ras_se}}

: The Southeast region of the RAS 2026 data, merchandise traffic. Source: the generated table `tab_ras_se` of the paper's experiments package.

At every demand level one joint minimization at the threshold closes the gap with a certificate, where branch-and-bound on the LP bound does not finish in 150 seconds at the two lower levels. Table 10 asks how to set the penalty without the optimum: one minimization at the threshold, set from the optimum or from an incumbent 1% above it, closes the gap in one round; raising the penalty in steps takes up to six rounds; and a fixed penalty with the multipliers updated by the method of multipliers does not close it in six rounds at 0.5× and 1.0× demand.

{{T:rasstrat}}

: Four ways to set the penalty on the Southeast region: the joint minimizations needed until the bound reaches $z_{IP}$ with a certificate, and their total seconds. Source: the paper's Table 9.

{{T:lagrangian}}

: How far the bound at the root stays from the optimum, in % of $z_{IP}$, by five methods. Source: the paper's Table 10.

**Larger regions (not yet verified for the paper).** The same computation was run on larger cuts of the network by longitude, and on the national instance, with HiGHS for the joint minimization and limits of 900 seconds per solve (3,000 on the national instance). Table 12 is printed by one command from the run records.

{{T:large}}

: Larger regions of the RAS 2026 data. The joint minimization is HiGHS on the 0-1 program with the square written by chords, not the dynamic program; the threshold uses the HiGHS optimum, or the incumbent where HiGHS stopped. Source: `experiments/large_scale/large_scale_table.py` over `experiments/large_scale/results/`.

Two readings. Up to the East region, the bound reaches the optimum with a certificate at the threshold and at half of it, and HiGHS solves the whole 0-1 program faster than one joint minimization; the square adds a certificate there, not speed. From East and Central on, HiGHS stops at its limit on both programs, and the joint minimization by a general solver does worse than the solver's own bound. This is where the work is stuck: at this size the joint minimization needs the structure of Sections 6 and 9, yards with their car flows as groups meeting through exact totals, not a general solver on the square.

# Good to Know

**Forcing and volume point in opposite directions.** A yard that forms a block and a car flow that uses it enter the forcing and minimum-volume rows from opposite sides. Their pair cost is negative: they merge. Two car flows on one segment or through one yard enter the capacity rows from the same side: they compete.

**Write the forcing rows one per car flow where you can.** Summed over flows, the rows let a quarter-built block carry a whole flow, and the LP falls from 17 to 10 on the running example; one row per flow loses nothing. The square recovers what the sum lost, from a penalty below its threshold, but the tighter rows are cheaper when they fit.

**Group by yard, and pass totals.** A yard and its car flows can be minimized together, and the groups can meet through the totals they share. Prices alone between groups give back the LP bound.

**At regional size a solver is fast.** Up to a few hundred car flows, HiGHS solves the whole 0-1 program in seconds. What the augmented bound adds there is a certificate at each node, and the knowledge of which totals must be kept, not speed.

# More to Know

**Service network design.** The paper's Example 6 is Example 1 of Hewitt and Lehuédé (2026): a line a$\to$b$\to$c$\to$d, a vehicle that costs 1 per segment and carries 1 unit, and three shipments of 0.75, 0.55 and 0.65 units with windows of departure times. No two shipments fit in one vehicle, so $z_{IP}=7$. The time-expanded relaxation pays only for loads, $z_{LP}=4.55$; their valid inequalities raise it to 6. Loads are multiples of 0.05, so $\delta=0.05$ and $\rho^*=(7-4.55)/0.05^2=980$. The augmented bound is 6.1075 at 1% of $\rho^*$, already above the valid inequalities, and reaches 7 with zero residual from $\rho_{\min}=20$. A consolidation on an arc in their formulation is one entry of the menu "load on the timed arc, least cost" that the dynamic program builds, and their relaxation over a subset of consolidations plays the role of merged states; refining the understated constraints corresponds to refining time points in dynamic discretization discovery (Boland et al. 2017).

**The national instance.** The national network has 1,519 car flows and 32,123 block sequences, and its joint minimization is too large for one dynamic program. The plan is the group partition of Section 9: yards with their car flows as groups, meeting through exact totals.

# Summary

In blocking, yards and car flows are different subunits, and forcing rows join them. On three yards and nine paths, one forcing row per flow and block lets the LP prices tie every path and close the gap at 17. Summed over flows, the rows let a quarter-built block carry a whole flow and the LP stops at 10; no price helps. The square charges each plan that leans on an unbuilt block: the bound climbs as $11+\rho$ and certifies the best plan from $\rho=6$, below the threshold 7, and a dynamic program over the seven subunits finds it. On a four-yard line of the RAS data, flows also compete, and the square closes a 7.6% gap below its threshold; which constraints stay exact decides the bound, and groups by yard must pass their shared totals, not their prices. On the regions of the RAS network one joint minimization at the threshold closes the gap with a certificate; at the largest sizes a general solver stops, and the grouped dynamic program is the next step.

# Reference Notes

The blocking model on columns follows Barnhart, Jin and Vance (2000), with the disaggregated forcing rows of Magnanti and Wong (1984) and the minimum block volume of the RAS rules. Earlier blocking work: Bodin et al. (1980), Van Dyke (1986), Keaton (1989, 1992), Newton, Barnhart and Vance (1998), Ahuja, Jha and Liu (2007). The data are the INFORMS RAS 2026 problem-solving competition data (Li and Zhou 2026, release v2.1). Service network design follows Hewitt and Lehuédé (2026); dynamic discretization discovery is due to Boland et al. (2017). Merged states are the state-space relaxation of Christofides, Mingozzi and Toth (1981). The numbers are from the paper, *Branch and Second-Order Pricing for Closing the Gap in Transportation Networks* (Version 8.10), Sections 5 and 6, from the tables its experiments package generates, and, for the larger regions, from the run records named under Table 12.

# Exercises {-}

::: {.exercise n="1" sub="Residuals by hand"}
For the plan of Figure 1(b), write the residual of each of the seven summed rows, with the integer slack taking up any room. What is its value at $\rho=3$, and is it the minimizer there?
:::

::: {.exercise n="2" sub="Three tracks at O"}
Let yard O build three blocks. Find the best plan, its cost, and the threshold $\rho^*$ at $\mu=0$ with the rows summed.
:::

::: {.exercise n="3" sub="Signs of the pair costs"}
In (1), write the residuals of the forcing row of block $a$ and car flow $k$, and of the minimum-volume row of block $a$, for a yard column $S\ni a$ and a car flow column $p\ni a$. Show that their cross term is negative and the cross term of two car flows on the volume row is positive.
:::

::: {.exercise n="4" sub="Summed forcing"}
Sum the forcing rows of block $a$ over the car flows that may use it, with the yard column multiplied by their number. Why is the LP of the summed form weaker? Use the bounds 17 and 10 of Sections 3 and 4.
:::

::: {.exercise n="5" sub="Where the gap lives"}
From Table 7, how many of the 23 linking constraints lie inside the groups by yard, and how much of the gap does each grouping close when the shared constraints are only priced? What does random grouping of 8 of the 9 subunits close? What does this say about where the gap of the four-yard line lives?
:::

# Solutions {-}

::: {.solution n="1"}
O builds OA and OC, A builds AB, B builds nothing. Flows 1 and 2 ride OA, flow 2 rides AB, flow 3 rides OC, flow 4 rides OD. Row OA: $2-4=-2$, slack 2, residual 0; rows AB and OC: $1-4=-3$, residual 0; row OD: $1-0=1$, residual 1; rows OB, BC, BD: no flow, residual 0. The value is $11+3\cdot1=14$, which is $z_{AU}(3)$: it is the minimizer.
:::

::: {.solution n="2"}
O builds OA, OC and OD, A builds AB; flow 2 goes through A at 2, the others ride their direct blocks: $2+2+3+4=11$. With rows summed the LP stays at 10, so $\rho^*=(11-10)/1=1$.
:::

::: {.solution n="3"}
Forcing: $r^f=x_p-y_S$, so the square has the cross term $-2\rho\,x_py_S$: negative, the yard and the car flow merge. Minimum volume: $r^\ell=m_ay_S-d^kx_p-\dots$, cross term $-2\rho\,m_ad^k\,y_Sx_p$: negative again. Two car flows $k,k'$ on the volume row: $(-d^kx_p-d^{k'}x_{p'})^2$ has the cross term $+2\rho\,d^kd^{k'}x_px_{p'}$: positive, they compete for the row's slack.
:::

::: {.solution n="4"}
The summed row allows a fractional yard column to cover several car flows at once: $n$ car flows each using block $a$ at a fraction need only $\sum_k x^k\le n\,y$, so $y$ can be as small as the average use, while the disaggregated rows ask $y\ge x^k$ for each $k$, as large as the largest use. The LP of the summed form therefore pays less for the yard, 10 against 17 on the running example.
:::

::: {.solution n="5"}
By yard, 14 of the 23 constraints lie inside the groups, and with the 9 shared ones only priced the bound stays at 513,508.2: none of the gap closes. Random groups of 8 close 23.1% on average, and all 9 in one group close it. The gap lives in the constraints shared between yard groups. Passing their exact totals between the groups, as the grouped dynamic program does, closes it with $354+1{,}815$ states.
:::
