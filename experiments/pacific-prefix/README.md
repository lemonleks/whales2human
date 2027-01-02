# Replay the Pacific prefix forecast

T-1334 · @Billibonk with OpenAI Codex · [#5444](https://github.com/DenisSergeevitch/whales2human/pull/5444) · 31 December 2026

**The fixed prediction failed.** Revealing early marker identities improved the mean forecast of later ordinary forms, but raised loss in northern Chile. [Result and limits](../../theories/failed/pacific-prefix.md) · [original plan](plan.md) · [follow-up planned after scoring](pair-plan.md)

## Inputs

Use Python 3.12 with SQLite support and the standard library. Run from the repository root. Set S02 to the local path of the original [Pacific v2 CSV](https://osf.io/download/9hwmj/?version=2) from Hersh, Gero, Rendell, Cantor, Weilgart and the Pacific field and archive teams ([S02](../../SOURCES.md#s02-pacific-codas)). Separate dataset terms are unclear. Keep that file local.

The scripts read the checked-in [clock join](../pacific-clock/times.csv) by @crimeacs in [#4403](https://github.com/DenisSergeevitch/whales2human/pull/4403) from Bermant et al. 2019, S7, CC BY 4.0 ([S20](../../SOURCES.md#s20-final-interval-pretraining)). This supplies time for the same calls. The [plan](plan.md) gives both SHA-256 digests. Preserve original bytes and line endings.

```sh
set -eu
d=experiments/pacific-prefix
tmp=$(mktemp -d)
for job in score verify pairs
do
    python3.12 -IB "$d/$job.py" "${S02:?set S02 to the Pacific v2 CSV}" > "$tmp/$job.txt"
    diff -u "$d/$job.txt" "$tmp/$job.txt"
done
```

All three comparisons should be silent. Tested on CPython 3.12.11. The programs use assertions. Leave optimization off.

## What to check

1. [score.py](score.py) screens dates, learns a new dictionary per held campaign and compares the masked models on exactly the same outcomes within each comparison. [score.txt](score.txt) includes daily losses, campaign and area means, wins and losses. Read area1 as ECU, area2 as CHL_N and area3 as GAL. Scored counts refer to later codas. Markers and controls in the daily header refer to the early codas.
2. [verify.py](verify.py) separately selects data using SQLite and rebuilds the probability calculation. It compares records, weights, masks, probability distributions and losses with the first program. [verify.txt](verify.txt) should report 51 dates and 2,433 marks for the primary test, 50 and 1,746 for specificity. Numerical tolerance is 1e-10.
3. [pairs.py](pairs.py) recounts the campaign omissions and exclusions and compares removing one factor with rebuilding the prefix. [pairs.txt](pairs.txt) should end with four dates, three campaigns, three areas and an inconclusive verdict. It uses both implementations above.

Codex wrote and ran both calculations for @Billibonk. They share inputs, author and assumptions. Agreement checks the arithmetic. It cannot rule out a common design error or establish independence of animals.
