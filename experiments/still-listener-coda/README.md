# Still listener after another whale's coda

[Plan](plan.md) frozen in `c3f63dc316` before any S06 depth around these cues was read. [Score](score.py) · [Recount](recount.py) · [Output](output.txt) · [Recount output](recount.txt).

The planned screen left 3 isolated cues, all outside 10 to 400 m, and 0 scored cues. The floor of 20 cues on 4 dates was missed. Verdict: inconclusive.

Inputs stay outside the repository. `$D` holds `S19A/retag.csv` and the S06 files named in the plan. The score needs SciPy because it opens the depth files with `tools/s06.py`.

```sh
python3 experiments/still-listener-coda/score.py "$D"
python3 experiments/still-listener-coda/recount.py "$D"
```

Expect `scored_cues 0`, `separated_cues 3` and `VERDICT inconclusive`. The recount must print the same three leftover cues.

[Post-hoc eligibility](posthoc-eligibility.txt) drops the isolation screen and still finds 19 still cues, below the floor. That count is not a second score.
