# T01 · Replay the exchange-ending forecast

[Result](../../theories/failed/turn-exit.md) · [#5537](https://github.com/DenisSergeevitch/whales2human/pull/5537)
· @IG-SSP with OpenAI Codex · [Frozen plan](https://github.com/IG-SSP/whales2human/blob/f33bff7a55bc5ac61aa4adae7ce9d1dd76929bcf/experiments/turn-exit/plan.md)
· [Pre-score details](https://github.com/IG-SSP/whales2human/blob/1c9710191d362ee62ef4e1295619198ca451e8ba/experiments/turn-exit/plan.md)
· [All decisions](output.txt)

From the repository root with Python 3.11+ and NumPy and SciPy installed
(tested with Python 3.14.10, NumPy 2.6.0 and SciPy 1.18.1):

```sh
D="$HOME/whale-inputs"
python3 -I tools/originals.py get "$D" '^experiments/turn-exit/inputs[.]sha256:'
python3 -I experiments/dive.py --dialogues "$D/S01/sperm-whale-dialogues.csv" --tags "$D/S06"
python3 -I experiments/turn-exit/score.py "$D"
python3 -I experiments/turn-exit/check.py "$D"
```

The [14 pins](inputs.sha256) are copied from [the shared list](../inputs.sha256).
If a host is unavailable, the source links below and the [S06 archive instructions](../../SOURCES.md#s06-depth-and-posture)
give the original files. Keep them outside the checkout under the relative names
in the list. Only pressure is read from the MAT files. No manual annotation,
training, random seed or notebook is needed.

1. Reconstruct the bits of the [45 W02 decisions](../dive-events.csv) at their
   original source lines. Expect 42 hits from sound, 43 from prior descent.
   This checks the published selection, not an independent search for trips.
2. [score.py](score.py) reports one line per trip (273 listed clicks in the
   openings, 37 later B starts with 191 listed clicks). `prior` is the history
   forecast. `starts` counts B starts after click five, `overlap` counts marks
   already in progress there. `v` is prior downward speed in m/s, `m0` and
   `m10` depth in metres. AB, ABA and ABAB show the selected lines **after**
   A, a star marks a prior series with that B number. A dash means no qualifying
   sequence. The last column lists B lines with reciprocal support. The final
   table gives both original and second-tag line numbers.
3. Expect 28 vs 27 hits, 7/19 later B on fast-away trips, 4/19 screened returns
   by A, 0/19 consecutive. The 30 s look-back control scored 42 vs 40.
   [check.py](check.py) independently recomputes the scores and four raw
   triplets by SQL from S01 in seconds, without importing the scoring functions.
   It then tests agreement, disagreement, exact boundaries and edits to the future
   against the actual functions. The [first run](https://github.com/IG-SSP/whales2human/commit/65477ab)
   stands. After seeing those scores we [specified](https://github.com/IG-SSP/whales2human/commit/fd25525)
   the S19A audit of one example. Expect 12 matching shapes and labels, shared
   marks on four views, B intervals on sw090a of 4.2950, 4.4048, 4.9625 and
   5.2109 s. The label reader accepts decimal flags such as `1.0`.

## Recordings and exclusions

One row below covers both the sound annotation and the pressure file of
each listed deployment. All views are exploratory. Each window runs from
10 s before onset to 10 s after click five, with the control 30 s earlier.
The original W02 long-stay check also reads 1,205 s from click five.

| Date | Tag suffixes | Trips | B after fast-away | History / closing hits |
| --- | --- | ---: | ---: | ---: |
| 2014-04-16 | 106a, 106b | 2 | 2/2 | 0 / 0 |
| 2014-04-24 | 114b | 3 | 0/1 | 2 / 2 |
| 2014-04-29 | 119a, 119b | 2 | no fast-away trip | 2 / 2 |
| 2015-03-02 | 061b | 9 | 2/4 | 6 / 5 |
| 2015-03-19 | 078a, 078b, 078c | 7 | 0/3 | 5 / 5 |
| 2015-03-26 | 085a | 10 | 1/3 | 5 / 6 |
| 2015-03-31 | 090a, 090b | 12 | 2/6 | 8 / 7 |

No lost pressure endpoints or screened-out anchors. The [duplicate list](../../tools/coda-pairs.md)
links no two index rows. One B mark (2554) is another view of a later anchor
(2266) on the same March day. Excluding that whole day gives a gain of
−0.19 points across the remaining six. Seven slower openings had another
role already active at click five. None of the fast ones did. The new-start
score keeps every trip. Of 37 later starts, 21 fast or slower trips had at
least one complete B series passing the separation screen. Four candidate
pairs failed the reciprocal label screen, four pairs on three trips passed.
The remaining marks have no demonstrated reciprocal assignment. T-3074
matches are retrospective. The tag times are local arrival times, not
calibrated emission times. A 150 ms gap does not bound echoes or travel time.

We apply the [known-fault](../../tools/known-faults.md) pressure intervals and
end times to the short-window depths. Neither 078c window straddles the skip.
No post-skip 078c time can supply a paired clock. The long-stay bits preserve
W02's own release rules. A pressure screen cannot verify attachment. Role 2
can change on 061b. Dropping that deployment leaves 5/15 fast-away trips with
B and 4/15 with A again. Repeating animals, missing surface annotation and
unknown receiver paths preclude population or hearing claims.

## Credit and terms

* [S01](../../SOURCES.md#s01-dominica-dialogues) · Sharma, Gero, Payne, Gruber,
  Rus, Torralba and Andreas (2024), [paper](https://doi.org/10.1038/s41467-024-47221-8).
  Fieldwork and original annotations by Gero and the Dominica Sperm Whale
  Project team, with Project CETI. Dialogue times, gaps and local roles from
  revision `7228c8e`. Article CC BY 4.0, no separate data licence established.
* [S06](../../SOURCES.md#s06-depth-and-posture) · Jacobs, Gero, Malinka,
  Tønnesen, Beedholm, DeRuiter and Madsen (2024), [Mendeley v2](https://doi.org/10.17632/msvscjgtfp.2),
  CC BY 4.0. Twelve 10 Hz pressure traces, trailing medians and depth changes.
* [S19A](../../SOURCES.md#s19a-retagged-deployment) · Assayag, Gero, Paradise
  and Diamant (2026), [retagging](https://doi.org/10.1080/09524622.2026.2684665),
  revision `aab40e2`. Same field team and recordings. No separate dataset
  licence established. Links and derived checks only.
* Repository checks reuse [T-3074](../../tools/coda-pairs.md),
  [T-2524](../../theories/current/second-voice.md), [T-2428](../../tools/s06.md)
  and [T-325](../../theories/failed/paired-stay.md). Codex wrote the analysis,
  reviewed the marked sequences against source lines and ran the separate recount.
