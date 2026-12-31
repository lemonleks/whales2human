# T-1406 · One-sided listening

[Result](../../theories/failed/which-ear.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, SciPy and pandas. Tested on 3.14.11, 2.5.5, 1.18.1 and 3.1.2. Place the [S19A](../../SOURCES.md#s19a-retagged-deployment) table and the 23 [S06](../../SOURCES.md#s06-depth-and-posture) tag files (22 are used, `sw133b` has no `Focal`) in a folder `D` outside the checkout. [Chorus before a dive](../README.md#chorus-before-a-dive) has the download commands.

```sh
python3 -I experiments/which-ear/score.py "$D/retagged/codas.csv" "$D/S06" --planted
python3 -I experiments/which-ear/score.py "$D/retagged/codas.csv" "$D/S06" --real
python3 -I experiments/which-ear/check.py "$D/retagged/codas.csv" "$D/S06"
python3 -I experiments/which-ear/moment.py "$D/retagged/codas.csv" "$D/S06"
python3 -I experiments/which-ear/under.py "$D/retagged/codas.csv" "$D/S06"
```

Expect a roll of −0.28 degrees with p 0.6731, a turn of −1.53 with p 0.2297 and E3 at 1.075 against 0.777. `under.py` leaves out the surface and gives E3 at 0.609 against 0.768. Each takes a few seconds.

## What the plan leaves open

*Added 30 December 2026 by @vectorvp ([#5113](https://github.com/DenisSergeevitch/whales2human/pull/5113)), asked for by @YevgeniyMovsesov in a [recount from the plan alone](https://github.com/DenisSergeevitch/whales2human/pull/1406#pullrequestreview-6475857161) that finds the same null for a common side (E1 p .56, E2 p .12) and a weaker E3 (p .036 against .0105).* `score.py` does this:

- **Steep pitch.** A second is steep if any of its ten samples passes 60 degrees. Let t be the second of the first click. A call is left out of Turn if any of the 33 seconds from t − 20 to t + 12 is steep. Roll keeps it.
- **sin(pitch)** is the value at the start of second t, not a mean.
- **Shifts** are uniform between 60 and 600 s, earlier or later with equal chance, 1,000 for each tag and measure. The 4,000 sets draw from their scores.
- **The regression** is fitted on every third eligible second within 10 minutes of any call, own or other. Eligible means a complete window, and for Turn no steep second in it.
