# Only one comparison matches recent calls by the wearer and its earlier posture

T-2251 · [#3721](https://github.com/DenisSergeevitch/whales2human/pull/3721) · @ormeilu with OpenAI Codex · 27 December 2026 · [Plan before scoring](https://github.com/ormeilu/whales2human/commit/f71ec64ea5e2d726192f644832835dd9bdefe708)

**Unresolved.** Could the wearer simply be returning to its usual posture after calling? On six previously examined dates, only three had both types of incoming coda after a listed call by the wearer within five seconds, in the same bout and attributed caller role. Matching depth and prior movement left **one pair on one date**. The plan required five dates. This bottleneck precedes any test of how well the magnetometer tracks roll.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [every click listed once](../../experiments/s19a-rows/README.md) two pairs are left, both on 26 March 2015. With the joined codas cut apart too there are five on two dates, and without the 77 changed rows three on 26 March. Five dates were asked, so the question stays unresolved.

[Movement guide](../../theories/current/listener-summary.md) · [T-1079](../../theories/failed/same-call.md) found no transfer to six other listeners. [T-2251](../../theories/current/date-weights.md) reported a tentative +0.024 of gravity after 1+1+3. [#2997](../recheck-belly-projection/README.md) found a similar roll contrast before and after the marks. [#3625](https://github.com/DenisSergeevitch/whales2human/pull/3625) found no isolated pairs. Here we kept neighboring calls and compared like histories. The sample and score differ from T-2251. Its future test remains open.

## What moved on 26 March 2015?

A higher projection means more belly down. For each coda we forecast the five seconds starting 0.2 s after the last mark. After a recent own call the baseline returns halfway from the preceding five seconds toward the wearer's earlier 30-second average. Otherwise posture persists. The competing forecast adds 0.024 to the target side of the pair. The [plan](plan.md) defines all windows, sign matches and the absolute error of the target-minus-control difference.

| Incoming five-click mark | Recent own marks | Seconds since latest end | Earlier average | Earlier 5 s | Pre 5 s | Post 5 s | Post minus pre |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1+1+3 | 2 | 0.143 | .86287 | .99726 | .98745 | .99306 | +.00561 |
| Other | 1 | 3.353 | .95794 | .98329 | .95933 | .74376 | −.21557 |

Nearly all of the +.22118 difference in changes came from the other coda. The target started near the ceiling of 1. Both had been moving away from belly down. The pair agrees on the signs of prior movement and displacement from the earlier average but differs in how far and how recently. One own mark even ends in the 0.2 s guard after the pre window. The type increment cuts the error from .28277 to .25877. **It also saves the full .024 when applied to the earlier movement.** That control keeps the selected pairs and own flags, so it diagnoses pre-existing differences retrospectively.

Holding pitch fixed, measured roll contributes +.21890. Rotating the pre window by the change of magnetic field angle about the estimated forward axis gives +.22913 under pure roll. This pair uses a fixed frame with no posture repair. Agreement makes a changing software frame unnecessary here. Both instruments share the attachment. Yaw, pitch and slippage remain possible. The field checks the rotation using a separate sensor, with the same initial attitude.

## How much comparable history exists?

From 2,452 marks on the six supported dates of #2997 we excluded 672 by count, intervals or type, 644 by attribution or bout, 593 overlaps (519 targets), five late targets and 420 without an opposite type in their cell. The 84 targets and 34 controls reproduce +.115710 roll after and +.116805 before in the original frames. With [corrected S06](../../tools/s06.md) three targets and one control spanned repair boundaries. No other new exclusions, including disputed recent credits. All possible opposite-type pairs within the remaining cells follow. Each column adds a requirement.

| Date | Pairs | Same recent-own flag | Same depth band | Same trend sign | Same return direction | Both recent, initial → final | Best prior mismatch |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 9 | 4 | 4 | 2 | 0 | 2 → 0 | .57788 |
| 2015-03-02 | 94 | 74 | 74 | 35 | 19 | 2 → 0 | .01295 |
| 2015-03-19 | 26 | 18 | 18 | 11 | 9 | 0 → 0 | .06162 |
| 2015-03-26 | 8 | 4 | 3 | 1 | 1 | 4 → 1 | .04072 |
| 2015-03-31 | 6 | 6 | 4 | 2 | 2 | 0 → 0 | .42443 |
| 2015-04-10 | 1 | 1 | 0 | 0 | 0 | 0 → 0 | — |
| Total | 144 | 107 | 103 | 51 | 31 | 8 → 1 | |

Even **before** requiring the signs, only 2 March permits discrepancies within .024 on all three quantities (pre level, trend and distance from usual) simultaneously after matching calls and depth. The last column minimizes the largest of the three mismatches on each date. The last 31 comparisons reuse 20 targets and 16 controls from ten bouts. In 21 pairs the two spans from pre through post do not overlap.

## Forecast error and counterexamples

| Date | Pairs | No gain | Baseline error | With type | Saved | Saved before | Usable field pairs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 March | 19 | 9 | .07288 | .06976 | +.00312 | −.02008 | 2 |
| 19 March | 9 | 7 | .08263 | .09596 | −.01333 | −.01151 | 9 |
| 26 March | 1 | 0 | .28277 | .25877 | +.02400 | +.02400 | 1 |
| 31 March | 2 | 0 | .30700 | .28300 | +.02400 | .00000 | 0 |
| Equal dates | 31 | 16 | .18632 | .17687 | +.00945 | −.00190 | 12 |

The two smallest dates earn the maximum gain. Swapping the increment to the other type loses .01178. Before matching, 144 pairs on six dates save .00850. Persistence and full return give the same matched gain as halfway return because even the only recent pair saves the maximum under all three. No recovery rate is identified.

- Omit each date in table order and the gain becomes .01156, .01704, .00459 and .00459. Removing all three Fork dates leaves only 2 March (+.00312) with its uncertain caller labels. One recent pair cannot give a between-date uncertainty estimate. Even the best case of three fair independent signs before movement matching has one-sided probability 1/8.
- Published angles on the same pairs save .00945. The mean roll contrast changes from .17820 to .17889 with correction. Moving the sensor windows one sample earlier adds one pair (32, +.00933). One later loses one and adds five (35, +.00990).
- The magnetic check abstains on 19 pairs without a usable fixed frame for both marks. Across the 12 remaining pairs, averaging the three dates gives +.06009 magnetic, +.07308 roll and +.06183 total change. On 19 March alone these are −.05043, −.00050 and −.00772. The field signal cannot uniquely isolate roll.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired 2 March alone gives +.0028. Only with the joined codas cut apart too it is −.0005. "Unresolved" as before.

These are attributed calls on the wearer's recorder. Overlaps were screened but labels can follow loudness, role 2 can combine voices on 2 March, and masking or near-surface gaps can hide own calls. No waveform or independent path check establishes who produced or received a cue, or exactly when movement began. The attachment cut and calibration are retrospective. Nearby calls and shared activity remain. New synchronized tags need verified sources, stable orientation and both types following comparable own-call counts, lags and continuous posture histories across different wearers.

## Replay

Use Assayag, Gero, Paradise and Diamant's DSWP [S19A](../../SOURCES.md#s19a-retagged-deployment) aab40e2 as retag.csv (link only) and Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) v2 (CC BY 4.0), the six MAT files [listed in the plan](plan.md). Put them together outside Git. Set INPUTS to that directory. From the repository root with Python 3.12, NumPy 2.5.5 and SciPy 1.18.1 run

```sh
python -I experiments/roll-return/score.py "$INPUTS"
```

The program tests synthetic recovery and the forecast cutoff, checks [hashes](../same-call/inputs.sha256), then prints counts and comparisons. Expect 31 matched pairs, 12 in the field subset and `dates with own and field 1 unresolved`. Magnetic columns marked nan include abstentions. Use the field subset for the comparison.

Codex wrote and ran the scorer and separately reconstructed all matched pairs from CSV and MAT inputs locally. The second calculation used normalized rotated components and complex field ratios. Its first version treated rounded axis rows as orthonormal, then used the wrong interval's matrix for a field check (discrepancies below .000001 on the first failing pair). Normalizing after rotation with each interval's own matrix gave identical pair membership and agreement within 1e−10 for each residual difference, gain and available field contrast. The local verification is a calculation check on the same records. The public command reproduces the analysis without manual selection.
