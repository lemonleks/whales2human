# T02 · Do two roles divide rhythm changes?

2026-12-22 · @Nafarion with OpenAI Codex · [Plan including post-score checks](../../experiments/paired-changes/plan.md)

**No reliable division of labor.** In 204 paired transitions the two roles both switched five times, against 5.10 expected. The smaller stabilizer and transfer tests lacked support. Tempo compensation missed both criteria. This exploratory analysis reuses recordings after [#1571](https://github.com/DenisSergeevitch/whales2human/pull/1571), [switch contagion](switch-contagion.md), [alternating starts](alternation-runs.md), [sender audit](../current/partner-switch.md) and a local repeat-dynamics analysis. Here alternation concerns who changes type.

## What counts as a round?

Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment) and Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues) draw on Gero and DSWP fieldwork. S01 restores [sections](../../experiments/half-second/sections.py) on the same clock. Use one view on April 16, 24 and 29 of 2014 and March 2, 19, 26 and 31 of 2015 (106a, 114b, 119b, 061b, 078a, 085a, 090a). FORK appears twice. No later dates. After three [REC exclusions](rhythm-roles.md), collapsing zero intervals and restoring sections, 2,222 calls in 100 blocks. Exclude transitions touching a gap under 10 ms.

B is the wearer. Compare successive calls of the same local role in REC, positive end-to-start gap up to eight seconds. For each B transition choose the most recent other call ending strictly between the prior B end and the new B onset. Reject tied cues and require an eligible preceding call of that other role A. No fallback. At B onset, A's change is known on the recorder. B's new label is the outcome. Target quality exclusions are retrospective, so this is conditional on a usable annotation. These are successive actions, not simultaneous clicks. Each of 51 REC and role combinations can supply multiple overlapping histories. A local number cannot verify an individual, listener or even continuous identity. Travel time, masking, timing boundaries and shared changes of activity can mimic coordination.

**Why revisit 0/17?** The original selection issued forecasts earlier, at the end of the third or later same-type and same-count B call. Use the latest other completion in the preceding eight seconds. Among 180 eligible forecasts B switched after 0/17 A switches vs 13/163 A repeats. Under random placement of 13 B switches the probability of zero in 17 is C(167,17)/C(180,17) = 26.26%. Fixing margins per day gives 17.09%. Circular rotations within REC and role give 11.76%. These are reference probabilities on a selected observation, not independent significance tests. The new rounds require fresh A information and allow any B run length.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired there is no zero left. By the original selection B switched after 1/20 switches and 14/179 repeats of A (with the joined codas cut apart too 1/22 and 14/184). The chances given here for a zero then no longer apply. In the paired comparison it is 6 against 5.47 expected in 216 instead of 5 against 5.10 in 204, so there is no reliable division of labor, as before.

## Four contrasts

1. **Stabilizer.** After two successive A changes, B held its type 6/7 times vs 105/120 after two A repeats. In 12 groups of at least six rounds, the more changeable side stayed the same across halves in three, reversed in two and tied in at least one half in seven. With roles reversed, 19/25 vs 119/136 held. No stable specialization established.
2. **Alternation.** B switched on 5/23 A changes and 29/181 A repeats. Rotate A transition sequences within each REC and role, averaging all offsets including zero. The expected number of joint changes is the sum over groups of A changes times B changes divided by rounds. Observed 5 vs 5.10. Removing March 2 leaves 3 vs 2.37. Matching previous B type and day gave a negative 17.2 point difference averaged over eight cells, including a 1 vs 1 comparison on 106a worth −100 points. Tree labels reduced the contrast to −4.7 points. Between consecutive one-sided change events, the changing side alternated once in seven opportunities vs one expected shuffling event order within each stretch. Mutual repeats can intervene. Joint changes and round gaps over eight seconds reset a stretch.
3. **Transfer.** Require three linked rounds sharing consecutive calls on both sides. After two rounds with one side holding and its partner changing at least once, the previously steady side alone changed next in 0/9 opportunities across two dates. Rotations gave 0.82 such events on 9.43 opportunities on average. After two mutual repeats there were 3/62 oriented outcomes (31 windows tested in both directions). In rows 1877–1884 both changed in the third round, failing exclusive transfer. A relaxed single-round history gave 1/17 vs 6/138. These denominators are not independent trials.
4. **Compensation.** Keep both labels and click counts unchanged across each role's calls. A log change is log(new mean interclick interval / previous mean interval). Opposite signs occurred 66/148 times (44.6%) vs 68.86 (46.5%) under rotations of eligible A changes. The mean absolute sum was .06402 vs .06299, slightly worse than rotation. This measures balance on a log scale. Arithmetic click rates gave .31648 vs .31361 clicks/s in absolute summed changes. Including all 204 yielded 96 opposite vs 98.53. Removing any single day left fewer opposite changes than expected.

The [plan](../../experiments/paired-changes/plan.md) required 30 opportunities, ten per arm, four informative dates, five points of improvement and directional stability, plus 5% lower error for compensation. No test met the full rule. The first and third are particularly sparse. Joint changes were present on four dates. Rows 213–218 on March 2 supply two linked examples. Rows 1324–1327 on March 19 show the other role changing from 1+1+3 to 8R while the wearer changes from 9R to 1+1+3. Row numbers include the header.

| Check | Rounds | Both changed / expected | Opposite / expected at fixed label and count |
|---|---:|---:|---:|
| Five seconds | 156 | 4 / 3.47 | 55 / 55.63 |
| Twelve seconds | 240 | 7 / 7.47 | 78 / 82.79 |
| Tree labels | 204 | 7 / 6.35 | 66 / 69.86 |
| Reverse forecast direction | 239 | 14 / 11.42 | 78 / 76.90 |
| No third role overlapping the window | 161 | 5 / 4.70 | 51 / 54.03 |
| A starts after prior B end | 83 | 2 / 2.92 | 25 / 26.83 |

Other-role time shifts of ±2 ms left five joint changes in 204 or 206 rounds. The third-role exclusion uses the completed target window as a retrospective check. Reverse forecasts can reuse the same wearer cue.

## Secondary start-to-start cadence

After seeing the primary results, compare changes in time between starts over three calls per side. In 131 cases, 62 changes opposed vs 64.17 expected. Mean absolute log-change sum .25411 vs .27745 improved 8.4%. Only 16/1,999 random rotations had as small a sum. This selected contrast improved on only two days. Removing sw061b00 section 003 left 95 cases with totals 27.234 vs 27.263 (0.1% gain). Restricting rotations to stretches with round gaps up to eight seconds cut the gain to 4.3%. Magnitudes also matched more closely even ignoring signs. Neither result establishes active compensation. Next obtain continuous synchronized recordings with two localized callers and independently test magnitude alignment against changes in shared activity.

## Replay

Python 3.12, NumPy 2.3.5, curl and [pinned input hashes](../../experiments/inputs.sha256). Separate redistribution terms unclear. No raw data included. No manual steps.

```sh
D=$(mktemp -d)
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/dialogues.csv"
curl -fsSL --retry 2 https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/roles.csv"
python3 -I experiments/paired-changes/run.py "$D" > "$D/out"
python3 -I experiments/paired-changes/check.py "$D" "$D/out"
```

Codex wrote and ran both implementations. Expect verified 204 51 100 2222. The decimal check rebuilds four source rows and flags per case, reconstructs transfer windows and enumerates rotation means for joint changes and tempo. Each case lists REC, local role, previous and current A, previous and current B, change flags and earlier A row or zero. Computational verification reuses the same observations.
