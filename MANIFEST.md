# Manifest: every table and figure, its script and its output

The paper names its scripts as they were in the working package: `v4/part2/X.py` is `experiments/X.py` here, and `sop/figures/v6/` and `sop/examples/` are unchanged. `python experiments/run_all.py` runs every script below; `python -m teaching.check_all` checks the numbers the lessons quote.

## Tables

| Table | What | Script | Output | Lesson lab that checks it |
| --- | --- | --- | --- | --- |
| 1 | The nine paths of Example 1 | `experiments/check_example1_sec2.py` | printed | 1 |
| 2 | Steps 1 to 3 on Example 1 at μ = 2, ρ = 12 | `experiments/steps_ex1.py` | printed | 2 |
| 3 | The rows of Example 2 | `experiments/transition.py` (the example's code) | — | 3 |
| 4 | Entries of K in Example 2 | `experiments/transition.py` | — | 3 |
| 5, 6, 7 | The four maps; the blocks of K; the QAP and our joint minimum | text tables | — | 4 (Example 3 numbers) |
| 8 | Δ²V of three pairs of car flows, Example 5 | `sop/examples/ex7_blocking_live_doc.py` | printed | 5 |
| 9 | The three penalties | text table | — | 2b |
| 10 | BJV's rows and ours | text table | — | 5 |
| 11 | The penalty below and at ρ\_v | `experiments/gap_measures.py` | `experiments/gap_measures.csv` | 2b, 3, 4, 5 |
| 12 | Merging rules on Example 5 | `experiments/agg_ex5.py`, `agg_ex5_mixed.py`, `agg_ex5_value.py` | printed | 8a |
| 13 | The recipe on common problems | text table | — | — |
| 14 | Three of the seven ways on the six examples | `experiments/ablation_seven.py`, `gap_measures.py`, `root_solver_six.py` | printed | 7 |
| 15 | One branching step | `experiments/branch_gap.py` | printed | 7 |
| 16, 17 | Two five-yard regions of RAS; branching by layer | `experiments/ras_small.py AL6`, `ras_small.py GA5` | `experiments/ras_small_AL6.json`, `ras_small_GA5.json` | 9 |
| 18 | Algorithm 2 on generalized assignment and facility location | `experiments/gap_solve.py c0515_1 c0520_2 c0520_4 c0525_1`; `experiments/cfl/cfl_solve.py p2 p4` (needs `SSCFL_DIR`) | printed | 8b (c515-1, c520-2) |

## Numbers in the text

| Paper | Number | Script |
| --- | --- | --- |
| 2.2 | 18 states of the time-space form | `teaching/labs/lesson01_one_price.py` |
| 3.4, Fig. 7 | 91.5, 97, 93.5 | `sop/figures/v6/fig06_example3_qap_v6.py`, lesson 4 |
| 3.8 | Example 4: 17, 10, ρ = 12 | `sop/examples/ex7_blocking_live_doc.py`, lesson 5 |
| 3.9 | Example 6: 6.1075, ρ\_v = 0.100 | `sop/apps/snsp_ex1.py`, lesson 6 |
| 5.3 | 38,078 states; 354 + 1,815 grouped | `experiments/cumstate_ex5.py`, `grouped_dp_ex5.py` |
| 6.2 | Southeast without a solver: 38.9%, 62.8% | `experiments/ras_free.py` |

## Figures

| Figure | Script (writes the PNG given as its argument) |
| --- | --- |
| 1 | `sop/figures/v6/fig00_architecture_v6.py` |
| 2 | `sop/figures/v6/fig01_network_v6.py` |
| 3 | `sop/figures/v6/fig02_threshold_v6.py` |
| 4 | `sop/figures/v6/fig03_six_steps_v6.py` |
| 5 | `sop/figures/v6/fig04_example2_v6.py` |
| 6 | `sop/figures/v6/fig05_examples_v6.py` |
| 7 | `sop/figures/v6/fig06_example3_qap_v6.py` |
| 8 | `sop/figures/v6/fig07_yard_b_v6.py` |
| 9 | `sop/figures/v6/fig08_state_network_v6.py` |
| 10 | `sop/figures/v6/fig09_derivation_v6.py` |
| 11 | `sop/figures/v6/fig10_gap_measures_v6.py` (reads `experiments/gap_measures.csv`; run `gap_measures.py` first) |
| 12 | `sop/figures/v6/fig11_ras_two_ways_v6.py` |
| 13 | `sop/figures/v6/fig12_ras_regions_v6.py` (reads the RAS node file; run `data/fetch_data.py` first) |


## Saved reference outputs

`experiments/reference/` keeps the outputs the paper was built from: `gap_measures.csv`, `ras_small_AL6.json`, `ras_small_GA5.json`, and for the teaching figure of Lesson 8a `agg_ex5.txt` and `agg_ex5_value.txt` (the printed output of `agg_ex5.py` and `agg_ex5_value.py`). A fresh run reproduces them except for the recorded seconds.

## Teaching figures, dashboard and video

| Item | Script | Output | Checked by |
| --- | --- | --- | --- |
| Lesson 2c figures: the nine paths' rows, Step 1, the bars at ρ = 4 and 12, the threshold, the network | `teaching/figures/proof_figs.py` | `teaching/figs/proof_*.png` | lab 2c |
| Lesson 8a figure: gap closed against states built; Algorithm 2 on c0520\_2 | `teaching/figures/fig_agg_strength.py` | `teaching/figs/agg_strength.png` | lab 8a (Table 12) |
| Dashboard: 7 screens and eight panels | `dashboard/build_dashboard.py` writes the data block of `dashboard/index.html` | `dashboard/index.html` | `node dashboard/check_dashboard.js` |

## Data

| Data | Where | Source |
| --- | --- | --- |
| Example 1 network, Example 3 (c0207), OR-Library GAP c515–c525 | `data/instances/` | Ahuja, Magnanti and Orlin (1993, Fig. 16.1); constructed instance; Beasley's OR-Library |
| RAS 2026, layer L1, release v2.1 | `data/ras2026/` after `python data/fetch_data.py` | Li and Zhou (2026), mirror github.com/asu-trans-ai-lab/RAS2026-PSC, tag v2.1, checked against `data/ras2026.SHA256SUMS` |
| Single-source facility location p1–p71 | set `SSCFL_DIR` | Holmberg, Rönnqvist and Yuan (1999); not shipped (licence not yet verified) |
