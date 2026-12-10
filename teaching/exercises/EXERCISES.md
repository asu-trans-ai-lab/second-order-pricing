# Exercises

Every exercise can be done by hand with Table 1 of the paper open: the nine paths of Example 1 with cost and time. Every answer is a number in the paper or arithmetic on its numbers, and the lab of the lesson prints it. Answers are in [ANSWERS.md](ANSWERS.md).

| # | Lesson | Lab that prints the answer |
| --- | --- | --- |
| 1–3 | 1 | `lesson01_one_price.py` |
| 4, 5 | 2 | `lesson02_square_the_miss.py` |
| 4a, 4b | 2b | `lesson02b_choosing_rho.py` |
| 12, 13 | 2c | `lesson02c_proof_steps.py` |
| 6 | 3 | `lesson03_two_subunits.py` |
| 7 | 4 | `lesson04_many_subunits.py` |
| 8 | 5 | `lesson05_yard_of_interest.py` |
| 9 | 6 | `lesson06_whole_vehicles.py` |
| 10, 11 | 8b | `lesson08b_refine_and_certify.py` |

**1.** From Table 1, compute L(μ) = min over paths of c\_p + μ(t\_p − 14) at μ = 0, 1, 2, 3, 4. Which price is best, and what is z?

**2.** Mix 0.8 of path a with 0.2 of path b. What are the time and the cost of the mixture?

**3.** Split the gap at μ = 2 for the optimal path c (time 13, one minute of room) into the price of the room left and the distance from the cheapest path, (2.5).

**4.** Show that the augmented bound at μ = 2 is min{7 + ρ/2, 13}, and give ρ\*.

**4a. Choosing ρ without knowing v.** Take the incumbent t = 14 (path 1-2-4-5-6) and start at ρ = 1, where the joint minimum is path a (priced cost 7, ‖r‖² = 1). Take the Newton step ρ = 2(t − pc)/‖r‖² and solve again.

**4b.** Double ρ from 1, with no incumbent. At which ρ does the bound first reach 13?

**5.** At ρ = 6 on Example 1, give the original gap, the gap left and the gap closed, and check (4.4).

**6.** Example 2: v = 28, z = 18, and the bound is 18, 22, 24, 25 at ρ = 0, 4, 8, 10. Give the threshold, the gap closed at each ρ, and the floor ρ/ρ\* at each.

**7.** On 0-1 variables the pair identity (3.1) reads (ρ/2)(x\_p + x\_p′ − 1)² = ρx\_px\_p′ − (ρ/2)(x\_p + x\_p′) + ρ/2. Check it on the four corners of (x\_p, x\_p′).

**8.** Example 5: the plan costs 599,500 (neither flow required), 646,000 (a→c only), 628,000 (b→c only), 556,000 (both). Compute the mixed difference, and say what it means.

**9.** Example 6: v = 7, z = 4.55, ρ\_v = 0.100. Give the threshold and the share ρ\_v/ρ\*.

**10. The nine-path tie.** μ = 2, t = 15, ρ = 16, the time row merged into one cell holding uses 10 to 15. Paths a (use 15) and b (use 10) tie at priced cost 7, and the back-track returns b. The time row's penalty beyond its price is h(n) = 2(14 − n) for n ≤ 14 and h(15) = 8; Δ is h at the back-tracked use minus the least h over the cell. What did the old stop test report, and what does Δ say?

**11. The forcing row.** μ = 0, L = 5, t = 6, ρ = 2. A route using two unbuilt blocks costs 5; a later yard builds both at cost 0. Should the route be pruned part way?

**12. Step 2 by hand.** At μ = 2 and ρ = 4, give the left side c + μr + (ρ/2)r² and the right side L + ρ/2 of Step 2 for path a (late by one minute) and path 1-3-4-6 (late by three). On which path does the bound sit?

**13. The bowl at ρ = 4.** The bowl of Figure 4 has height 5x\_a + 13x\_c + 7(1 − x\_a − x\_c) + 2g⁺ + (ρ/2)(g⁺)² + (ρ/2)d², with g = x\_a − x\_c and d = x\_a + x\_c − 1. At ρ = 4, give its value at none, a, c, and a and c, and the bound read at the 0-1 points.
