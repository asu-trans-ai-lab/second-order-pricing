# Lesson 2c. The Proof, Step by Step

**Question.** Why is the bound exact once ρ ≥ 2(v − L), and where exactly do the integers enter?

**Paper.** Section 2.5; Propositions 1–2, Steps 1–3; Table 2; equations (2.9)–(2.12).
**Read first.** Lesson 2, "The proof in three steps"; Boland and Eberhard (2015), whose exact penalty this proof follows on a column master.
**Lab.** `python teaching/labs/lesson02c_proof_steps.py` (35 numbers, about 80 s; the two independent checks take most of the time).
**Play.** The dashboard (`dashboard/index.html`): screen 4 of the 7, and the tab "The proof".

Lesson 2 states the three steps. This lesson walks them one inequality at a time on Example 1, at the LP price μ = 2, where L = 7 and v = 13. Each step has a left side and a right side, and the lab prints both.

## The setting

Each path p uses t\_p minutes and takes a whole slack s ≥ 0. Its miss of the time row is the whole number

```latex
r_p = t_p + s - 14 ,
```

and its worth at the price μ and the penalty ρ is

```latex
w_p(\rho) = c_p + \mu\, r_p + \tfrac{\rho}{2}\, r_p^{2},
```

with the slack chosen to make the worth least. The bound is the least worth, q\_ρ(μ) = min\_p w\_p(ρ). Figure 1 shows the nine paths: the minutes used, the slack taken and the miss left.

![Figure 1. The nine paths of Example 1 at price 2 and ρ = 12: minutes used, whole slack taken (grey), miss left (thick).](../figs/proof_rows.png)

## Step 1: a miss is at least one minute

The data are whole numbers: the times t\_p, the limit 14 and the slack s. So r\_p is a whole number, and a path that misses at all misses by at least one minute:

```latex
r_p \neq 0 \;\Longrightarrow\; r_p^{2} \ge 1 .
```

This is the only place where integers enter the proof. Figure 2 plots each path's priced cost against its miss. The band between 0 and 1 holds no 0-1 path. The LP's mixture of a and b sits inside that band: it misses by nothing and is worth 7, and a mixture can do that because its miss need not be a whole number.

![Figure 2. Priced cost c + 2r against the miss r. No 0-1 path misses by less than one minute; the LP mixture 0.8a + 0.2b does.](../figs/proof_step1.png)

## Step 2: a path that misses is worth at least L + ρ/2

The priced cost of any path, with any slack s ≥ 0, is at least the Lagrangian bound, because μ ≥ 0 and the slack only adds μs:

```latex
c_p + \mu\, r_p \;=\; c_p + \mu\,(t_p - 14) + \mu s \;\ge\; L(\mu) .
```

Adding the square and using Step 1 gives, for every path that misses,

```latex
w_p(\rho) \;\ge\; L(\mu) + \tfrac{\rho}{2} .
```

Figure 3 splits each worth into three parts at ρ = 4: the price part c + 2(t − 14), which is at least L; the slack's part 2s, which is at least 0; and the square (ρ/2)r², which is at least 0. Path a meets Step 2 with equality: its price part is 7, its square is 2, and the bound sits on it at 9.

![Figure 3. Each path's worth at price 2 and ρ = 4, in three parts. The bound q = 9 sits on path a.](../figs/proof_bars_rho4.png)

Path c ties at ρ = 4: with slack 0 it misses by one minute early and is worth 11 + 2 = 13; with slack 1 it misses by nothing and is also worth 13. The lab and Figure 3 take the first, the dashboard the second. The value is the same.

## Step 3: at twice the gap, no path that misses beats v

Step 2 holds for every path that misses. So when L + ρ/2 reaches v, no such path is worth less than v:

```latex
\rho \;\ge\; \rho^{*} = 2\,[\,v - L(\mu)\,] \quad\Longrightarrow\quad w_p(\rho) \ge v \ \text{ for every path with } r_p \neq 0 .
```

On Example 1, ρ\* = 2(13 − 7) = 12. Figure 4 shows the same bars at ρ = 12: every path that misses stands at 13 or above, and path c, on time, stands at 13.

![Figure 4. The same at ρ = 12 = ρ*: every path that misses is worth at least 13.](../figs/proof_bars_rho12.png)

## Proposition 2: equality and the certificate

Two facts close the argument. The bound never exceeds v (Proposition 1), because the optimal path misses nothing and so is worth exactly its cost. And at ρ ≥ ρ\* every path that misses is worth at least v (Step 3). So

```latex
q_{\rho}(\mu) = v \quad \text{for } \rho \ge \rho^{*} ,
```

and a minimizer that misses nothing is optimal: a certificate. Figure 5 follows the two paths that matter. Path a rises as 7 + ρ/2; path c stays at 13 from ρ = 4. They cross at 12, and from there the bound is 13.

![Figure 5. Worth of paths a and c against ρ at price 2. The bound follows a up to ρ* = 12, then c.](../figs/proof_threshold.png)

The threshold is tight here. At ρ = 11.99 the bound is 7 + 11.99/2, below 13, because path a misses by one minute and nothing more is charged for it.

## At a node: the rule t = 14

When v is unknown, a node uses its incumbent t in place of v. With t = 14 (path 1-2-4-5-6), the rule gives ρ = 2(14 − 7) = 14. The joint minimum at ρ = 14 returns path c, worth 13, with r = 0: a certificate, though the incumbent was not optimal. Figure 6 adds up the worth of paths a and c on the network at three penalties.

![Figure 6. Paths a (blue) and c (orange) on the network of Example 1, and their worth at ρ = 0, 4 and 12.](../figs/proof_net_rho.png)

## Two checks that do not use the paper

The lab ends with two independent checks of every inequality in Propositions 1–2 and Steps 1–3, by `teaching/labs/proof_checks.py`:

1. Example 1 by enumeration, over a grid of prices and penalties and every path and slack.
2. Four hundred random small integer programs (seed 20261208), solved by brute force, against the same inequalities.

Neither finds a violation. They check the proof on these instances; they do not replace it.

## Common misunderstanding

"The proof needs ρ to be large." It needs ρ to reach 2(v − L) and no more. The factor 2 is the ½ in front of the square, and the gap v − L is what one minute of miss must pay for. A larger ρ gives the same bound and a stiffer joint minimum.

## Exercises

12. At ρ = 4 and μ = 2, give both sides of Step 2 for paths a and 1-3-4-6, and say which path the bound sits on.
13. Figure 4 of the paper draws the bowl over the shares of a and c. At ρ = 4, give its value at the four 0-1 points (none, a, c, a and c) and the bound read at them.
