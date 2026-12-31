# Does one late click stretch the next complete gap in another coda?

[T02 · Shared rhythm](../current/shared-rhythm.md) · [#3686](https://github.com/DenisSergeevitch/whales2human/pull/3686) · @ormeilu with OpenAI Codex · 27 December 2026 · [First plan](https://github.com/ormeilu/whales2human/blob/2103f4863f5444e845bdd79fa3a62384c69eb257/experiments/late-flanks/plan.md) · [Method and follow-up](../../experiments/late-flanks/plan.md)

**Retire the half-delay forecast.** One voice A clicked later than its opening rhythm predicted while B was already clicking. On 146 marked intervals, B's own trajectory and local pace gave **22.905 ms** mean absolute error. Adding half of A's delay raised it to **24.089 ms**. Restricting A to clicks known to be interior because A clicked again gave **21.846 → 23.096 ms** on 107 intervals. These reused annotations cannot tell us whether a whale heard the late click.

## Which gap could change?

[An overdue click in #1534](https://github.com/DenisSergeevitch/whales2human/pull/1534) often meant the end of a coda. Here we require the click to arrive. [#3324](../current/coda-in-progress.md) looked at the wait in progress and [#3506](https://github.com/DenisSergeevitch/whales2human/pull/3506) at another voice's entry. Here both trains are under way. In time order,

```text
B        click -------- L ...................... R -------- next click
              earlier gap      D   late click       next gap
A        previous click -------|-------*
```

A's prefix through its second, third or fourth click sets the expected time D. Only after D can a listener suspect a delay on that clock. At R, B's third to fifth click, the observed delay X is available on the tag. Predict B's next interval from similar prefixes on development dates outside that group and recent calls in the same scene. Add X/2. For the backwards control, add exactly the same amount to a prediction made two B clicks earlier, using only the prefix then available. That gap had already ended at L. The two scored intervals share no boundary click. [T-3207](../current/interior-gap-covariance.md) explains why that matters.

The backwards error rose **59.009 → 61.279 ms**. The update lost 1.184 ms going forward and 2.270 ms going backward. Beating the placebo by 1.086 ms therefore gives no gain over B's forecast. Repeating the straddling gap alone erred by 67.798 ms. The update improved 53 intervals and hurt 93. The one-sided group sign-flip tail was 669/1,024. Omitting one group at a time without refitting gave savings from −3.281 to +0.252 ms. Dropping March 2 alone gave +0.016 ms. Recurrent animals and shared training libraries limit the sign comparison.

For example, on March 2, B line 9, A line 10 click three, the delay was 14.170 ms. B's next gap was already 11.192 ms shorter than forecast. Adding 7.085 ms increased that error to 18.277 ms. In contrast on April 16, B line 3249, A line 3248 click four, the update saved 12.178 ms. Simply repeating B's last interval missed by 1.683 ms there.

## Could a different fraction rescue it?

Even a fraction chosen **after** seeing every answer cannot meet the stronger 1 ms standard in the plan. For each common fraction from zero to one, take the smaller of forward saving and its advantage over backwards saving, then the worst of the full panel and every one-group deletion. Its maximum is **0.00318 ms** at a fraction of 0.02521. This is a bound on these scores, far below credible timing precision. It does not estimate a reaction time.

One can check the bound without optimizing across all the groups. Omit April 16, which had one scored interval. The forward advantage over the backwards update is piecewise linear. It can turn only where a prediction hits an observation. Checking those points and both ends gives the same maximum, so a rule that must work after every deletion cannot do better. Even allowing a different fraction for each deletion and ignoring the backwards comparison, the weakest deletion caps forward saving at 0.07531 ms. This leaves other response shapes and times open.

## Coverage and timing

From 3,933 [S19A](../../SOURCES.md#s19a-retagged-deployment) rows, one recorder per date leaves 3,071, with 12 truncated at a bad or unavailable interval or the 40-gap limit. Of 3,504 B landmarks, 222 had no earlier other row, 2,371 missed the role or position rule, 33 failed the deployment window, 142 had short or shared prefix marks, 321 had deadlines outside the gap, 42 had no return before R and 176 returned by the deadline. Of **197** forecasts, **137** were later confirmed interior. **51** lacked a next B mark. None had a listed wait over 550 ms. Follow-up conditions can select which changes remain visible.

| Date | Tag | Issued | Scored | B rows scored | Own error (ms) | With delay (ms) |
|---|---|---:|---:|---:|---:|---:|
| 2014-04-16 | 106a | 1 | 1 | 1 | 41.88 | 29.71 |
| 2014-04-24 | 114b | 2 | 1 | 1 | 3.26 | 10.01 |
| 2014-04-29 | 119a | 6 | 5 | 4 | 11.92 | 15.16 |
| 2015-03-02 | 061b | 81 | 62 | 57 | 20.59 | 32.57 |
| 2015-03-19 | 078a | 17 | 14 | 12 | 11.49 | 25.59 |
| 2015-03-26 | 085a | 31 | 20 | 17 | 20.12 | 21.21 |
| 2015-03-31 | 090a | 23 | 17 | 14 | 11.76 | 13.29 |
| 2015-04-01 | 091a | 0 | 0 | 0 | – | – |
| 2015-04-07 | 097a | 2 | 2 | 1 | 29.41 | 28.34 |
| 2015-04-10 | 100b | 6 | 5 | 4 | 22.89 | 24.68 |
| 2016-04-12 | 103a | 26 | 17 | 13 | 74.55 | 56.86 |
| 2016-04-24 | 115b | 0 | 0 | 0 | – | – |
| 2016-05-12 | 133a | 1 | 1 | 1 | 8.48 | 11.01 |
| 2016-05-13 | 134a | 1 | 1 | 1 | 10.09 | 11.11 |

Average within B row, then within each group joining dates up to three days apart, then equally across 10 represented groups. The 146 scores cover 126 B rows and 126 A rows. One recorder per date avoids counting tag copies as encounters. All 14 dates were examined previously. Only the seven through March 31 supplied training candidates, excluding the query group. The same-scene history uses earlier marks on the query tag. Shared activity, overlapping call types and preferential annotation remain possible. We did not condition on depth or motion.

Under the [direct-path scenario](../../experiments/coda-in-progress/clock-plan.md), the actual return was too late to initiate L in **140/146** and uncertain in six. Even the deadline falls too late in **121/146**, uncertain in 25. The return precedes R in 130 and the next click in all 146 under those bounds. A further 50 ms tolerance on each side leaves 96 and 145 respectively. Timing permits a reaction in some cases without establishing hearing. Focal labels can follow loudness. No independent localization, raw peak verification, proof of attachment or continuous detection comes from this table.

| Planned sensitivity | Scores | Own → with delay (ms) |
|---|---:|---:|
| Deadline definitely after L and return definitely before R | 105 | 26.912 → 26.372 |
| Same with 50 ms extra uncertainty | 41 | 30.472 → 31.256 |
| Remove linked rows, full-row shared or short marks and similar shapes | 116 | 24.029 → 23.822 |
| Move A 5 ms earlier and select again | 172 | 22.164 → 23.760 |
| Move A 5 ms later and select again | 164 | 22.948 → 23.865 |

**After scoring**, we combined the first and third screens and required a further A click. On 64 intervals the update saved 1.224 ms, but lost 0.799 ms without April 12 and 0.602 ms without April 16. In 89/146 primary cases the backwards forecast starts from B's first click with no current gap. Requiring at least one preceding gap on both sides leaves 57 primary intervals, saving 0.134 ms. On the combined screen this leaves 23 in five groups, 27.711 → 27.364 ms. Repetition alone gave 16.509 ms. The sign of a small gain depends on which opportunities we can measure.

The next test needs new synchronized, localized calls with competing peaks retained, multiple B gaps before the projected deadline, and coverage through both continuations. Compare similarly timed overlaps with matching B rhythms, movement and phase where the same A prefix sometimes returns on time. Keep interruptions in the risk set. These data cannot exclude smaller or selective reactions.

## What if a continuation was unmarked?

2026-12-31 · @SeiOkami with OpenAI Codex · [#5270](https://github.com/DenisSergeevitch/whales2human/pull/5270). The [issued-opportunity audit](../../experiments/recheck-late-flank-followup/README.md) recovered the comparison above. Across all 197 forecasts, the observed contribution is −0.61587 ms with weights fixed over issued opportunities. Even with no added clicks, omitting group 061 gives +0.33256 ms and omitting 078 gives +0.70501 ms. The outer interval for the full roster is [−2.90157, +1.66983] ms. Three hypothetical continuations yield +0.06424 ms under the timing and annotation constraints. This is a sensitivity result for unknown next gaps. To resolve it, verify candidate marks and continuous coverage after each unresolved landmark.

## Replay and credit

Python standard library (tested on 3.12.14 and 3.15.3). Save the [pinned table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) outside the checkout as `$CSV`. DSWP field recordings, Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026) retagging, [S19A terms and digest](../../SOURCES.md#s19a-retagged-deployment), separate dataset terms unclear. Use the bundled [#3074 links](../../tools/coda-pairs.md) and [#1632 provisional wear limits](../../experiments/behaviour-labels/README.md) derived from [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al. v2, CC BY 4.0. No new recordings or redistributed rows.

```sh
python3 -I experiments/late-flanks/run.py "$CSV" > /tmp/late-flanks.txt
python3 -I experiments/late-flanks/check.py "$CSV" /tmp/late-flanks.txt
```

Codex designed the comparison and wrote both programs. The first verifies all three hashes and prints every scored case as tag, B line and ordinal, A line and return ordinal, interior and full-row screen flags, delay, signed forward and prior residuals, repetition error, then five timing margins in plan order. Lines include the header as one. The second starts from A returns instead of B landmarks and independently checks the 197 decisions, 146 scores and residuals. Expect savings −1.18374 and −2.26978 and the single-deletion bounds above. This checks arithmetic on the same recordings.
