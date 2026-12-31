# Six intervals exactly on the regularity limits

T-5217 · 31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Post hoc numerical check.** The [plan](plan.md) converts milliseconds
to seconds as in [T-5205](../pacific-pace-follow/check.py) and includes
both ends of the ±25% band around each bin's median. Binary rounding
drops six intervals exactly on these limits. The planned replay keeps
the original calculation to match T-5205.

For example, at CQSH on 24 January 2024, stretch 23:20 UTC, track 0,
bin 28, the middle two intervals are 774 and 874 ms. In seconds their
mean is stored as 0.8240000000000001. Multiplying by 0.75 gives
0.6180000000000001, excluding 618 ms. Restoring it changes the median
of the retained intervals from 824 to 774 ms. At BACNH on 13 March,
16:40 UTC, track 2, restoring 432 ms in bin 50 even reverses the sign
of the previous change at bin 52. The other four corrections leave
the predictors and outcomes of eligible pairs unchanged.

To test both endpoints exactly, let M be twice the median in integer
milliseconds. Keep interval u when 3M ≤ 8u ≤ 5M. Convert the retained
intervals to seconds as before. [The check](boundary.py) rebuilds both
versions from the same [31 tables](../pacific-pace-follow/inputs.sha256)
and fits the extreme assignments directly. Both versions use the same
integer echo test and give the same eligible pairs and target sets.

| Quantity | T-5205 convention | Exact band |
| --- | ---: | ---: |
| Replay slope on 1,813 targets | −0.01716023 | −0.01602439 |
| Primary slope on 2,291 targets | −0.05229777 to −0.00904258 | −0.05136719 to −0.00811173 |
| Largest maximum after omitting one run | −0.00135629 | −0.00037214 |
| Misses in 1,322 masked targets | 727 | 727 |
| Required [widening](challenge.md) with both caps | 0.155367 | 0.152122 |
| Masked distances above that widening | 19 | 20 |
| Minimum departures with widening up to 0.30 | 39 | 38 |

Values are rounded. The upper slope still falls short of +0.044 in
all 27 deletions. This is a check of the same S-ONC-BOX records.

From the repository root with Python 3.11+ and NumPy, compare with
[boundary.txt](boundary.txt) for all six locations and the changed rows.

```sh
python3 -I -B experiments/pace-holes/boundary.py
```
