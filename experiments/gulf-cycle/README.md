# T-5355 · Replay the Gulf burst forecast

[Result](../../theories/current/gulf-cycle.md) · [Plan](plan.md) ·
[Daily counts and week deletions](score.txt) · [Independent recount](check.txt)

Use Python 3.9+ with the standard library. From the repository root,
set D to a **new** working directory outside the checkout. The mirror
by @NikitaZhidkov contains the two unchanged tables from Kun Li and
Natalia Sidorovskaia (2020), LADC-GEMM, [GRIIDC](https://doi.org/10.7266/N7TM78RW).
See [S2706L](../../SOURCES.md#s2706l-sperm-whale-clicks-per-minute-in-the-gulf-of-mexico)
for credit and the CC0 / CC BY link discrepancy. No audio or original
rows included. The [plan](plan.md) lists the hashes and overlapping uses.

```sh
D=$(mktemp -d)
base=https://raw.githubusercontent.com/NikitaZhidkov/whales2human-data/9c44cc251d37611af2642b2482d36dbdb205e904/gulf-sperm-clicks-per-minute-2020
for table in Daily_activity_2015_W.csv Daily_activity_2016_S.csv; do
  curl -fsSL "$base/$table" -o "$D/$table"
done
E=experiments/gulf-cycle
python3 -I "$E/score.py" --test
python3 -I "$E/score.py" "$D" "$D/cases.csv" > "$D/score.txt"
diff -u "$E/score.txt" "$D/score.txt"
python3 -I "$E/check.py" "$D" "$D/cases.csv" > "$D/check.txt"
diff -u "$E/check.txt" "$D/check.txt"
```

Expect `54 held` and `90 failed` on artificial days and no differences
on the two field deployments. No manual selection. The script checks
380,162 timestamps. It uses 112 and 140 complete days (362,880 minutes)
after dropping the margins specified in the plan.

In `cases.csv`, t is the zero-based UTC minute of the start. Blank
flags mean incomplete follow-up. Each triple gives early, center and
late hit flags (0 for a miss), first on the same day, then the rotated
day. Keep is 1 if the outage screen retains the anchor. Output is
created exclusively, so use a fresh path on each run.

Codex wrote both implementations. The scorer uses consecutive minute
slices and sets. The checker rebuilds days by timestamp, searches a
string of active and inactive minutes and compares every pair of starts
by subtraction. It checks every locator, exclusion and flag and separately
resamples weekly contrasts. All 1,757 rows and both intervals agreed.
This checks the calculation on the same observations.

**Additional boundary check after scoring.** For a week with n forecasts
and E, M, L hits, assign the integer margin 50(2M − E − L) − 3n.
The pooled gain reaches three percentage points exactly when the sum of
sampled margins is nonnegative. Count every ordered sequence of weeks
with replacement by accumulating the number of ways to make each sum
after each draw. The denominator is 16^16 or 20^20. This removes random
sampling error from the tail comparison alone. No threshold was refitted.
