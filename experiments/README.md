# Experiments: the scripts behind the paper's tables

The paper names these scripts as `v4/part2/X.py`; here they are `experiments/X.py`. Run any of them from anywhere:

```
python experiments/gap_measures.py          # Table 11 and the data of Figure 10
python experiments/ras_small.py AL6         # Tables 16-17, Alabama and Georgia (needs data/fetch_data.py)
python experiments/gap_solve.py c0515_1     # one row of Table 18
python experiments/run_all.py               # all of them, and the 12 figures
```

`transition.py` is the code of Example 2. `bplab_lib/` holds the generalized assignment reader and column generation
used by `gap_solve.py`. `ras/sop_ras/` is the RAS model package (from the `ras_ladder` handoff), used by
`ras_small.py` and `ras_free.py`; `ras/reference/` keeps its solver results for the Southeast region.
`reference/` keeps the outputs the paper was built from. MANIFEST.md at the root maps each table to its script.
