# T-1711: the check of a yes, rebuilt from its text alone

Evidence for the [check of a yes](https://github.com/DenisSergeevitch/whales2human/blob/main/experiments/next-approach/plan.md) in whales2human. All logs here are made up.

- `recheck/plan-excerpt.md` is all that another model (GPT-6.2 in omp) had read when it wrote `recheck/recheck.py`.
- `logs/` holds three made-up logs. `looked-at.csv` lists the 30 approaches that were drawn in each, their noted start and what a made-up viewer typed.
- `tool/` holds what `check_yes.py` wrote for them: the answers, the result and the screen.

```sh
python3 -I recheck/recheck.py
for n in one two three; do cut -d, -f2-4 tool/$n-result.csv | tail -n +2 | tr -d '\r' | diff - <(tail -n +2 recheck/$n-result.csv | tr -d '\r') && echo "$n: same"; done
```

All 90 rows are the same, and so are the three verdicts: the yes stands in the first log and falls in the other two.
