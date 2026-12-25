# Reply or silence

[Result](../../theories/failed/reply-or-silence.md) · @danissimov · [#2825](https://github.com/DenisSergeevitch/whales2human/pull/2825)

Does the tag wearer start a call within 5 s more often after another whale's call that ended as its opening predicted? Not found: 100 of 215 after the less surprising endings, 91 of 211 after the more surprising ones.

[Plan with amendment A](plan.md), frozen in `4b01a8934` and `576f89193` before any outcome.

## Repeat it

Python 3.11 or newer, standard library only. Reads the [S19A retagged table](../../SOURCES.md#s19a-retagged-deployment), SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. `reply.py` uses the reader and the ridge of [coda-boundary/score.py](../coda-boundary/score.py).

```sh
T=/path/to/dswp-2014-2016-retagged-maor-2025.csv
out="$(mktemp -d)"
python3 -I experiments/reply-or-silence/test_reply.py           # 9 synthetic tests
python3 -I experiments/reply-or-silence/reply.py "$T" --power   # results/power.txt, about 5 min
python3 -I experiments/reply-or-silence/reply.py "$T" --out "$out"   # results/score.txt, VERDICT FAIL
python3 -I experiments/reply-or-silence/check.py "$T" "$out/cases.csv"   # results/check.txt
```

`check.py` imports nothing from the scorer. It rebuilds the 495 cases, their outcomes and cues and compares each with the scorer's case file. The case file has one row per call and stays private.

## Details the plan leaves implicit

Added after review. The plan is unchanged and so are the numbers.

- **Permutation.** `reply.py` draws each within-date permutation with `random.sample` (seed 20261225, 9,999 draws) and reports p = (b + 1) / (B + 1), where b counts draws at least as negative as the real link. `random.shuffle` under the same seed gives about .16 instead of .1524. The verdict is the same.
- **Rule 7.** Disputed credit compares the corresponding gaps of two calls credited to the wearer on two tags of a date, each within 2 ms. It does not compare start times, which are local to each tag. A match is the same gap pattern, not acoustic proof of one caller.
- **Release times.** Flags in recorder seconds, copied from [`dive.py`](../dive.py) through [coda-boundary/score.py](../coda-boundary/score.py): `061b` 26830, `078a` 35600, `085a` 34260, `090b` 32485, `106a` 30655, `106b` 32175, `114b` 23390, `119a` 33470, `119b` 31620.
- **Columns read.** `Tag`, `REC`, `Whale`, `Focal`, `IDN`, `TsTo`, `nClicks` and the click intervals. `Tag` is read only to drop the `sw133b` rows without a role. The tag and date of a call are characters 3 to 6 of `REC`. `Date` and `Name` are not read.

| File | What it is |
| --- | --- |
| [plan.md](plan.md) | Rules, decision and amendment A, all before scoring. |
| [reply.py](reply.py) | Cases, expectation, forecasts, both decision rules, planted effects. |
| [check.py](check.py) | Second count. |
| [test_reply.py](test_reply.py) | Synthetic tests of the case rules, the expectation and the decisions. |
| [results/](results/) | Printed output of the three runs. |
