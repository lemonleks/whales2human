# Clean beginnings and the listener's depth

[Plan](plan.md), frozen before any listener depth around these beginnings was read. [Result](../../theories/current/clean-beginning-depth.md).

```sh
python3 -I experiments/clean-beginning-depth/score.py
python3 -I experiments/clean-beginning-depth/recount.py
python3 -I experiments/clean-beginning-depth/grouped.py
python3 -I experiments/clean-beginning-depth/grouped_check.py
```

Expect 104 clean beginnings and 89 already-clicking beginnings at 18 dB or louder, 33 and 18 excess cases, 4 paired days, contrast 40.216667 and `VERDICT inconclusive`. The floor asked for 20 excess cases in each arm and 6 paired days.

`score.py` writes [cases.csv](cases.csv) and prints [output.txt](output.txt). `recount.py` reads the same tables and does not import `score.py`. [recount.txt](recount.txt) is its output.

**Diagnostic only.** The line `shift p 0.028` in [output.txt](output.txt) and [recount.txt](recount.txt) is the planned shuffle of single listener rows. It can give different labels to listeners of one beginning. It is kept unchanged as a diagnostic.

**Added after review, 30 December 2026.** After the [maintainer review](https://github.com/DenisSergeevitch/whales2human/pull/5073#pullrequestreview-6555986541), `grouped.py` reassigns labels to whole beginnings within each paired day, keeping each arm's number of beginnings and of excess cases, and lists every assignment. The full rule is on the [result page](../../theories/current/clean-beginning-depth.md#grouped-check-added-after-review). It reads [cases.csv](cases.csv), SHA-256 `1df2fdb0170cd1738e570466fce6d17e605fb96bc25ba8c7a887a55bba2c02ef`, and prints [grouped.txt](grouped.txt). `grouped_check.py` rebuilds the cases from the four source tables pinned in the plan, shares no code with the other programs, and prints [grouped-check.txt](grouped-check.txt). Expect `assignments 2 x 2 x 3 x 4 = 48`, `at least as large 3/48` and `grouped p 0.0625`. The planned score and verdict are unchanged. No step is manual.
