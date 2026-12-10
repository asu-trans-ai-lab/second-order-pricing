# Teaching Guide: Branch and Second-Order Pricing for Closing the Gap

This guide teaches one idea of the paper (Version 6.4, in `paper/`): a price sees one subunit at a time, and the square of the miss sees how subunits meet. It follows the paper section by section in 13 lessons. Each lesson has one question, one small example, one figure of the paper, one lab script and a check against the paper's numbers; Lesson 10, open questions, has no lab.

Every number in this guide is printed by a lab. One command checks all of them:

```
python -m teaching.check_all
```

It runs the 12 labs and the dashboard's check in about 155 seconds and ends with `624 numbers checked ... all match Version 6.4 of the paper.` Lesson 9 fetches the RAS 2026 data once (about 17 MB, from GitHub).

**Start with the tour.** `dashboard/index.html` opens on second-order pricing in 7 screens, for readers in OR, OM and transportation science: one picture, one knob, Examples 1 and 2, the proof, then merged states and the paper's cases. Its eight tabs below follow the lessons.

## Who it is for

- Graduate students who know linear programming duality, shortest paths and the idea of column generation. They read the Branch-and-Price book (Desrosiers, Lübbecke, Desaulniers and Gauthier 2026, open access) or Ahuja, Magnanti and Orlin (1993) alongside.
- Branch-and-price researchers who want to see where the bound enters their own code (Lesson 7, with Figure 1 and "At a node" in Section 2.5 of the paper).
- Railroad and freight planners, who meet the method through blocking (Lessons 5 and 9) and service network design (Lesson 6).

Python: reading a function and running a script. No nonlinear optimization is assumed.

## The lessons

| Lesson | Question | Paper | Lab | Time |
| --- | --- | --- | --- | --- |
| [1 One price, one path](01_one_price.md) | Why does a price stop at z = 7 when v = 13? | 2.1–2.3; Fig. 2; Table 1 | `lesson01_one_price.py` | 60 min |
| [2 Square the miss](02_square_the_miss.md) | Why does the square close the gap at ρ* = 12, and only on whole numbers? | 2.4–2.6; Figs. 3–4; Table 2; box (4.1)–(4.4) | `lesson02_square_the_miss.py` | 75 min |
| [2b Choosing ρ](02b_choosing_rho.md) | How is ρ picked when v is unknown? | 2.5 "At a node"; Lemmas 1–2; Table 11 | `lesson02b_choosing_rho.py` | 45 min |
| [2c The proof, step by step](02c_proof_step_by_step.md) | Why is the bound exact once ρ ≥ 2(v − L), and where do integers enter? | 2.5; Props. 1–2, Steps 1–3; Table 2 | `lesson02c_proof_steps.py` | 45 min |
| [3 Two subunits meet](03_two_subunits.md) | What does a pair cost say that two prices cannot? | 2.7; Fig. 5; Tables 3–4 | `lesson03_two_subunits.py` | 60 min |
| [4 Many subunits](04_many_subunits.md) | Why is the joint minimum a quadratic assignment, and when is it easy? | 3.1–3.4, 3.7; Figs. 7, 9; Tables 5–7 | `lesson04_many_subunits.py` | 75 min |
| [5 A yard of interest](05_yard_of_interest.md) | When do two car flows complement, and when do they compete? | 3.5, 3.6, 3.8; Fig. 8; Tables 8, 10 | `lesson05_yard_of_interest.py` | 75 min |
| [6 Whole vehicles](06_whole_vehicles.md) | Why does a gap remain when the LP already fixes every schedule? | 3.9; Fig. 6 | `lesson06_whole_vehicles.py` | 45 min |
| [7 Seven ways](07_seven_ways.md) | How much of the gap does each of seven ways close? | 4.1–4.3, 6.1; Figs. 10–11; Tables 14–15 | `lesson07_seven_ways.py` | 60 min |
| [8a Merged states give a bound](08a_merged_states.md) | Which rows can be merged without losing the bound? | 5.1–5.3; Fig. 9; Table 12; Lemma M(a) | `lesson08a_merged_states.py` | 60 min |
| [8b Refine and certify](08b_refine_and_certify.md) | Where must a merge be refined, and when does a node close? | 5.2 Lemma M(b)–(c), Algorithm 2; 6.3; Table 18 | `lesson08b_refine_and_certify.py` | 75 min |
| [9 At regional scale](09_regional_scale.md) | What does branching on a yard cost, and where does the method stop? | 6.2; Figs. 12–13; Tables 16–17 | `lesson09_regional_scale.py` | 60 min |
| [10 Open questions](10_open_questions.md) | Where has the bound not been computed yet? | 5.4, 6; Table 13 | none | 30 min |

Run a lab from the repository root: `python teaching/labs/lesson01_one_price.py`. Each prints the paper's value beside the computed one, one line per number, and ends with `Lesson 1: all 53 numbers match the paper`.

**Course plans.** A one-week short course takes Lessons 1, 2, 2b, 3, 4 and 7. A semester seminar takes all 13 in order. A rail audience can start at Lesson 5 after Lessons 1 and 2.

**Exercises.** `teaching/exercises/EXERCISES.md` has 15 exercises (1–13, 4a, 4b), each checkable by hand with Table 1 of the paper open; `ANSWERS.md` has the answers, and every answer is printed by the lab of its lesson.

## The one idea

A price charges each column for its own use of a row. The priced cost of two columns is the sum of their priced costs, so a price cannot see what two columns do together. A square on the row's miss charges the pair:

```latex
\tfrac{\rho}{2}\,(x_p+x_{p'}-1)^2=\rho\,x_px_{p'}-\tfrac{\rho}{2}\,(x_p+x_{p'})+\tfrac{\rho}{2}
```

on 0-1 variables, equation (3.1) of the paper. The term ρx\_px\_p′ is paid only when both columns are chosen. On a mixture of columns the square averages out and the bound stays at the linear bound z; on whole choices it cannot, and with integer data a miss costs at least ρ/2. So a finite penalty, ρ\* = 2(v − z), closes the gap, and a choice that misses nothing is optimal. Lessons 1–2c teach this on one path; Lessons 3–6 add subunits; Lessons 7–9 measure it and compute it; Lesson 10 lists where it has not been tried.

A sentence to repeat: the method does not make a hard problem easy; where subunits interact on a few rows, it sees what prices cannot.

## Symbols

The guide uses the paper's symbols. Desrosiers et al. (2026) write λ for the master variables and π for the prices.

| Symbol | Meaning |
| --- | --- |
| x\_p | 0-1 choice of column p; in the LP, its share |
| D, E, G, H | rows: one column per subunit; each request once; inequality rows with integer slack; shared use h = Hx |
| a\_p | column p's coefficients in the E and G rows |
| μ | prices of the linking rows |
| L(μ), z | Lagrangian bound at μ; first-order bound, L at the best prices |
| v, t | optimum; incumbent |
| r = Ax + s − b | residual, with an integer slack s ≥ 0 on the G rows |
| q\_ρ(μ) | augmented bound (1.1) |
| ρ, ρ\*, ρ\_v | penalty; threshold 2(v − L(μ)); smallest closing penalty (Lemma 1) |
| K | matrix of pair costs (Proposition 3) |
| G0, G(B), GC(B) | original gap, gap left, gap closed (4.1)–(4.3) |

## Reading map: the two books against the paper

The paper's Example 1 is the Branch-and-Price book's time-constrained shortest path problem (TCSPP): node 1 to node 6, time at most 14. Desrosiers took it from Ahuja, Magnanti and Orlin (1993, Chapter 16) for a column generation school in Buenos Aires in 2004 (book, notes to Section 3.5, p. 161). A student meets the same network in three places, and each lesson starts from what the books already did with it.

| Paper (V6.4) | Branch-and-Price book (2026) | AMO (1993) | What the student brings, what is new |
| --- | --- | --- | --- |
| 1, Fig. 1; 2.5 "At a node": where the bound enters a node | 2.1 column generation algorithm; 7 branch-price-and-cut; 7.6 implementation | — | Brings: master → pricing → branching. New: one more bound at the same prices |
| 2.1–2.3: three forms, first-order bound | 3.5 TCSPP (compact, extended, column generation); 4.7 TCSPP reformulations, time bounding | 16 Lagrangian relaxation (Fig. 16.1) | Brings: L(μ), z = 7, v = 13. New: the gap split into the price of the room left and the distance from the cheapest path |
| 2.3: dual view, subgradient, stabilization | 6.1 row generation, Illustrations 1–2; 6.2 Lagrangian relaxation, Illustrations 3–7; 6.4 stabilized column generation | 16 subgradient optimization | Brings: the dual function and its kink at μ = 2. New: a proximal term returns to z; the square over 0-1 columns does not |
| 2.4–2.5: augmented bound, threshold, certificate | 4.2 integer pricing, Illustration 5; 4.5 non-linear encoding functions, Illustration 6 | 16 | Brings: a non-linear cost can ride on a column. New: x² = x makes the square a column cost; ρ\* from whole-number misses |
| 2.6–2.7: integer points cannot mix; two vehicles | 4.3 integrality property; 4.4 block-diagonal structure | 12 assignments | Brings: why the LP mixes columns. New: the bowl over the 0-1 corners; a pair cost |
| 3.1–3.5: many subunits, K, a yard of interest | 4.4; 4.7 and 6.5 generalized assignment | 12; 17 multicommodity flows | Brings: one convexity row per subunit. New: K = ρa\_pᵀa\_p′, its signs |
| 3.6–3.9: threshold with many subunits, cumulative service state | 5.1–5.2 VRPTW, ESPPRC labeling; 5.3 pickup and delivery | 4–5 label setting and correcting | Brings: labels and resource extension. New: the state carries the cumulative use of the linking rows across subunits |
| 4: seven ways, three measures | 6.3–6.4 dual-optimal inequalities, stabilization; 7.2 cutting planes; 7.3 branching; 7.6 primal heuristics | 16 | Brings: cuts, branching, better prices. New: one table of gap left and gap closed for all seven |
| 5: smart merge dynamic programming, Algorithm 2 | 5.1 ng-relaxation; 7.5 arc-flow fixing (p. 493) and column enumeration of Baldacci et al. 2008 (pp. 499–500) | 4–5 | Brings: state-space and decremental relaxation. New: merged cells keep the least value, so the merged program is a lower bound |
| 6: results; branching on a yard | 7.3 branching (Ryan–Foster, inter-task); 7.7 TCSPP example | — | Brings: branching on a fractional column. New: one child per column of one subunit |

Outside the two books, each lesson names the one paper it rests on: Bertsekas (1982) for the method of multipliers, Boland and Eberhard (2015) for the exact penalty, Mahmoudi and Zhou (2016) for the cumulative state, Barnhart, Jin and Vance (2000) for blocking, Hewitt and Lehuédé (2026) for Example 6, Christofides, Mingozzi and Toth (1981) and Righini and Salani (2008) for state-space relaxation, Bertsekas (2019) for aggregation and rollout, and Tsitsiklis and Van Roy (1996) for the error bound of hard aggregation in Lemma M(b).

## What readers asked, and where the lessons answer

The questions of a simulated Transportation Science panel, of an external review of Version 5 and of the readers' feedback of 8 December 2026 are the questions a careful student will ask. Each became a teaching item.

| Reader | Asked | Lesson |
| --- | --- | --- |
| Mike Hewitt (service network design, dynamic discretization discovery) | How does the bound relate to consolidations and to DDD? | 6: count the loads in a finer unit and watch ρ\_v |
| A branch-price-and-cut reviewer | The bound needs an exact joint minimum at every node | 7: place the bound in one node, step by step |
| Natashia Boland (exact augmented Lagrangian duality) | The prices are never updated | 2b: open lab, the multiplier update μ ← μ + ρr (not yet tried in the paper) |
| Roberto Baldacci (state-space relaxation, route enumeration) | Lemma M is state-space relaxation; the pool rule | 8b: the pool of Example 1 at t − L |
| Cynthia Barnhart (railroad blocking) | The yard of interest is what practice will use | 5: the four plan costs and the second difference |
| Dimitri Bertsekas (dynamic programming, aggregation, rollout) | A beam search is not a rollout; claim nothing for the incumbent | 8a: least-value against average-value aggregation |
| The editor of Transportation Science | A solver supplies v; say what each way computed | 9: one column ours, one HiGHS |
| External review of Version 5 | Stop only when a bound meets a feasible cost; refine where the merge understates | 8b: Exercises 10 and 11 |
| Railroad blocking group, 8 December | Add the square row by row, by complementary slackness | 8b: Δ = μ × slack on Exercise 10 |

## What is not taught here

Anything the paper marks "not yet verified" stays out of the lessons. The national RAS run stays out: the paper has not computed it. Branch-and-bound itself is not taught; the book does that.
