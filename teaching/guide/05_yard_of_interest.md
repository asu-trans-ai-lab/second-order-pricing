# Lesson 5. A Yard of Interest

**Questions.** When do two car flows complement, and when do they compete? What is a track or a unit of line capacity worth?

**Paper.** Sections 3.5, 3.6 and 3.8; Examples 4 and 5; Figure 8; Tables 8 and 10; equation (3.3).
**Read first.** Barnhart, Jin and Vance (2000), Sections 2–3 and Appendix B.
**Lab.** `python teaching/labs/lesson05_yard_of_interest.py` (56 numbers).

![Figure 8](../../paper/build/figs/fig07_yard_b_v6.png)

## Blocking as subunits

A block is a group of cars classified together at one yard and carried together to another. Two kinds of subunit choose: car flow k chooses a block sequence p; yard i chooses a set S of outbound blocks, at most B(i) of them, so the track limit stays inside the yard's own columns. The linking rows (3.3) are:

- **forcing (G):** a block used by a car flow must be built;
- **minimum volume (G):** a built block must carry its minimum, m\_a cars;
- **cars transferred at a yard (H):** at most V(i), and a line segment's capacity, which counts every car whose trip covers it.

Table 10 of the paper matches Barnhart, Jin and Vance's rows one by one. A car flow is not split (RAS rule C1), so its columns are 0-1 and Proposition 2 applies.

## Example 4: the square restores what the formulation lost

Node O sends four car flows, to A (2 cars), B (1), C (3) and D (4); 25 columns. With a forcing row per car flow the first-order bound is 17 = v. With the aggregated row (2′) it is 10, a gap of 7, 41.2% of v. On the weak form the augmented bound closes the gap with a certificate from ρ = 12, 86% of the threshold 14.

## Example 5: build, merge, compete

The four-yard line a–b–c–d of the RAS 2026 data has every kind of row: nine D rows (six car flows, three yards), 23 linking rows, 23,040 joint choices. At normal demand z = 513,508 and v = 556,000, a gap of 7.6% of v. The LP builds half blocks below the minimum volume.

Take yard b and the three subunits that meet there (Figure 8): the yard's column y that builds block b→c; the car flow a→c's column p that is classified at b and leaves on b→c; the car flow b→c's column p′ that leaves b on the same block. In K, in multiples of ρ and in units of 50 cars:

- **build and use, complements:** K\_yp = −29 and K\_yp′ = −43. On the forcing and minimum-volume rows the yard and a car flow carry opposite signs, so building the block and using it pay less together than apart;
- **merge, two flows ride one block:** K\_pp′ = +12. The two flows carry the same sign on the minimum volume of b→c and on segment b–c;
- **compete, at double demand:** yard b cannot classify both flows, or segment b–c cannot carry both.

At fixed slack an entry of K is positive when two columns touch a row with coefficients of the same sign, and negative when the signs are opposite.

## The sign of K is about columns; Δ²V is about requests

Let V(S) be the optimum when the flows in S are served. The second difference

```latex
\Delta^2V_{ij}=V(i\text{ and }j)-V(i)-V(j)+V(\text{neither})
```

is about two requests after every column has adjusted. For a→c and b→c the four plan costs are 556,000 (both), 646,000 (a→c only), 628,000 (b→c only) and 599,500 (neither), so Δ²V = −118,500: the two flows complement. Serving either one makes the plan open the corridor b→c→d, with 800, 850 or 950 cars on b→c against its minimum of 700; once it is open the other rides it. As columns the same two flows have K\_pp′ = +12: the two numbers answer different questions and can disagree.

Table 8 of the paper reads Δ²V for three pairs at normal and double demand. The same pair can complement at one demand and compete at the other. Forcing and minimum-volume rows (G) make pairs complement; classification and segment capacity (H) make them compete.

**Clarke and Wright.** Their saving s\_ij = c\_i0 + c\_0j − c\_ij is −Δ²V\_ij, a quantity on two requests. In routing, two customers who save by riding together do so inside one column, where pricing sees them. In blocking, the yard that builds a block and the car flow that uses it sit in different subunits' columns, where only the square sees them.

## Where the certificate comes in blocking

In assignment, missing one task costs nothing at the prices, pc = L, and the certificate needs the whole threshold. In blocking the choices that cost L break forcing or minimum-volume rows by many units; the cheapest choice that misses by one unit, 50 cars, costs far more. With Lemma 1, ρ\_v = 2(556,000 − 529,843.4) = 52,313, 62% of ρ\* at normal demand, and 17% at double demand.

## The managerial reading

The readers' feedback of 8 December asked for the second-order report as the value of tracks and line capacity. Read K with the columns fixed: its negative entries pair a yard's choice of blocks with the car flows that ride them; its positive entries pair car flows that compete for the yard's tracks or a segment's capacity. They say which flows and which yard to study together.

## Exercise

8. Example 5: the plan costs 599,500 (neither flow required), 646,000 (a→c only), 628,000 (b→c only), 556,000 (both). Compute the mixed difference and say what it means.

## A question from railroad practice

The earlier Figure 8 said the two flows "make block b→c pay". The four plans show what happens instead: with neither flow served, yard b builds b→d; serving a→c, b→c or both makes yards b and c build the corridor. Ask students to read the figure's top panel before the K entries.
