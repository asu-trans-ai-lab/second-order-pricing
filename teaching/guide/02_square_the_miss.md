# Lesson 2. Square the Miss

**Question.** Why does the square close the gap at ρ\* = 2(v − z) = 12, and only on whole numbers?

**Paper.** Sections 2.4–2.6; Figures 3–4; Table 2; equations (2.6)–(2.13); and, in a box, the three gap measures (4.1)–(4.4).
**Read first.** Branch-and-Price book, Section 4.5, Illustration 6 (a non-linear cost on the TCSPP) and Section 4.2, Illustration 5; Boland and Eberhard (2015).
**Lab.** `python teaching/labs/lesson02_square_the_miss.py` (58 numbers).
**Play.** The dashboard (`dashboard/index.html`): screens 2 and 3 of the 7, and the tabs "Square the miss" and "The bowl".

![Figure 3](../../paper/build/figs/fig02_threshold_v6.png)

## Keep the price, add the square

With an integer slack s ≥ 0 and the residual r = t\_p + s − 14,

```latex
q_\rho(\mu)=\min_{p,\;s\in\mathbb Z_{\ge 0}}\; c_p+\mu\, r+\tfrac{\rho}{2}\,r^{2}.
```

The slack is chosen in the minimum, so room is never penalized; a late path pays for every minute. Because the slack is a whole number, so is r, and one minute late costs at least ρ/2.

On 0-1 choices the square needs no new variable: (x − a)² = (1 − 2a)x + a² because x² = x. With one path chosen, the square of the time row becomes a cost on each column, its own miss squared (2.8). A mixture has no such identity.

## The bound on Example 1

At the LP price μ = 2, path a pays 5 + 2 × 1 + ρ/2 = 7 + ρ/2. Path c pays 13 once ρ ≥ 4. No other path pays less. So

```latex
q_\rho(2)=\min\{\,7+\rho/2,\;13\,\}.
```

It is 7, 9, 12 and 13 at ρ = 0, 4, 10 and 12. The bound rises from the linear bound to the optimum over the same nine columns.

## The proof in three steps

Proposition 1: for every price and penalty, L(μ) ≤ q\_ρ(μ) ≤ v, and q does not decrease in ρ. Proposition 2 rests on three facts (Table 2 shows them on Example 1):

1. **A miss is at least one unit.** A and b are integer, x is 0-1, s is integer, so every r\_i is an integer, and r ≠ 0 means ‖r‖² ≥ 1.
2. **A miss pays at least ρ/2 above L.** The priced cost of any choice is at least L(μ); the square adds at least ρ/2.
3. **At twice the gap no miss is cheaper than the optimum.** If ρ ≥ 2[v − L(μ)], every choice that misses is worth at least v.

So at ρ\* = 2(v − L(μ)) the bound equals v, and a minimizer with r = 0 is optimal: a certificate. The factor 2 comes from the ½ in front of the square and cannot be lowered in general: path a has priced cost 7 and misses by one minute, so for ρ < 12 it is worth less than 13.

Step 1 is the only place integers enter. Where a miss can be as small as one likes, with continuous variables, the square may leave a gap at every finite ρ (Feizollahi, Ahmed and Sun 2017).

## Why the bound rises: integer points cannot mix

For a mixture with shares x\_p and average use ā,

```latex
\sum_{p}x_p\,\tfrac{\rho}{2}\|a_p-b\|^{2}-\tfrac{\rho}{2}\|\bar a-b\|^{2}=\tfrac{\rho}{2}\sum_{p}x_p\|a_p-\bar a\|^{2}\;\ge\;0 .
```

The difference is ρ/2 times a variance. On Example 1 the LP mixes 0.8 a and 0.2 b; read as an equality the difference is 2ρ, ρ/2 times the variance of the time, 4. Read as the inequality it is, b's spare minutes are not charged and the difference is 0.4ρ. The mixture itself misses by 0 and is worth 7 at every ρ: over mixtures the bound stays at z. Figure 4 follows this in six panels, ending in the bowl over the 0-1 corners.

**A caution.** At a fixed price the order can fail: at μ = 0 and ρ = 1, q = 5.5 < z = 7. So a node uses max{z, q\_ρ(μ\*)} at the LP prices μ\*, which also give the smallest threshold, 12 against 20 at μ = 0.

## Reading Figure 4

Figure 4 of the paper follows the bound in six panels. Panels 1 to 4 are a staircase of cost against minutes late: the price draws a line under the paths, and the square bends that line into a curve that rests on one path. Panels 5 and 6 are the bowl, and they need a slower reading.

The floor of the bowl holds two shares: x\_a of path a and x\_c of path c. The height is the value of the mixture:

```latex
5x_a+13x_c+7\,(1-x_a-x_c)+2g^{+}+\tfrac{\rho}{2}(g^{+})^{2}+\tfrac{\rho}{2}d^{2},\qquad g=x_a-x_c,\quad d=x_a+x_c-1 .
```

The term g⁺ is the time row's lateness, charged at the price 2 only when positive. The row "one path", d = 0, is a D row that the master keeps; it is priced at 7 and squared only so that mixtures off it can be drawn. Read the bowl in three steps.

1. **The 0-1 points.** At the four corners (none, a, c, a and c) the height is the worth of that choice with its whole slack. The bound is the lowest corner that chooses one path.
2. **The bottom.** The lowest point of the bowl is a mixture of a and c, below the bound. Over the convex hull the bound would stay low, the case of Contesse and Guignard (1995).
3. **The ring.** The level set at the bound's height is a ring. At ρ = 14 it passes through c, and a lies above it: read only at the 0-1 points, the bound is c's value, the case of Boland and Eberhard (2015).

The dashboard's tab "The bowl" draws the same bowl from above for any ρ. Exercise 13 (Lesson 2c) reads the corners at ρ = 4.

## Box: how the gap is measured

Let v be the optimum, z the LP bound and B any bound with z ≤ B ≤ v.

| Measure | Formula | Example 1 at ρ = 6 (B = 10) |
| --- | --- | --- |
| original gap (4.1) | G0 = (v − z)/v | 46.2% |
| gap left (4.2) | G(B) = (v − B)/v | 23.1% |
| gap closed (4.3) | GC(B) = (B − z)/(v − z) | 50% |

They are tied by G(B) = G0 [1 − GC(B)] (4.4). The gap to v before and after are the main measures, as traffic assignment reports a relative gap; the gap closed only changes the denominator. When v is unknown, the best incumbent takes its place and is named.

## What is new against the books

The book puts a non-linear cost on a column (Illustration 6). The method of multipliers (Bertsekas 1982) adds the same square over continuous variables, and over mixtures of columns it returns to z (Contesse and Guignard 1995). New here: minimized over 0-1 choices, the square cannot average out, and integer data give the value of the threshold, ρ\* = 2(v − z).

## Exercises

4. Show that the augmented bound at μ = 2 is min{7 + ρ/2, 13}, and give ρ\*.
5. At ρ = 6 on Example 1, give the original gap, the gap left and the gap closed, and check (4.4).

## Common misunderstanding

"The square is a proximal term, so it is stabilization." Stabilization adds a square on the prices, over mixtures of columns; it reaches z faster and never goes above it. Here the square is on the miss of the row, minimized over whole choices.
