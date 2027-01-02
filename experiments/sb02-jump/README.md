# T-5356 · Sample steps at SB02 file boundaries

[PR #5454](https://github.com/DenisSergeevitch/whales2human/pull/5454)
· @ignatnikitenko with OpenAI Codex · [Plan](plan.md) at 5e9c63409
· [Start detection guide](../../theories/current/start-detection-guide.md)

**Keep both edges flagged for timing.** Joining the files gave no
extreme step in either series. The [planned](plan.md) warning required
ten excess alarms in each. Both omission controls cleared that floor.

| Boundary in 2020 | Actual | Ordinary | Omit 0.5 s | Excess after dropping any date, actual / omitted |
| --- | ---: | ---: | ---: | ---: |
| Around 12:48 | 0/56 | 0/56 | 34/56 | 0 / 33–34 |
| Around 16:48 | 0/56 | 0/56 | 34/56 | 0 / 33–34 |

On 13 April the noon omission produced a step of 10 against a threshold
of 16. The afternoon omission gave 57 against 20. Each series missed
22 deliberate omissions. Real gaps can also join similar amplitudes,
and a recorder restart may differ from simply skipping samples.
This screen cannot certify even one continuous join or rule out
artifacts spanning multiple samples.

All 112 joins decoded and the noon hashes matched. No exclusions.
The afternoon edges extend the [overlap audit](../sb02-pcm/README.md)
on the same 56 dates, 13 April through 7 June 2020. Both series share
one deployment. Removing it leaves no evidence. This exploratory
check says nothing about whale calls or responses. Before using
five minutes of prior context for [train loss](../../theories/current/train-loss.md),
compare shared natural arrivals on SB01 and SB02 across each join
against shifted matches, allowing for changes in travel time.

## Replay

From the repository root with Python 3.9+ run the first command for
the published counts. The second also needs curl, FLAC (tested with
1.5.0) and access to the NOAA bucket. Expect an empty diff.

```sh
python3 -I experiments/sb02-jump/count.py
python3 -I experiments/sb02-jump/check.py | diff -u experiments/sb02-jump/steps.csv -
```

NOAA ONMS and the U.S. Navy provided [SanctSound S5356S](../../SOURCES.md#s5356s-sanctsound-stellwagen-bank).
Each [row](steps.csv) combines three 48 kHz mono FLAC files from
one date. See [#5441](../stellwagen-flanks/windows.csv) for the first
two file generations and header hashes and [#5448](../sb02-pcm/joins.csv)
for noon edge hashes. The new columns after the eight measurements
identify the third file, its generation, sample count and SHA-256 of
bytes 0–41, then compressed byte counts and SHA-256 for the second
file's tail and third file's head. Only ranges enter memory.

For each boundary the four measurements in PCM units are the local
99th percentile, absolute boundary step, ordinary step and step after
skipping half a second. The percentile uses 47,999 adjacent pairs
on each side. The ordinary step ends halfway through the new second.
The omission jumps directly to that same sample from the preceding
file. A step must strictly exceed the percentile. A second calculation
counts how many differences fall strictly below each test step and
requires at least 95,039. Both calculations use the same decoded audio.
