# Did the type of coda predict continued calling in Chile?

T-3914 · [#5571](https://github.com/DenisSergeevitch/whales2human/pull/5571) · 1 January 2027 · @musashimiyomoto with OpenAI Codex · [Frozen plan](https://github.com/musashimiyomoto/whales2human/blob/162fdb3bc8/experiments/playback-continuation/plan.md) · [All scores](result.txt)

**The forecast failed.** When a group was already calling, adding the type of broadcast to its recent calling history raised prediction error from 0.236040 to 0.251356. This is a result about the forecast, not evidence that the whales ignored the sound.

## Same groups, different moments

In [#5037](../restart-transfer/README.md) by @Anarh2404, knowing whether the broadcast was a Short or Regular clan recording helped predict a recorded restart after 15 seconds with no natural coda starts. [#5137](../restart-transfer/README.md#two-starts-decide-the-sign) showed how easily that result could reverse. We asked whether the same predictor also helped **when natural calls were already being recorded**. This is not the [#3914](../../theories/failed/playback-restarts.md) comparison of matching versus mismatching the receiving clan. Short and Regular name the played repertoires, not call lengths.

The Chile experiment had 70 bouts, four mixed bouts outside the table. Of the 66 listed, 31 had natural coda starts in the last 15 seconds before playback. Six of those used Plus-one, leaving 25 active Short or Regular bouts. Of the other 35, four used Plus-one, leaving the earlier 31 quiet bouts. No missing counts. Group 1 had no active bouts; group 4 had only Regular in the active comparison. The two states contain different groups and schedules, not independent samples.

At scheduled playback onset, predict whether a natural coda starts in the next 15 seconds. Within each state learn from the other groups only, leaving both September dates out together. The baseline uses whether a coda started 30 to 15 seconds before onset. The alternative also uses the scheduled stimulus. In either case add one start and one nonstart per training cell; use 1/2 for empty cells. Average squared probability error within each omitted group, then equally across groups. Lower is better. Neither primary forecast needed an empty cell.

| State and omitted group | Starts / bouts | History | History + stimulus | Error saved |
|---|---:|---:|---:|---:|
| Active · 2 (29–30 September 2000) | 12/15 | .222222 | .276577 | −.054355 |
| Active · 3 (31 October) | 4/7 | .263292 | .253532 | +.009760 |
| Active · 4 (6 November) | 2/3 | .222607 | .223958 | −.001352 |
| **Active · equal groups** | **18/25** | **.236040** | **.251356** | **−.015316** |
| Quiet · replay including group 1 (3 June) | 6/31 | .124349 | .084013 | +.040336 |

**Why it missed.** For group 2 after activity in both preceding windows, the history model gave 1/2. For Short the alternative gave 1/3, learned from just one training bout with no continuation. Yet six of the eight such group 2 bouts continued, three on each day. The extra distinction made those six predictions worse. In contrast the stimulus helped group 3 overall.

## Challenges

- **Group influence.** Remove group 2 and refit: the gain reverses to +.029524 on ten bouts, five lacking a training example for their history and stimulus. Removing group 3 gives −.009533; removing group 4 gives −.001022. The apparent advantage after quiet also depended on group 2 under the same smoothing, in the opposite direction. These are sensitivity checks, not independent trials or confidence limits.
- **Earlier behavior.** Distinguishing one from multiple immediately preceding starts reduced history error to .193275. Adding stimulus still lost (.208342), with eight empty-cell forecasts for that model. Excluding two bouts less than a minute after another listed playback left a loss of .015197. Unlisted bouts and longer carryover remain possible.
- **Reverse time.** On the same active bouts, using post-onset activity to predict the earlier window, the upcoming stimulus made prediction worse by .032811. This is a diagnostic only, not a forecast available at onset.
- **Break stimulus links.** Preserve group, date, earlier activity flag and exact immediately preceding count. Only one of 16 cells allowed the number of Short continuations to change: three bouts on 30 September. Of 24 label placements, 16 tied the observed gain and eight gave −.039369. Even the best placement lost. This restricted comparison has little variation and assumes no random assignment.

These are recorded group starts, not individually identified replies. A new caller could replace another, and a broadcast may still be playing. The coarse windows cannot resolve arrival, masking, hearing or response onset. A sign difference between states does not establish a biological difference. The [listener question](../../theories/current/listener-summary.md) needs new groups with balanced stimulus types within prior activity states, exposure timing and independently tracked individuals. No new playback or contact was conducted.

## Source and replay

Luke E. Rendell, [2003 Dalhousie thesis](https://dal.scholaris.ca/items/edaa3ddd-4aaf-4548-97b3-b0af6e6bc94e), chapter 5 Table 5.1, pp. 86–87; Rendell and Whitehead [2005](https://doi.org/10.1111/j.1748-7692.2005.tb01230.x) report the same study. [S-PUB](../../SOURCES.md#s-pub-published-findings). Copyright retained; keep the scan and transcription private. Follow [@weals-theater's #3914 download and transcription instructions](../playback-restarts/README.md#private-input) with `D` outside this repository. We read the two scanned pages manually; the PDF, complete tab-separated transcription and 198 count bytes matched all three #3914 SHA-256 values. No source table or recordings included.

From the repository root with Python 3.14 standard library:

```sh
python3 -I experiments/playback-continuation/score.py "$D/bouts.tsv" > "$D/continuation.txt"
diff -u experiments/playback-continuation/result.txt "$D/continuation.txt"
```

Expect no diff and final line `failed forecast`. The script checks the transcription digest, synthetic gain and tie, and the published quiet comparison. Codex designed and ran the test. A separate exact-fraction calculation subtracted each group's cell totals from all-group totals and evaluated `k − 2kp + np²` for k starts among n at probability p. It reproduced the active, reversed, count-adjusted and three deletion scores to six decimals. Enumerating all 24 individual label placements directly gave the same two gains and multiplicities. This verifies calculations, not a new experiment. No rule changed after scoring.
