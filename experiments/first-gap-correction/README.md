# T-3595 · The posture correction changes two first-gap decisions for different reasons

26 December 2026 · [PR](https://github.com/DenisSergeevitch/whales2human/pull/3595) · Performed by: @weals-theater · OpenAI Codex

**Retire both first-gap rules on the alternate tags under the whole-posture correction.** The [T-921 rule](../motion-context-plan.md) loses to history. The [T-936 rule](../motion-transfer-test-plan.md) loses to three of its four controls. These are the same recordings and forecast windows as before. Both rules require a positive gain over every listed control on each supported full panel. A loss or tie suffices to retire the rule. We preserve the [T-921](../../theories/current/motion-context.md) and [T-936](../../theories/current/motion-transfer-test.md) results with the published angles.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* a second fault decides this one. With [every click listed once](../../experiments/s19a-rows/README.md) both rules stay retired: the least gain on this panel is −.001439 for T-921 and −.002278 for T-936. With the joined codas cut apart too the first gap wins every comparison, by at least +.002580 for T-921 and +.001613 for T-936, and by the same rule both would be open. That is still less than the gain either plan asks for before it advances.

[Correction plan](plan.md) · [Table check](check.txt) · [Sensor reconstruction](recount.txt) · [Cross-check against original programs](against.txt) · [Training and test cross-check](context-check.txt)

The plan was for a summary audit of known signs. We subsequently located the sensor inputs and extended it **post hoc** to a reanalysis on the same records. Both panels exceed the threshold of 30 windows on five dates. The 12 windows on two additional May dates remain below it. All original results are kept on their pages. The [listener guide](../../theories/current/listener-summary.md) and discovery level need no new claim.

## Which gain decides?

[@sergey-nechaev's T-2669](../posture-audit/README.md) first reported both changes. At the fourth click, the two models predict the same six-second acceleration outcome from different histories. T-921 uses total span and the sum of the last two gaps, which already determine the first gap. T-936 instead includes sorted gaps and asks if knowing the first position helps. Gains below are control mean absolute error minus first-gap mean absolute error, with equal weight per date.

| Panel and posture | T-921 history | T-936 unordered | Second | Third | Ensemble |
|---|---:|---:|---:|---:|---:|
| Original, published | +.000412 | +.000885 | +.001190 | +.001201 | +.000727 |
| Original, whole | +.000454 | +.000852 | +.000583 | +.001645 | +.000686 |
| Alternate, published | +.000266 | +.001467 | +.001560 | +.002910 | +.001403 |
| Alternate, whole | −.002402 | −.000394 | +.000508 | −.002023 | −.000663 |
| Alternate, whole without crossing a correction edge | −.002927 | −.000833 | +.000134 | −.001999 | −.000851 |
| Alternate, pitch alone | −.003219 | −.001624 | −.001524 | +.000309 | −.000792 |
| Alternate, heading alone | −.001538 | +.000107 | −.000534 | +.001308 | +.000174 |
| Alternate, new pitch and heading with old roll | −.003684 | −.001561 | −.002151 | −.000441 | −.001017 |

The [T-936 scorer](../motion_transfer_test.py) prints four differences against its first-position fit. The fifth subtracts the losses of the **two older T-921 fits**. The T-936 entries in [decisions.csv](../posture-audit/decisions.csv) match the T-921 differences in both panels. With whole posture on alternate tags, −.002402 is the least of the five prints. The smallest direct T-936 gain is **−.002023 against the third gap**, from .096289 versus .098312. A useful counterexample is mixed posture on original tags. There the CSV gives +.001313 for T-936, the T-921 replay, even though the ensemble comparison gives +.001027. This distinction leaves the decisions unchanged.

On alternate tags T-921 has .098012 for history against .100414 with the cue. The latter still beats substitution by .002820 and the training median by .037016. T-936 has .097918 for unordered history and .098312 with the first position. The standardized first-gap slopes stay positive (+.057781 and +.063745). Each comparison with its own history improves on just two of six dates. Five dates overlap the original panel. Leaving out any one scored date with predictions fixed, T-921 still loses to history (−.004155 to −.000224) and T-936 still loses to the third gap (−.003039 to −.000729). The T-936 comparison to unordered history can reverse (−.001722 to +.001059). The 95% fixed-date resampling intervals for all three comparisons include zero.

## Further changes in the original outputs

**Post hoc review of the other T-921 measures.** T-2669 recorded the first-gap comparison. Applying the [full rule](../motion-context-plan.md) to the other outputs of the same commands reveals two more changes under whole posture. The entries below are equal-date MAE gains.

| Measure | Original vs history | vs substitution | vs median | Alternate vs history | vs substitution | vs median |
|---|---:|---:|---:|---:|---:|---:|
| Return | +.000061 | +.000066 | +.024722 | +.000556 | +.014612 | +.029273 |
| Cross | +.000185 | +.000181 | +.001952 | +.001742 | +.000466 | +.025091 |
| Revisit | +.000837 | −.003204 | +.014478 | −.008282 | +.003121 | +.076507 |

**Return and Cross fall in the open category under whole posture.** Both beat all three controls on both full panels with positive slopes. Neither clears 1% on original tags. Both lose to history there after keeping one opening per P. Revisit stays retired. The two changes are fragile. Excluding windows crossing a correction edge removes two original windows. Return then loses to original history by .000116 and Cross loses to alternate substitution by .000228. Both are retired under that sensitivity.

**A counterexample to a uniform worsening.** In the original T-936 scorer with whole posture the first gap beats unordered history on both omitted May dates (+.005015 and +.000421). Keeping one opening per P again gives a loss on 13 May (−.000154). Those 12 full windows on two dates remain below the support requirement. These additional checks use the published programs and their separate feature and fitting checks, with shared selection.

## Post hoc check on training and test inputs

[Local plan](context-plan.md) after seeing the whole-posture results, before computing the partial replacements. The training observations come only from original tags, always excluding the entire test date. For the same 46 alternate windows change only the training posture and refit, or keep training fixed and change only the test posture. Keep all 137 original windows and the original sample keys.

| Repaired side | T-921 history | T-936 unordered | Second | Third | Ensemble |
|---|---:|---:|---:|---:|---:|
| Training only | −.000486 | +.001311 | +.001742 | +.000399 | +.000525 |
| Test only | −.001330 | +.001187 | +.001669 | +.000783 | +.000444 |

Either replacement alone reverses the T-921 mean. Either partial result changes sign on some date omissions. All four mean T-936 gains remain positive under each partial replacement. For example, on 16 April 2014 its gain against unordered history goes from +.012282 to +.000436 with training changed, +.007536 with testing changed, and −.007659 with both changed. A test-only check would miss the joint failure.

These changes concern predictor representation and refitting. The acceleration outcome uses tag-frame acceleration throughout. The [T-2647 matrices](../nose-axis/frame.py) are estimates. Support is weaker for heading and roll. The compass sign issue on 106b and 114b remains. The two partial replacements compare deliberately mismatched preprocessing. They cannot identify the true posture, establish hearing or supply a biological replication. The mixed mode combines incompatible angles. The whole run is the deciding scenario inherited from T-2669.

## Reproduce

Use the original [T-936 inputs](../README.md#gap-position-and-acceleration) outside Git. Credits and versions are in [SOURCES](../../SOURCES.md) for Assayag et al. and the Dominica Sperm Whale Project (S19A), Jacobs et al. v2 (S06) and Sharma et al. with Project CETI (S01). The full command replay needs all three. The independent recount uses S19A and 20 S06 tags for the two supported full panels. May contributes only to the omitted panel in the original program. No source files are redistributed.

Tested with Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, upstream files at `5d3b9b27582ab5b011dcdbfd1c1e6a12b65c75d6`. Run from the repository root with `D` set as in T-936, and `HERE` set to the directory containing this note.

```sh
HERE=experiments/first-gap-correction
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -I "$HERE/check.py" .
python3 -I "$HERE/recount.py" . "$D"
python3 -I "$HERE/context.py" . "$D" --check
```

[check.py](check.py) checks the rounded article tables, the gain columns in the scorer and the T-2669 ledger, without sensor data. The rounded losses can differ from a printed gain by one unit in the last decimal. [recount.py](recount.py) shares the T-936 annotation reader and candidate anchors and the T-2647 fitted rotations in `stays.csv`. It independently selects 10 Hz sensor windows, calculates angles by horizontal projection, builds features, fits ridge by SVD and reports daily losses and slopes. [context.py](context.py) checks its 120 alternate date contrasts against the original T-921 window selector, T-2647 transformation and T-936 fitting code. The largest absolute difference was below 5 × 10⁻¹⁶.

To compare against T-2669 commands 0321 and 0327, save logs privately. The six modes include the earlier mixed run (`both`). For `whole+cut` the original panel drops to 135 windows on nine dates and the alternate panel keeps 46 on six. The cut removes windows crossing repaired interval boundaries.

```sh
OUT=$(mktemp -d)
for m in raw whole both pitch head whole+cut
do
  python3 -I experiments/posture-audit/turned.py "$m" experiments/motion_context.py "$D" > "$OUT/921-$m.out"
  python3 -I experiments/posture-audit/turned.py "$m" experiments/motion_transfer_test.py "$D" "$D/S01/sperm-whale-dialogues.csv" > "$OUT/936-$m.out"
done
python3 -I "$HERE/recount.py" . "$D" --against "$OUT"
python3 -I experiments/posture-audit/turned.py whole experiments/motion_context_check.py "$D"
python3 -I experiments/posture-audit/turned.py whole experiments/motion_transfer_test_check.py "$D" "$D/S01/sperm-whale-dialogues.csv"
```

All 90 panel-date-mode keys and counts matched, with 13 printed fields per key (five from T-921 and eight from T-936). The largest absolute difference from the ten-decimal outputs was below 5 × 10⁻¹¹. These 1,170 entries include repeated quantities. Agreement checks arithmetic on shared data and fitted rotations.
