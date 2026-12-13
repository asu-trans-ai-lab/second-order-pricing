# Branch and Second-Order Pricing for Closing the Gap

Code and teaching material for the paper **"Branch and Second-Order Pricing for Closing the Gap in Transportation Networks"**, Version 8.10 (10 December 2026).

At a node of the branch-and-price tree, the dual prices of the master give a lower bound, and prices add up one column at a time: they do not see two columns that complement or compete, and the bound stops at the LP bound. The paper keeps the master's prices and adds the square of the residual of each linking constraint, minimized over whole (0-1) choices. With integer data every nonzero residual is at least one unit, so a finite penalty closes the gap, and a choice with zero residual proves itself optimal.

## Start here

**The explainers and three teaching chapters** (`docs/`, served by GitHub Pages). The chapters mix the form of Ahuja, Magnanti and Orlin (1993, Chapter 16) with that of the book *Branch-and-Price* (Desrosiers, Lübbecke, Desaulniers and Gauthier 2026, Chapters 6 and 7): illustrations, Good to Know, More to Know, a summary, reference notes and exercises with solutions.

| Page | Chapter | PDF |
| --- | --- | --- |
| `docs/index.html` | A live model of Example 1, the time constrained shortest path of the book (Figure 6.2), with price and penalty sliders and a switch between the limits 10 and 14; then Chapter 1, *Second-Order Pricing on a Constrained Shortest Path* | `teaching/chapter/SOP_Chapter1_TCSPP_v2.pdf` |
| `docs/chapter2.html` | Chapter 2, *Second-Order Pricing on Transportation Problems*: pairs of columns, two vehicles on a narrow road, GAP, the classic instances and the Solomon, Sioux Falls and GAP sets | `teaching/chapter/SOP_Chapter2_Transportation_v1.pdf` |
| `docs/chapter3.html` | A live page on the RAS 2026 blocking data (yard b's pair costs, merged bounds, the regions), then Chapter 3, *Second-Order Pricing on Railroad Blocking* | `teaching/chapter/SOP_Chapter3_Rail_v3.pdf` |

**The numbers.** `python3 -I teaching/chapter/tcspp.py` prints every number of the chapter, with exact fractions and the standard library only. `python3 -I teaching/chapter/build_chapter.py` checks Chapter 1's numbers against it, fills the tables of Chapters 2 and 3 from the paper's generated tables (`teaching/chapter/paper_tables/`) and the run records, and rebuilds the three PDFs and pages (needs pandoc 3 and XeLaTeX).

**By hand (5 minutes).** Go from node 1 to node 6 of the network of Ahuja, Magnanti and Orlin (1993, Figure 16.1) within 14 minutes.

| Path | Cost | Time | Minutes over the limit |
| --- | --- | --- | --- |
| L = 1-2-5-6 | 5 | 15 | +1 |
| E = 1-3-2-5-6 | 15 | 10 | −4 |
| O = 1-3-2-4-6 | 13 | 13 | −1 (slack 1) |

1. Price each minute over the limit at μ = 2: L costs 5 + 2·1 = 7 and E costs 15 + 2·(−4) = 7. No price does better: the LP bound is z_LP = 7. The optimum is O, z_IP = 13. The LP escapes by mixing 0.8 of L with 0.2 of E, which no traveler can drive.
2. Keep the price and add ρ·(minutes over)². L is one whole minute late, so it pays 7 + ρ. O, with its spare minute as slack, pays 13.
3. The bound is min{7 + ρ, 13}. It reaches 13 at ρ* = (z_IP − z_LP)/1² = 6, where L and O tie; above 6 the only minimizer is O, which misses nothing: a certificate.

**The paper**: `paper/SOP_V8.10_Manuscript.pdf`, Version 8.10 (also served by GitHub Pages as `docs/SOP_V8.10_Manuscript.pdf`).

**Note on versions.** The labs, exercises and dashboard below were written for Version 6.4, which writes the penalty as (ρ/2)·r² (threshold 12 in Example 1) and names the paths a, b, c. The explainer, the chapter and the paper follow Version 8.10.

## What is here

| Folder | Holds |
| --- | --- |
| `docs/` | The explainer pages and the three chapters, built from `teaching/chapter/`; GitHub Pages serves this folder |
| `teaching/chapter/` | The chapters: `chapter.md`, `chapter2.md`, `chapter3.md` (sources), `tcspp.py` (every number of Chapter 1), `fig_chapter.py` (its figures), `paper_tables.py` (the paper's tables as Markdown), `data/` (the rail explainer's run records), `build_chapter.py`, and the PDFs |
| `paper/` | The paper, Version 8.10, in PDF |
| `teaching/guide/` | The teaching guide: 13 lessons in the order of the paper, with a reading map to the Branch-and-Price book and to Ahuja, Magnanti and Orlin |
| `teaching/labs/` | One script per lesson; each prints the paper's number beside the computed one |
| `teaching/exercises/` | 15 exercises checkable by hand, with answers |
| `dashboard/` | Second-order pricing in 7 screens, and eight panels as a workbench, from one price to rail regions; `build_dashboard.py` writes its data, `check_dashboard.js` checks it |
| `sop/` | The package: the problem class and bounds (`core.py`), the examples (`apps/`), the figure scripts (`figures/v6/`) |
| `experiments/` | The scripts behind Tables 2–18; `run_all.py` runs them all. `experiments/large_scale/`: larger RAS regions and the national instance (not yet verified for the paper), `large_scale_table.py` prints their table from `results/` |
| VRPTW from RouteOpt's root | SOP on the Solomon VRPTW instances from RouteOpt's own root LPs, with every root LP, log and result table, a one-command check and an interactive explainer, is in its own repository: https://github.com/asu-trans-ai-lab/sop-vrptw-routeopt ([live explainer](https://asu-trans-ai-lab.github.io/sop-vrptw-routeopt/)) |
| `data/` | Small instances; `fetch_data.py` fetches the RAS 2026 data and checks it |
| `MANIFEST.md` | Each table and figure to its script and output |

## The command

```
python -m teaching.check_all          # every number a student is told, about 150 s
```

`python experiments/run_all.py` regenerates every table and figure of the paper (about 10 minutes; `--quick` for 3).

## Where to start

- A student: `teaching/guide/README.md`, then Lesson 1.
- An instructor: the course plans and the reading map in `teaching/guide/README.md`.
- A branch-and-price researcher: Lesson 7, with Figure 1 and "At a node" in Section 2.5 of the paper, where the bound enters one node.
- A railroad planner: Lessons 5 and 9.

## What the method does not do

It does not make a hard problem easy. The joint minimum is a quadratic assignment, hard in general. In the shortest-path and assignment examples the bound needs the whole threshold. It has been computed only up to regional sizes; the national RAS network waits for the joint minimum split by yard (not yet computed).

## Cite

See `CITATION.cff`. Data: Li, P. and Zhou, X. (2026), INFORMS RAS 2026 Problem Solving Competition data, release v2.1.

## Licence

Code: MIT (`LICENSE`). Text, figures and teaching material: CC BY 4.0 (`LICENSE-docs`). Both are placeholders until the author confirms them.
