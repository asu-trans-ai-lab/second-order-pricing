# Lesson 3. Two Subunits Meet

**Question.** What does a pair cost say that two prices cannot?

**Paper.** Section 2.7; Example 2; Figure 5; Tables 3–4.
**Read first.** Branch-and-Price book, Section 4.4 (block-diagonal structure, identical subproblems).
**Lab.** `python teaching/labs/lesson03_two_subunits.py` (41 numbers). The example's code is `experiments/transition.py`.

![Figure 5](../../paper/build/figs/fig04_example2_v6.png)

## The example

Two vehicles leave node 1 for node 6 on the network of Example 1, each within 14 minutes. A passenger waits at node 4 to be picked up by one of them. Arc (2, 4) is a narrow road: when both vehicles use it, the second adds 4 to the cost. A column is a path, with the passenger on board or not when the path passes node 4: 15 columns per vehicle, the nine paths and six more with the passenger.

Every kind of row appears (Table 3): D, one column per vehicle; E, the passenger picked up exactly once; G, each vehicle's time; H, the vehicles on arc (2, 4), with cost f(h) = 4 max{0, h − 1}.

## Prices split by vehicle

Column generation stops at z = 18. In one optimal LP solution each vehicle takes half of 1-2-4-6 with the passenger and half of b without her (Figure 5a). The passenger is picked up ½ + ½ times, the narrow road carries one vehicle in all, and nothing extra is paid. The prices are 2 per minute on each time row and 4 for picking up the passenger. At these prices each vehicle prices its own network alone: the first-order bound splits by vehicle.

## The optimum

One vehicle takes c and picks up the passenger; the other takes b; v = 28. Without the narrow road both would take c, at 26; with it, the second vehicle on arc (2, 4) adds 4, and 30 > 28. The gap is 10, 35.7% of v, and ρ\* = 20.

## The square

At the same prices the augmented bound is 18, 22, 24 and 25 at ρ = 0, 4, 8 and 10, and 28 from ρ = 16. For 0 < ρ < 16 the cheapest pair is path a without the passenger, one minute late, and path c with her, column costs 5 + 13. Above 16 the only minimizers are the optimal plan and its mirror image, both with r = 0: a certificate below the threshold 20. So ρ\_v = 16, 80% of ρ\*, and the bound runs above the floor of Lemma 2.

## Pair costs

Expand the squares on 0-1 choices as in Lesson 2. The square leaves a cost on each column and a cost on each pair of columns of different vehicles:

- the passenger row: if V1's column p and V2's column p′ both pick her up, (ρ/2)(x\_p + x\_p′ − 1)² = ρx\_px\_p′ − (ρ/2)(x\_p + x\_p′) + ρ/2, and the pair pays ρ;
- the road: f(h₁ + h₂) = 4h₁h₂ plus own terms for h₁, h₂ ∈ {0, 1}, and the pair pays 4;
- the time rows belong to one vehicle each and give no pair term.

| V1's column | V2's column | passenger row (E) | road (H) | K\_pp′ |
| --- | --- | --- | --- | --- |
| c, passenger | c, passenger | ρ | 4 | ρ + 4 |
| c, passenger | c | 0 | 4 | 4 |
| c, passenger | 1-3-4-6, passenger | ρ | 0 | ρ |
| c, passenger | b | 0 | 0 | 0 |

Choosing one column per vehicle, with a cost on each column and a cost on each pair, is a quadratic assignment: the joint minimum no longer splits by vehicle. Here both entries are positive, because the two vehicles compete for one passenger and share one road. In Lesson 5 the entries take both signs.

## What two prices cannot say

A price of 4 on the passenger row charges each vehicle 4 for picking her up, whether or not the other also does. The pair cost ρ is paid only when both do. A price on the road would charge each vehicle for using it; the pair cost 4 is paid only when both use it. Prices see one column at a time; K sees two.

## Exercise

6. Example 2: v = 28, z = 18, and the bound is 18, 22, 24, 25 at ρ = 0, 4, 8, 10. Give the threshold, the gap closed at each ρ, and the floor ρ/ρ\* at each.

## Readers' note

The LP has other optimal prices, which raise the pickup price and price the narrow road by the same amount; the augmented bounds above do not change (Section 2.7). If a student's solver returns different prices, the lab still checks the bounds.
