# Lesson 4. Many Subunits

**Question.** Why is the joint minimum a quadratic assignment, and when is it easy?

**Paper.** Sections 3.1–3.4 and 3.7; Example 3; Figures 7 and 9; Tables 5–7; equations (3.1)–(3.2); Proposition 3.
**Read first.** Branch-and-Price book, Sections 4.7 and 6.5 (generalized assignment); Ahuja, Magnanti and Orlin (1993), Chapter 12.
**Lab.** `python teaching/labs/lesson04_many_subunits.py` (34 numbers).

![Figure 7](../../paper/build/figs/fig06_example3_qap_v6.png)

## Rows as maps

Column p of the master has its column in each of four row blocks: a 1 in D for its subunit; e\_p in E, the requests it serves; g\_p in G, its use of each limit; h\_p in H, the links or yards it occupies. Its column in the linking rows is a\_p = (e\_p, g\_p). Table 5 of the paper reads the four maps on Examples 3 to 6. A capacity kept inside a column, such as a machine's, is not a row: it shapes the subunit's own network, as the time limit did in the time-space form.

## The bound splits, the gap stays

Fix the prices. Every term of the Lagrangian is a sum over columns, so L(μ) splits: each subunit finds its cheapest column on its own network. In generalized assignment a machine's pricing problem is a knapsack with the task prices.

Example 3, the instance c0207, has two machines and seven tasks, with 70 and 73 columns. The assignment LP gives 87.9, the column bound z = 89.5, and v = 91: a gap of 1.6% of v. What the prices cannot see is two machines' columns meeting on one task row.

## Proposition 3: the square ties subunits

Let column p of machine 0 and column p′ of machine 1 both contain task t. On 0-1 choices the task row gives

```latex
\tfrac{\rho}{2}\,(x_p+x_{p'}-1)^2=\rho\,x_px_{p'}-\tfrac{\rho}{2}\,(x_p+x_{p'})+\tfrac{\rho}{2}.
```

The own terms shift the task's price by −ρ/2; the pair term is paid only when both columns are chosen. Summed over the tasks, K\_pp′ = ρ|p ∩ p′|. In general (3.2),

```latex
K_{pp'}=\rho\,a_p^{\top}a_{p'}+h_p^{\top}W\,h_{p'} ,
```

and in matrix form K = ρDᵀD + ρEᵀE + ρGᵀG + ρHᵀH + HᵀWH (Table 6). Equality rows give K ≥ 0: sharing. Inequality rows give either sign. On 0-1 equality rows every gain above z comes from pairs; on a weighted row, like Example 1's time limit, the own term alone can raise the bound.

## Read K as a quadratic assignment

The machines are the facilities of a QAP; the columns are the places a facility may take; K\_pp′ is the cost of the pair of placements (Figure 7). Koopmans and Beckmann (1957) place n facilities on n locations, one per location, and pay flow × distance; Lawler (1963) allows any pair cost. The joint minimum is Lawler's form without the one-to-one rule (Table 7).

With machine 0 fixed at column p, machine 1 sees the price of task t corrected to μ\_t + ρ(m\_t − ½), where m\_t = 1 if p does t: one knapsack. With two subunits the joint minimum is exact by enumerating one machine's columns, one knapsack each. With three or more the pairs multiply.

**Why a move by one subunit stops short.** Start from the pair {1, 2, 5} and {0, 3, 6}, which leaves task 4 empty, worth 91.5 at the LP prices with ρ = 4. Moving machine 0 alone to its optimal column gives 97; moving machine 1 alone gives 93.5. No move by one machine alone goes below 91.5, and only the two moving together reach 91. The lab finds three single moves that tie at 91.5; none is lower. This is why ADMM, one vehicle at a time on the same squared rows, gives an upper estimate and never a bound.

## The bound on Example 3

The threshold is ρ\* = 2(91 − 89.5) = 3. At the LP prices the bound is 89.5 + ρ/2 up to ρ = 3, where it reaches 91: Example 3 sits on the floor of Lemma 2. At ρ = 4 its minimizer has r = 0, a certificate at the root.

![Figure 9](../../paper/build/figs/fig08_state_network_v6.png)

Figure 9 previews Lesson 8a: the joint minimum as a shortest path. A node holds the count of each task 0 to 6 after the subunits so far; an arc costs the column's cost; the final arc pays the square. The least path, 91, takes {1, 2, 6} and {0, 3, 4, 5}.

## Why the QAP is the hard end and blocking is not

In the QAP every pair of placements interacts. In blocking a pair interacts only through a row of one yard or one segment, so K splits by yard and the hardness stays inside a yard (Lesson 8a).

## Exercise

7. On 0-1 variables the pair identity (3.1) reads (ρ/2)(x\_p + x\_p′ − 1)² = ρx\_px\_p′ − (ρ/2)(x\_p + x\_p′) + ρ/2. Check it on the four corners of (x\_p, x\_p′).

## Common misunderstanding

"The pair terms are cuts." No row is added to the master. K lives only in the joint minimum, at the master's prices. A subset-row cut carries a pair or triple of columns as a linear row with its own price (Section 4.1).
