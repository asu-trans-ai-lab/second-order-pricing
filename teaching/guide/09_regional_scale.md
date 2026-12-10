# Lesson 9. At Regional Scale

**Question.** What does branching on a yard cost, and where does the method stop?

**Paper.** Section 6.2; Figures 12–13; Tables 16–17.
**Read first.** Branch-and-Price book, Section 7.3 (branching); the RAS 2026 data description (Li and Zhou 2026, release v2.1).
**Lab.** `python teaching/labs/lesson09_regional_scale.py` (55 numbers, about 20 seconds). It fetches the RAS 2026 data once and runs `experiments/ras_small.py` on two regions.

![Figure 13](../../paper/build/figs/fig12_ras_regions_v6.png)

## Two ways

The RAS 2026 network is solved two ways (Figure 12). Way 1 is the yardstick: HiGHS runs branch-and-cut on the whole 0-1 program and returns v. Way 2 is ours and calls no mixed-integer solver: one LP, the master LP, gives z and the prices μ; the joint minimum is computed exactly by our own search; when the root leaves a gap the tree branches on a yard of interest, one layer at a time.

The editor's question was what the main text should carry when the method calls no solver yet a solver supplies v. The answer is in the columns of Table 16: one says what our search computed, one what HiGHS computed.

## The joint minimum without a solver

Once every commodity has its sequence, the blocks separate: a block's forcing rows and its minimum-volume row involve only that block and the sequences on it, so whether to build it is a comparison of two numbers. The yard row B(i) is slack in both regions; the script checks this. So the search runs over the commodities alone. At a node it adds the cost of the commodities fixed so far, the least cost of the rest, and for each block and hub the least value its rows can still take, read at the lowest activity the remaining commodities can reach.

## Two regions of five yards

Alabama and Georgia (Auburn, Boyles, FR, Union City and Brosnan) has 10 commodities, 35 sequences and 20 blocks; Georgia with northeast Florida has 12, 42 and 19. Each joint minimum takes at most 219 search nodes. In Alabama and Georgia the root leaves 4.05% of v at 1% of ρ\* and 0.13% at 50%; ρ\_v is 51.6% of ρ\*. In Georgia and northeast Florida a certificate comes at 10% of ρ\*.

## Branching on a yard of interest

The yard of interest is the free yard whose blocks the node's LP splits most. Its children are the block sets the yard may build, 2^n of them for n candidate blocks. Each child is re-priced by its own LP and bounded by the larger of that LP and its augmented bound at the root's penalty; a child that reaches v is closed. Three layers close both regions at 1% of ρ\* (Table 17), with 65 and 49 LPs in all. In Alabama and Georgia the first layer, at Brosnan, leaves the root's gap, because its two open children keep the root's bound; the re-priced second layer lowers it.

## Where it explodes

Both steps grow fast with size. The search runs over the commodities, 10 and 12 here against 72 to 151 in the regions of the RAS 2026 data and 1,519 in the nation. A layer makes 2^n children, 16 here against 8,192 at a Southeast yard with 13 blocks. At those sizes the joint minimum needs the yard split of Proposition 4(c). A first split by block already bounds Southeast without a solver: it closes 38.9% of the gap at 1% of ρ\* and 62.8% at 50%, below the 44% and 100% of the exact joint minimum, because it loosens the tie at hubs (`experiments/ras_free.py`, about 75 seconds; not part of the lab). Way 1 solves the regions but not the nation within an hour; a national run of way 2 waits for the yard split, not yet computed.

## The limits, said plainly

The joint minimum is a quadratic assignment, hard in general. In the shortest-path and assignment examples the bound sits on the floor, so the whole threshold is needed. So far it has been computed only up to regional sizes. Ask students to say these three before they say what the method does.

## Exercise

From Table 17, count the LPs of each region: one at the root and one per child.
