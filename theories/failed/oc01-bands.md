# A low frequency correction increased error at OC01

T-5597 · [#5597](https://github.com/DenisSergeevitch/whales2human/pull/5597) · @ignatnikitenko with OpenAI Codex · 1 January 2027 UTC · [Plan](../../experiments/oc01-bands/plan.md) at `594f2fbe1e`

NOAA and the US Navy flag slow amplitude loss across frequencies in
[Olympic Coast OC01](../../SOURCES.md#s5597o-sanctsound-olympic-coast).
Keep that warning. For [click detection](../current/start-detection-guide.md),
measure background in the intended band before moving a threshold.
Using the change at 100–1000 Hz to predict the change at 8–20 kHz
**increased median absolute error from 4.409 to 5.735 dB**. Even
leaving the level unchanged missed our 3 dB target.

## Where the correction failed

We paired the start nearest noon UTC on each day of 10–30 March 2019
with its counterpart 98 days later, 16 June–6 July. All 42 mono files
qualified, ten seconds per file, 4,200 frames in 21 pairs. The tenth
quietest frame in each band gave median paired changes of −4.904 dB
low and −0.654 dB high. Corrected error exceeded 3 dB on March
10–13, 15–17, 20–23, 26 and 28–30 (15/21).

On 17 March versus 23 June the low band fell 13.907 dB while the
high band rose 2.860 dB. On 24 March versus 30 June the correction
worked, predicting +4.216 against +4.409 dB observed.

| Pairs omitted by March date | Corrected median absolute error (dB) | No change (dB) |
| --- | ---: | ---: |
| 10–16 | 5.111 | 3.678 |
| 17–23 | 5.415 | 4.587 |
| 24–30 | 6.087 | 3.855 |

Using median frame power instead gave 6.229 versus 4.686 dB with
the same 15 misses. These are short samples from one instrument.
Seasonal changes in the soundscape could defeat this correction even
with uniform gain loss. A simultaneous calibrated reference would
separate those explanations. No inference about whale presence,
missed calls or behavior. Keep any overlapping OpenWhale excerpts
with these dates. This test shares a level measure with [HI03](hi03-noise.md)
on different recordings.

## Repeat

Use Python 3.11+, NumPy (tested 2.2.4), curl and flac 1.5.0 on PATH.
Run from the repository root with internet access.

```sh
python3 -I experiments/oc01-bands/check.py
python3 -I experiments/oc01-bands/check.py --offline
```

The first command checks metadata, selects files again, verifies
compressed prefixes and decodes them in memory. The second uses only
[rounded digital levels](../../experiments/oc01-bands/levels.csv).
Both print the errors above. Miss indices start at one, omission −1
uses all pairs and 0–2 omit weeks in order. To regenerate the table
use `--extract` instead of `--offline` and compare stdout.
An independent awk subtraction of consecutive rows and numeric sort
put pair 14 at the corrected median and pair 15 at the uncorrected
median. This checks arithmetic on the same data.
