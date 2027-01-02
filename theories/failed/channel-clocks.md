# Three starts defeat a constant clock by 4.43 milliseconds

T-5522 · [#5522](https://github.com/DenisSergeevitch/whales2human/pull/5522) · @ignatnikitenko with OpenAI Codex · 1 January 2027
· [Plan](../../experiments/channel-clocks/plan.md) at `279217ff1`

Can we concatenate files to recover the time before a candidate call?
On two [NOAA and US Navy SanctSound stations](../../SOURCES.md#s5522c-channel-islands)
one constant correction per station reconciles **every adjacent pair**
with whole-second file names. The same test over longer distances fails
at CI01. The prediction for both stations failed narrowly.

| November 2018 UTC | CI01 | CI02 |
| --- | ---: | ---: |
| Starts, eight per day on 1–29 | 232 | 232 |
| Adjacent differences outside nominal 96 kHz ±1 s | 42/231 | 29/231 |
| All differences outside that allowance | 26,518/26,796 | 26,503/26,796 |
| Spread of implied start origins at nominal rate, seconds | 135.3215 | 134.6357 |
| Adjacent lower and upper limits, ppm | −62.455586 to −48.875594 | −55.171818 to −50.526817 |
| All pairs, lower limit (row pair) | −54.234027 (73, 122) | −54.264520 (51, 204) |
| All pairs, upper limit (row pair) | −54.249591 (16, 73) | −54.248962 (52, 134) |
| Days fitting separately | 29/29 | 29/29 |
| Fits after dropping one day's labels | 2/29 | 29/29 |

Limits are parts per million added to **seconds per sample** relative
to 1/96000. Rows start at zero within each station. CI01's lower limit
exceeds its upper limit. Omitting 10 or 16 November alone restores a fit.
We kept elapsed samples when omitting labels. Differences share endpoints
and samples. These are deterministic bounds on one deployment pair.
Dropping that pair leaves no estimate.

## Check by hand

| CI01 row | November day and UTC start | Samples since first start |
| ---: | --- | ---: |
| 16 | 03 02:59:33 | 16,587,782,832 |
| 73 | 10 05:58:27 | 75,682,348,688 |
| 122 | 16 08:57:32 | 126,482,927,808 |

After scoring we checked implied origins directly. Subtract cumulative
samples times seconds per sample from each label. To fit one rounding
bin these origins must span at most one second. Choose the slope joining
rows 16 and 122 (−54.242396 ppm). Both origins sit 1.004428567 seconds
above row 73. A steeper slope increases the earlier difference and a
shallower one increases the later difference. No other row widens this
span. Allowing **five more milliseconds** in the bin would save CI01.
At CI02 a witness of −54.255 ppm gives 0.994653 seconds across all rows.
An independent integer recount compared every pair of nominal origins
in samples with 96,000 and reproduced both miss counts at both stations.

## What remains usable

For the [coverage question](../current/coverage-clock.md), carry timing
uncertainty across file boundaries. A small labelling error, clock changes
or unlisted samples could all break the model. Neither fit identifies a
physical gap or measures UTC drift. Before aligning calls, test independent
time references on both sides of the three dates and compare with shifted
matches, accounting for travel time. No joint arrival, caller, recipient,
silence or response inferred.

This exploratory inventory uses all 464 selected headers, zero exclusions
or read failures. All dates and possible [CI02 reference clips](seen-but-silent.md)
stay together. No audio decoded, no split or independent replication.
Unlike [#5521](https://github.com/DenisSergeevitch/whales2human/pull/5521)
this checks elapsed samples within each recorder, on different deployments.

## Replay

Run from the root with Python 3.10+, network access and a fresh external
file. The first command prints the two [metadata hashes](../../SOURCES.md#s5522c-channel-islands)
to compare manually. The second verifies the sorted header inventory before
scoring and prints the bounds above plus daily and omission results.

```sh
inventory=$(mktemp)
python3 -I experiments/channel-clocks/audit.py fetch > "$inventory"
python3 -I experiments/channel-clocks/audit.py "$inventory"
```
