# Lesson 10. Open Questions

**Question.** Where has the bound not been computed yet, and what would a first computation need?

**Paper.** Sections 5.4 and 6; Table 13; the references below, all cited in the paper.
**Lab.** None. Nothing in this lesson has been computed; every item is open.

Lessons 1–9 compute the bound on six examples and two rail regions. Transportation has many more problems that share the paper's structure: several subunits, each with its own menu of columns, meeting on a few linking rows. In each, the rows are of the four kinds of Section 2.1: D (one column per subunit), E (each request once), G (inequality rows with an integer slack) and H (shared use). None of the problems below has been tried. They are left as open questions for readers.

## Problems open to the bound

| Problem | Subunits | Rows where they meet | A starting point in the paper's references |
| --- | --- | --- | --- |
| Single-track train timetabling | trains | meets and passes at sidings: shared use of a track segment | Zhou and Zhong (2007) |
| Transit service synchronization | lines or trips | transfers timed together | Wu, Lu, Wu and Zhou (2021) |
| Pickup and delivery, ride sharing | vehicles | each request once; capacity on board | Mahmoudi and Zhou (2016); Mahmoudi et al. (2019) |
| Vehicle routing with time windows | vehicles | each customer once | Yao et al. (2019), by ADMM |
| The RAS 2026 network, whole | yards and car flows | flow-to-block, volume and capacity rows | Li and Zhou (2026) |

Each row of the table names subunits and the rows where they meet; it does not claim the bound is strong there. Table 13 of the paper says how to start for two of these classes: for vehicle routing and pickup and delivery, keep no row exact at first and merge every customer row until the merge understates it.

## What a first computation needs

Every computation in Lessons 1–9 had the same four parts. A first computation on a new problem needs them too.

1. **An optimum or an incumbent.** v from a solver, or the best known t, to set ρ = 2(t − z).
2. **The LP prices.** One column generation run gives z and μ.
3. **The joint minimum at those prices.** Exact on small cases (Lessons 3–5), by the merged dynamic program on larger ones (Lessons 8a–8b).
4. **The three gap measures.** The original gap, the gap left and the gap closed, (4.1)–(4.3), with the incumbent named when v is unknown.

## Where the method may stop

Lesson 9 shows the limit on rail: the joint minimum grows with the commodities, and a layer of branching on a yard makes 2ⁿ children. A new problem should first be tried where few subunits meet on few rows. Vehicle routing is the hard case: every customer row joins all vehicles, and the paper does not claim the bound is cheap there.

## How to report a result

Report v or the incumbent, z, the bound at the ρ used, the three gap measures, and the time of the joint minimum. State which rows were kept exact and which were merged. A computation that does not close the gap is a result too.

## Common misunderstanding

"Every transportation problem with several vehicles fits." The bound helps where subunits interact on a few rows. Where every row joins every subunit, the joint minimum is as hard as the problem itself, and the bound gains nothing over a solver.
