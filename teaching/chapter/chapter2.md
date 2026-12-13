---
title: Second-Order Pricing on Transportation Problems
subtitle: Chapter 2 of a teaching series. Routing, pickup and delivery, timetabling, locomotives, service network design and assignment
date: Version 8.10, December 10, 2026
abstract: |
  Chapter 1 priced one traveler against one limit. Here several subunits, vehicles, machines or trains, share the linking constraints, and the square of a shared residual is no longer a cost on one column: it charges pairs of columns. We call this charge the second-order price. Two columns that load a constraint together pay for each other; two that enter it from opposite sides earn a credit. We take the charge through a ladder of transportation problems: two travelers sharing a time budget, two vehicles sharing a passenger and a narrow road, two machines sharing seven tasks, seven classic instances, and three benchmark sets (Solomon's vehicle routing instances, routing with pickup on Sioux Falls, and the OR-Library generalized assignment instances). For each we say what the subunit and its column are, which constraints link the subunits, what the price misses, and what the pairs charge. The numbers are those of the paper's tables, rebuilt from its run files.
---

::: {.acronyms}
| Symbol | Meaning |
|:--|:--|
| subunit | a vehicle, machine, train or traveler that chooses one column |
| $x_p$ | 1 if column $p$ is chosen, else 0 |
| $D$ | one column per subunit (a convexity row) |
| $E$ | each request served once (an equality row) |
| $G$ | a limit (an inequality row with an integer slack) |
| $H$ | shared use of an arc or a yard: a cost $f(h)$, or a capacity |
| $K_{pp'}$ | the second-order price of columns $p$ and $p'$ |
| $\rho_{\min}$ | the least penalty at which $z_{AU}=z_{IP}$ |
| $\rho^*$ | the threshold $(z_{IP}-z_{LR}(\mu))/\delta^2$ of Chapter 1 |
:::

# Introduction {-}

In Chapter 1 one traveler chose one path, and the square of the residual was a cost on that path's time. In most transportation problems several subunits share the linking constraints. Two vehicles serve one passenger; two machines take tasks from one list; two trains need one track. A linking constraint then has a residual that is a sum over subunits, and the square of a sum is not a sum of squares. The cross terms charge pairs of columns. They are the second-order price of this series.

A price adds up over columns, one column at a time. It charges each column for what it uses and credits it for what it frees, and the LP can always mix columns so that the charges and credits balance. The second-order price sees what the price cannot: that two columns chosen together load the same constraint, or that one column forms what the other uses.

**Where the problems arise.** Vehicle routing with time windows and pickup and delivery are the classic branch-and-price problems (*Branch-and-Price*, Chapters 5 and 7). Periodic timetabling, locomotive assignment and service network design are planning problems of railways and freight carriers. Generalized assignment, of tasks to machines with capacities, is the pricing structure of many of them. In all of them a master problem prices the linking constraints and a pricing problem per subunit returns columns.

Section 1 writes the second-order price. Sections 2 and 3 follow two small problems by hand: two vehicles sharing a passenger and a narrow road, and two machines sharing seven tasks. Section 4 runs seven classic instances, and Section 5 three benchmark sets. Good to Know, More to Know, a Summary, Reference Notes and Exercises follow.

# Pairs of Columns: the Second-Order Price

Let two subunits choose columns $p$ and $p'$. If both load a limit, their residuals add, and the penalty on the sum is
$$
\rho\,(r_p+r_{p'})^2=\rho\,r_p^2+\rho\,r_{p'}^2+2\rho\,r_pr_{p'}. \tag{1}
$$
The first two terms are each subunit's own square, as in Chapter 1. The last term depends on both columns. It is positive when both are late or both early, and negative when one is late and the other early.

On a request that must be served exactly once, by one of two columns, the residual is $x_p+x_{p'}-1$, and on 0-1 choices
$$
\rho\,(x_p+x_{p'}-1)^2=2\rho\,x_px_{p'}-\rho\,(x_p+x_{p'})+\rho . \tag{2}
$$
The linear terms lower the price of the request by $\rho$. The cross term $2\rho\,x_px_{p'}$ is paid only when both columns are chosen: the request is then served twice.

Writing every linking row by its type gives one matrix of pair costs,
$$
K=\rho\,E^{\top}E+\rho\,G^{\top}G+\rho\,H_{\mathrm{cap}}^{\top}H_{\mathrm{cap}}+\tfrac12 H_{\mathrm{cost}}^{\top}WH_{\mathrm{cost}}, \tag{3}
$$
where $E$, $G$ and $H$ hold the columns' uses of the request rows, the limits and the shared arcs or yards, split into the shared uses that have a capacity and those that only carry a cost $f(h)=\beta^{\top}h+\tfrac12h^{\top}Wh$. The rows $D$, one column per subunit, join only columns of one subunit, which are never chosen together, so they add nothing. A pair of columns of different subunits pays $2K_{pp'}$.

The sign of $K_{pp'}$ reads as an operating statement. At fixed slack, it is positive when the two columns enter a constraint with coefficients of the same sign: they load it together and compete for it. It is negative when the signs are opposite: one column forms what the other uses, and they merge.

::: {.illustration n="1" sub="Two travelers sharing 28 time units"}
Two travelers cross the network of Chapter 1, and their times must add to at most 28. At the price $\mu=2$ a pair's priced cost is the sum of two priced paths, each at least 7, so $z_{LP}=14$. Three pairs reach it: 1256 twice (30 units), 1256 with 13256 (25 units) and 13256 twice (20 units). The best pairs within 28, 1256 with 13246 and 1246 with 13256, cost 18, which is $z_{IP}$.

At $\rho=4$, 1256 twice is two units late and pays $4\cdot2^2=16$: 30 in all. Of the 16, each traveler's own square is 4, and the cross term of (1) is $2\cdot4\cdot1\cdot1=8$. The two early pairs take their slack and pay their cost, 20 and 30. The pairs at 28 units pay nothing, so the bound is 18. The threshold is $\rho^*=(18-14)/1^2=4$, but the nearest late pair is two units late and pays $4\rho$, so the bound already reaches 18 at $\rho_{\min}=1$.
:::

![Two travelers sharing 28 time units, $\mu=2$, $\rho=4$. (a) The state after each traveler; every grey line is one traveler's path. (b) At the end: filled dots are the priced costs of the pairs, the dark curve is the terminal cost, and open dots are their sums. The three pairs priced at 14 are lifted to 30, 20 and 30; the pairs at 28 stay at 18.](figs/fig06_two_travelers.png){width=100%}

# Two Vehicles, a Passenger and a Narrow Road

The paper's Example 2 has all four types of rows on the six-node network. Two vehicles go from node 1 to node 6, each within 14 units. Exactly one of them must pick up a passenger at node 4. Arc $(2,4)$ is a narrow road: if both vehicles take it, the total cost rises by 4. A column is a path with or without the passenger on board; each vehicle has 15 columns, the nine paths without the passenger and the six through node 4 with it. The $D$ rows choose one column per vehicle, the $E$ row asks for one pickup, the $G$ rows limit each vehicle's time, and the $H$ row counts the vehicles on arc $(2,4)$, with the cost $f(h)=4\max\{0,h-1\}$.

::: {.illustration n="2" sub="Example 2 at the LP prices"}
At the LP prices, 2 per unit of time and 4 for the pickup, $z_{LP}=18$: the LP takes half of each of two columns per vehicle. The optimal plan is 13246 with the passenger and 13256 without, at $z_{IP}=28$.

The pair costs of (3) have two parts (Figure 3). A pair of columns that both pick up the passenger pays $2\rho$, from (2). A pair of columns that both use arc $(2,4)$ pays 4, the cost of the narrow road. Both parts are positive: the vehicles compete for one passenger and one road.

As $\rho$ grows the joint minimum changes (Figure 2). At $\rho=5$ it takes 1256 without the passenger, one unit late, and 13246 with it, at $z_{AU}=25$. At $\rho=9$ it takes the optimal plan, with zero residual: $z_{AU}=28=z_{IP}$, a certificate. The bound reaches 28 at $\rho_{\min}=8$, before the threshold $\rho^*=10$ (Figure 4(a)): the pairs lift it above the floor of Chapter 1's Proposition 3.
:::

![Example 2 at the LP prices as $\rho$ grows; orange columns pick up the passenger P, blue ones do not, and the narrow arc $(2,4)$ is dark. (a) The LP takes half of each of two columns per vehicle, $z_{LP}=18$. (b) At $\rho=5$ the joint minimum selects whole columns, 1256 (L) without P, one unit late, and 13246 (O) with P; $z_{AU}=25$; the marks are the pair costs. (c) At $\rho=9$ the joint minimum is the optimal plan, 13246 with P and 13256 (E) without, with $r=0$: $z_{AU}=28=z_{IP}$, below $\rho^*=10$.](figs/fig07_example2.png){width=100%}

![The pair costs $2K_{pq}$ between the two vehicles of Example 2 at $\rho=5$. Rows are the 15 columns of vehicle 1 and columns the 15 of vehicle 2, those without the passenger first; a bar marks a column on arc $(2,4)$. (a) The request part, $2\rho=10$ on the pairs that both pick up P. (b) The shared-use part, 4 on the pairs that both use arc $(2,4)$. (c) Their sum: the pairs that do both pay 14.](figs/figEC3_pair_costs.png){width=100%}

::: {.note n="1" sub="A cost kept outside the price"}
The narrow road's cost $f$ is not priced: it is kept exactly in the augmented bound and left out of the Lagrangian bound. Two things follow. The Lagrangian bound can lie below $z_{LP}$: at another optimal set of LP prices, 2 per unit and 8 for the pickup, $z_{LR}(\mu)=14$ while $z_{LP}=18$. And the least penalty $\rho_{\min}$ must be computed with the full cost of a choice, its priced cost plus $f$; the threshold $\rho^*$, computed from $z_{LR}(\mu)$, remains a valid upper end.
:::

![(a) Example 2 against $\rho$: the bound rises above the floor, the line from $z_{LP}$ to $z_{IP}$ at $\rho^*$, and meets $z_{IP}$ at 8, before the threshold 10. (b) The gap closed, at the LP prices, as $\rho$ grows from 0 to $\rho^*$, for every example of the paper; the long-dashed line is the floor, on which Examples 1 and 3 lie.](figs/fig10_gap_measures.png){width=100%}

# Two Machines That Must Move Together

The paper's Example 3 is the generalized assignment instance c0207 (Savelsbergh 1997): two machines take seven tasks, each task once, each machine within its capacity. A column is the set of tasks of one machine, a knapsack. The $E$ rows ask for each task once. $z_{LP}=89.5$ and $z_{IP}=91$.

::: {.illustration n="3" sub="Example 3: a pair that only moves together"}
Fix the column $p$ of machine 0. By (2), machine 1 then faces the price of task $j$ corrected to
$$
\mu_j+\rho\,(2m_j-1),
$$
where $m_j=1$ if $p$ takes task $j$: a task that machine 0 already serves costs machine 1 $\rho$ more, and a task it leaves costs $\rho$ less. Machine 1 solves one knapsack with these prices.

Start from the pair $\{1,2,5\}$ for machine 0 and $\{0,3,6\}$ for machine 1, which leaves task 4 unserved. Neither machine alone can improve it. Only a change of both machines at once reaches 91. So the minimum over the subunits must be taken jointly, not one subunit at a time.

At the LP prices with $\rho=2$, above the threshold $\rho^*=1.5$, the joint minimum takes $\{1,2,6\}$ for machine 0 at cost 43 and $\{0,3,4,5\}$ for machine 1 at 48: every task once, 91 in all, a certificate. On this instance the bound lies on the floor: the cheapest choice with a residual is one task away and its priced cost is $z_{LP}$, so the certificate needs the whole threshold.
:::

Figure 5 shows how often a search that moves one subunit at a time stops above the joint minimum. It is the alternating update of the alternating direction method of multipliers (Yao et al. 2019), run here with the multipliers and the penalty held fixed, from 40 random starting plans.

![The share of 40 random starting plans from which a search that moves a few subunits at a time stops above the joint minimum, with the multipliers and the penalty held fixed. (a) The paper's Examples 5 and 4 at $\rho=1.01\rho^*$: 1 to 4 subunits at a time, and groups of subunits in turn. (b) One subunit at a time on the classic instances, at $\rho^*$ where there is a gap and at $\rho=16$.](figs/fig12_single_and_groups.png){width=100%}

# Seven Classic Instances

The paper runs seven classic instances at the root node. Table 1 says what each is, and Table 2 what the bound does.

| Instance | Subunit and its column | Linking rows |
|:-------------------|:----------------------------------------|:------------------------------|
| Two vehicles, two passengers | a vehicle: stay, pick up one passenger, or both in either order | each passenger exactly once |
| VRPTW, four customers | a vehicle (four, identical): an elementary route within the time windows and the capacity | each customer exactly once |
| Pickup and delivery | a vehicle (two, from node 1 to node 6 within 14 on the six-node network): a path with the requests it serves, at most two on board | each of three requests exactly once |
| Periodic timetabling, node-based | a departure (three): a time in the period 10 | no two departures closer than the headway 3 |
| Periodic timetabling, path-based | a train (three): a periodic path | each section-minute, modulo 10, used at most once |
| Locomotive assignment | a locomotive (three): a chain of trains in time order | each of five trains gets the locomotives it needs (one train needs two) |
| Service network design, 3 shipments | a service (three): off, or one of two space-time paths | each of three demands covered at least once; track-time capacity 1 |

: The seven classic instances: the subunit, its column and the linking rows.

{{T:classic}}

: The classic instances at the root node, at the LP prices: the LP gap, the threshold $\rho^*$, the least closing penalty $\rho_{\min}$ as a percentage of $\rho^*$, the gap closed at 10% and 50% of $\rho^*$, and of 40 random starts, the number at which moving one subunit at a time stops above the joint minimum, at $\rho^*$ and at $\rho=16$. Source: the table `tab_classic` that the paper's experiments package generates from its run files; the paper shows the same values in its Table 6(a) and Figure 16.

Three of the seven have no gap. One of them is the path-based timetable, while the node-based form of the same timetable has a gap of 50%: the formulation decides whether a second-order price is needed at all. On the four with a gap, the bound lies on its floor, closing 10% at a tenth of the threshold and 50% at half, and it reaches $z_{IP}$ at the threshold, with a certificate. On all seven, moving one subunit at a time at $\rho=16$ stops above the joint minimum from some of the 40 starts.

# Three Benchmark Sets

::: {.example n="1" sub="Vehicle routing with time windows, 25 customers"}
On the 56 Solomon instances with 25 customers, pricing is an elementary shortest path with resource constraints, solved by decremental state-space relaxation, and the master LP runs in HiGHS. Every optimum equals the published value. 41 instances have an integral root LP. On the 15 with a gap, the joint minimization runs over the routes whose reduced cost is at most $z_{IP}-z_{LP}$, as 0-1 items, by HiGHS. It certifies 14 of the 15; on R211 the route enumeration stopped at 25 million labels, and branch-and-price proves the optimum.

{{T:solomon}}

: Solomon instances with 25 customers and a root gap: the routes enumerated, the gap closed at 1%, 10%, 25% and 50% of $\rho^*$ (rounded to the unit), a certificate just above $\rho^*$, and branch-and-price nodes with the most fractional arc and with layers. Source: the generated table `tab_solomon` of the paper's experiments package; the paper summarizes it in Tables 6(b) and 7.
:::

::: {.example n="2" sub="Routing with pickup on Sioux Falls"}
On the Sioux Falls network, 30 instances of routing with pickup have 6 to 15 vehicles and 8 to 22 requests, and every plan of each vehicle is listed, so the LP at a node equals converged column generation. 17 have a root LP bound, rounded up, below the optimum. Table 4 compares four branching rules on those 17. On the 10 instances with six vehicles, the joint minimization on the cumulative service state, with the multipliers updated between minimizations, proves the optimum on all 10; the LP bound alone proves 4.

{{T:sioux}}

: Branching rules on the 17 Sioux Falls instances with a root gap. Source: the generated table `tab_siouxfalls`; the paper summarizes it in Table 7.
:::

::: {.example n="3" sub="Generalized assignment, OR-Library"}
On the 25 OR-Library instances gap1 to gap5, minimizing the listed costs, pricing is a knapsack per machine. Nine have a positive root LP gap. On all nine, the joint minimization by HiGHS proves the optimum at the root. Algorithm 1 of the paper, with merged states, ran on four of the nine and certified all four; on the other five it did not finish within 10 minutes. Table 5 compares five branching rules over all 25 instances.

{{T:gap}}

: Five branching rules on the 25 OR-Library GAP instances, totals. Source: the generated table `tab_gap_rules`; the paper summarizes it in Table 7. Python, one core; the seconds compare rules, not codes.

The augmented bound at each node cuts the nodes of most-fractional branching from 88 to 41, and with machine layers to 34, at about five times the seconds: each node now solves a joint minimization. The bound buys a smaller tree, not a faster one, at this size.
:::

# Good to Know

**The formulation can make the price enough.** The path-based timetable has no gap where the node-based one has 50%. Before adding a second-order price, write the linking constraints as tightly as the subunits allow.

**Merge and compete.** In routing, two customers who save by riding together do so inside one column, and the pricing problem already sees the saving. The second-order price matters where the interaction is between subunits: two vehicles and one passenger, two machines and one task, a yard and the car flow that uses its block (Chapter 3).

**Stages or items.** The dynamic program on the cumulative state takes the subunits as stages. It suits a few subunits that share many totals: machines, yards, facilities. Many identical vehicles suit the other way: routes as 0-1 items within $z_{UB}-z_{LR}(\mu)$ of the price, and a solver for the joint minimization. On RC101 the vehicle-stage dynamic program did not finish in 12 minutes; with routes as items the bound certifies it.

**Identical vehicles.** With identical vehicles every assignment has a twin, and a bound from prices alone can give two vehicles the same trips. Niu, Zhou and Tian (2018) split the variables so that each vehicle has its own multipliers; the second-order price reaches the same goal from the other side, by charging the pair that duplicates a trip.

# More to Know

**The cumulative service state.** The joint minimization of Section 1 need not be written as a matrix. The subunits choose their columns one after another and carry the cumulative use of each linking row, as the single traveler of Chapter 1 carried its time. The penalty is paid once, on the final state. The state network is that of Mahmoudi and Zhou (2016) for pickup and delivery, carried across vehicles as in Mahmoudi, Chen and Zhou (2016).

**Where it stops helping.** Where the pairwise costs are the objective itself, as in the quadratic assignment problem, the quadratic penalty is zero on every feasible plan, and the work falls to branching. On the Had instances of QAPLIB, branching on the facility whose least child bound is largest needs about a tenth of the nodes of a fixed order, or fewer, and neither rule proves Had18 within 900 seconds (the generated table `tab_qap`; the paper's Table 7).

# Summary

When subunits share a linking row, the square of its residual charges pairs of columns. The charge is positive for columns that load the row together and negative for columns that enter it from opposite sides (equations (1) to (3)). On two vehicles sharing a passenger and a road, the pairs lift the bound above its floor and certify the optimum at $\rho=8$, below the threshold 10. On two machines sharing seven tasks, the optimum differs from a stuck plan in both machines at once, so the minimum must be joint. On seven classic instances the formulation decides whether there is a gap at all, and where there is one the bound reaches the optimum at the threshold. On Solomon's instances the bound certifies 14 of the 15 with a gap; on Sioux Falls it proves all 10 six-vehicle instances; on the generalized assignment instances it halves the tree at a higher cost per node.

# Reference Notes

The four-customer VRPTW, labeling for shortest paths with resources, and branching on routes are in *Branch-and-Price* (Desrosiers, Lübbecke, Desaulniers and Gauthier 2026, Chapters 5 and 7). The Solomon instances are those of Solomon (1987); pricing follows Righini and Salani (2008) and Feillet et al. (2004), and route enumeration Baldacci, Christofides and Mingozzi (2008). The generalized assignment instances are from the OR-Library (Beasley 1990), with the branch-and-price of Savelsbergh (1997). The cumulative service state is that of Mahmoudi and Zhou (2016) and Mahmoudi, Chen and Zhou (2016). The alternating update of one vehicle at a time is that of Yao et al. (2019). Symmetry among identical vehicles is treated by Niu, Zhou and Tian (2018). The quadratic assignment instances are from QAPLIB. All numbers are from the paper, *Branch and Second-Order Pricing for Closing the Gap in Transportation Networks* (Version 8.10), Sections 4 and 6, and from the tables its experiments package generates from the run files.

# Exercises {-}

::: {.exercise n="1" sub="Two travelers"}
In Illustration 1, list the pairs whose priced cost is 14 and their times. Show that at $\rho=1$ the bound is 18, and that the threshold $\rho^*=4$ overstates the penalty needed. Which pair sets $\rho_{\min}$?
:::

::: {.exercise n="2" sub="A request served twice"}
Derive (2) from $x_p^2=x_p$ for 0-1 variables. What does the cross term charge if the passenger of Example 2 is picked up by both vehicles?
:::

::: {.exercise n="3" sub="The corrected task price"}
In Example 3, fix machine 0's column. Expand the penalty on the task rows and show that machine 1 faces the price $\mu_j+\rho(2m_j-1)$ for task $j$.
:::

::: {.exercise n="4" sub="Bigger bound, bigger cost"}
From Table 5, compute the seconds per node for most-fractional branching with and without the augmented bound. At what cost per joint minimization would the two rules take the same time?
:::

# Solutions {-}

::: {.solution n="1"}
1256 twice (cost 10, 30 units), 1256 with 13256 (cost 20, 25 units) and 13256 twice (cost 30, 20 units), each priced at 14. At $\rho=1$: 1256 twice is two units late and costs $14+1\cdot4=18$; the early pairs take their slack and cost 20 and 30; the pairs at 28 cost 18. The bound is 18. The threshold $(18-14)/1^2=4$ assumes a pair one unit late; the nearest late pair is two units late, so its square is 4 times larger. 1256 twice sets $\rho_{\min}=(18-14)/2^2=1$.
:::

::: {.solution n="2"}
$(x_p+x_{p'}-1)^2=x_p^2+x_{p'}^2+2x_px_{p'}-2x_p-2x_{p'}+1$, and with $x^2=x$ this is $2x_px_{p'}-x_p-x_{p'}+1$. Multiply by $\rho$. If both vehicles pick up the passenger, the cross term charges $2\rho$, which offsets twice the lowered price $\rho$ and leaves the plan $\rho$ above a plan with one pickup.
:::

::: {.solution n="3"}
For task $j$ the residual is $m_j+y_j-1$, with $y_j$ machine 1's choice. Its square, with $y_j^2=y_j$, is $(m_j-1)^2+(2m_j-1)\,y_j$. The first term does not depend on machine 1. The second adds $\rho(2m_j-1)$ to the price of task $j$ for machine 1.
:::

::: {.solution n="4"}
Most fractional: $4.5/88\approx0.051$ seconds per node. With the augmented bound: $22.2/41\approx0.54$ seconds per node, with 36 joint minimizations. The two rules take the same time if the 36 joint minimizations cost $4.5$ seconds less the pricing of 41 nodes; at about $0.051$ seconds per node for pricing, that is $(4.5-41\cdot0.051)/36\approx0.07$ seconds per joint minimization.
:::
