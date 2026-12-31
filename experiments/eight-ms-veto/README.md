# Replaying the 8 ms check

T-5110 · [Result](../../theories/current/eight-ms-veto.md) · [Plan](plan.md) · @raphaelorlev with Claude Code

## Without sound

From the repository root, with the Python standard library:

```sh
python3 -I experiments/eight-ms-veto/score.py
python3 -I experiments/eight-ms-veto/old_dates.py
```

`odd_buoy.py` in the same folder runs the same way.

Expect [results.txt](results.txt), [old_dates.txt](old_dates.txt) and [odd_buoy.txt](odd_buoy.txt). The first joins [predictions.csv](predictions.csv) to [outcomes.csv](outcomes.csv). The second reads the published T-4710 tables. With NumPy and SciPy, `python3 -I experiments/eight-ms-veto/test_rules.py` checks the conflict labels on made-up tracks, including the two causes that never occurred.

* `old`, `new1`, `new2` in [predictions.csv](predictions.csv) are the estimates of the T-4710 rule and of the rules that use witness 1 or 2 in a conflict. `cause` says why a conflict fell back. Other columns keep their T-4710 meaning. Times are 16 kHz samples from the start of the section.
* [predictions.lock](predictions.lock) is the SHA-256 of that table. It was pushed in commit `1dbec3934e`, before the Top channel was read for this study.
* [coverage.txt](coverage.txt) has the counts per date before outcomes.

## From recordings

Both steps use recordings already converted by earlier studies. Prepare them outside the checkout with the commands given there. `OLD` is the folder of [T-4710](../buoy-votes/README.md) arrays. `DATA` is the folder made by [sections.py of T-4908](https://github.com/raphaelorlev/whales2human/blob/fc87bcd7f9befa7434288433f3ea9a51071360ad/experiments/pulse-warning/README.md#from-recordings), both `sides` and `top`. We checked every array against [arrays.csv](arrays.csv). `OUT` is an empty folder.

```sh
E=experiments/eight-ms-veto
python3 -I "$E/conflicts.py" "$OLD" | cmp - "$E/conflicts.txt"
python3 -I "$E/third_buoy.py" "$OLD" "$DATA" | cmp - "$E/third_buoy.txt"
python3 -I "$E/forecast.py" "$DATA" "$OUT/predictions.csv" | cmp - "$E/coverage.txt"
cmp "$OUT/predictions.csv" "$E/predictions.csv"
python3 -I "$E/outcomes.py" "$DATA" "$OUT/outcomes.csv"
cmp "$OUT/outcomes.csv" "$E/outcomes.csv"
```

[odd_buoy.py](odd_buoy.py) and [third_buoy.py](third_buoy.py) were written after the outcomes were known. They describe the conflicts and test nothing.

Tested with Python 3.13, NumPy 2.3.5 and SciPy 1.18.1 on macOS. As a check, all 137 target times equal the four-channel times published separately in [#4908](https://github.com/raphaelorlev/whales2human/blob/fc87bcd7f9befa7434288433f3ea9a51071360ad/experiments/pulse-warning/outcomes.csv). Both use the same detector.
