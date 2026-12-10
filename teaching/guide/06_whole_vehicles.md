# Lesson 6. Whole Vehicles

**Question.** Why does a gap remain when the LP already fixes every schedule?

**Paper.** Section 3.9; Example 6; Figure 6(d).
**Read first.** Hewitt and Lehuédé (2026), Example 1; Boland et al. (2017) on dynamic discretization discovery.
**Lab.** `python teaching/labs/lesson06_whole_vehicles.py` (18 numbers).

![Figure 6](../../paper/build/figs/fig05_examples_v6.png)

## The example

Example 6 is Example 1 of Hewitt and Lehuédé (2026). On the line a→b→c→d a vehicle costs 1 per segment and carries 1 unit. Shipments a→c, b→d and a→d of 0.75, 0.55 and 0.65 have windows of departure times. No two fit in one vehicle, so v = 7 vehicle-segments.

The time-expanded relaxation pays for loads instead of whole vehicles: 0.75 × 2 + 0.55 × 2 + 0.65 × 3 = 4.55, a gap of 2.45, 35% of v. Their three valid inequalities raise the bound to 6; enumerating consolidations, which shipments ride one vehicle, gives 7.

## The gap is rounding

A vehicle is bought whole, and no price on a load sees that. The root LP already fixes every shipment's schedule; there is nothing to branch on (Lesson 7, Table 15). The gap is the rounding of whole vehicles, and only a bound over whole choices can see it.

## The square in twentieths of a vehicle

The augmented bound works on the time-expanded form, with loads counted in twentieths of a vehicle (15, 11, 13 and a capacity of 20), so every residual is an integer. One G row per timed arc, 12 in all, says that the load is at most 20 per vehicle on the arc. In these units ρ\* = 2(7 − 4.55) = 4.9.

The bound is 6.1075 at ρ = 0.049, 1% of ρ\*, and reaches 7, with r = 0, from ρ\_v = 0.100: 1/49, or 2.04% of ρ\*. The joint minimum here enumerates the departure times, 3 × 3 × 20 = 180 choices. At scale it cannot.

## Consolidations and the menu

In the terms of Hewitt and Lehuédé, a consolidation on an arc is one entry of the menu "load on the timed arc → least cost" of Proposition 4(c) (Lesson 8a). The dynamic program builds that menu as it goes, one state per reachable load, so consolidations are never listed. Their relaxation over a subset of consolidations plays the role of merged states (Lemma M), and refining the rows whose penalty the merge understates (Algorithm 2, Lesson 8b) is the counterpart of refining time points in dynamic discretization discovery.

## Mike Hewitt's question: the unit of the miss

The unit of the miss is the common unit of the shipment sizes and the capacity. Tenths cannot be used here: 0.75 and 0.55 are not whole tenths. The lab counts the loads in fortieths instead. Measured in the unit of the miss, the threshold is always ρ\* = 2(v − z); expressed per whole vehicle it is divided by ε², as Section 3.9 says, since one unit of miss is then ε of a vehicle and costs ρε²/2. The smallest closing penalty does not simply follow, because every miss is counted again in the new unit (Lemma 1 divides by ‖r‖²) and the binding choice can change. The lab prints ρ\_v in fortieths beside 0.100 in twentieths.

## Exercise

9. Example 6: v = 7, z = 4.55, ρ\_v = 0.100. Give the threshold and the share ρ\_v/ρ\*.

## Common misunderstanding

"Branching will close it." Plain branch-and-bound needs 2,387 nodes on this example (Table 14). There is no fractional schedule to split; the bound must see whole vehicles.
