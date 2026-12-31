# T-2399 · The quieter part of a turn tracked the marked start before it too

**The forecast missed its timing check.** On 430 development returns and 67 later returns, aligning the same motion profile to the marked start saved 1.96% and 1.36% in squared error compared with the projected beat. The later gain was **1.63% in movement already recorded before the return**. The quieter part can line up with a mark even before the sound could have prompted it.

2026-12-25 · @SeiOkami with OpenAI Codex · [#3131](https://github.com/DenisSergeevitch/whales2human/pull/3131) · Exploratory follow-up to [T-2399](https://github.com/DenisSergeevitch/whales2human/pull/2399) · [Plan frozen before scoring](https://github.com/SeiOkami/whales2human/blob/1b521bbdfcf4c7a974fe0da342c8bda61e4874ed/experiments/recheck-return-clock-profile/plan.md)

## What moved with the mark?

Two starts by the same local role project the expected time of a third. When a return is marked within 0.6 s of that beat, does the tag wearer's quietest movement occur earlier after an early return and later after a late one? The [original test](https://github.com/DenisSergeevitch/whales2human/blob/8d2b836245a5619f098f2ba48526efda2dee8cf8/theories/failed/listener-shift.md) used an early/late indicator and two one-second movement windows. [T-642](../current/expected-turn.md) used presence of a mark. Here we predict shape across eight half-second intervals from one to five seconds after the projected beat. We use those same outcomes even when the mark comes early or late. Removing each opportunity's mean isolates the shape of the angular rate.

At 0.6 s after the projected beat, both forecasts have the same pressure, motion and calling history from before the return band. Both have the earlier interval and size of the timing error. One measures the position of its trained profile from the projected beat. The other shifts by the exact displacement of the marked start. The decoy takes a displacement from the next chain on the same day. A shared swimming rhythm or movement-dependent annotation could explain the timing of both the observed start and the wearer's motion. The [movement guide](../current/listener-summary.md) collects related tests.

## Paired forecast losses

Equal-date mean squared error in centered log angular rate. Lower is better. The early control measures movement from five to one seconds before the projected beat, using correspondingly earlier history and the actual timing error retrospectively.

| Outcome window | Panel | Zero shape | History | Projected beat | Marked start | Decoy | Saving vs beat |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| After return | Development | .167089 | .172564 | .169158 | .165844 | .170226 | +1.96% |
| After return | Later | .164940 | .168513 | .159535 | .157373 | .159869 | +1.36% |
| Before return | Development | .212829 | .205421 | .187077 | .190205 | .190364 | −1.67% |
| Before return | Later | .140485 | .141484 | .120338 | .118374 | .122976 | +1.63% |

The two after-return fits favored the marked start over the beat, the decoy and the history and zero forecasts. The return template at average development history had its minimum at the 2.75 s bin center, below both endpoints, as required. The later lead control blocked the timing conclusion. The strict click and timing screen additionally reversed the development comparison on 129 returns, from .181997 for the beat to .184822 for the marked start (−1.55%). On 22 later returns under that screen it went from .184873 to .181878 (+1.62%), still behind the zero shape (.180484). Without compass-corrected 114b the gains against the beat were +1.74% development and +1.01% later.

| Date | Tag | Early / late | Chains | Projected beat | Marked start | Decoy | Saving vs beat |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 4 / 2 | 2 | .117477 | .114084 | .118918 | +2.89% |
| 2014-04-24 | 114b | 5 / 8 | 3 | .273314 | .268599 | .273101 | +1.73% |
| 2014-04-29 | 119a | 10 / 11 | 3 | .157751 | .153731 | .159043 | +2.55% |
| 2015-03-02 | 061b | 127 / 114 | 75 | .118328 | .117970 | .119409 | +0.30% |
| 2015-03-19 | 078a | 9 / 13 | 10 | .137790 | .137485 | .135613 | +0.22% |
| 2015-03-26 | 085a | 31 / 34 | 22 | .183363 | .178838 | .189613 | +2.47% |
| 2015-03-31 | 090a | 33 / 29 | 24 | .196080 | .190205 | .195885 | +3.00% |
| 2015-04-07 | 097a | 10 / 6 | 4 | .107168 | .108041 | .110441 | −0.81% |
| 2015-04-10 | 100b | 22 / 19 | 14 | .271743 | .270425 | .273114 | +0.49% |
| 2016-04-12 | 103a | 5 / 5 | 8 | .099694 | .093653 | .096051 | +6.06% |

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev ([#4587](https://github.com/DenisSergeevitch/whales2human/pull/4587)):* with the [drifting posture put right](../../experiments/posture-audit/second-round.md) the saving on 19 March 2015 is −0.11%, not +0.22%. The result stays: the forecast misses its timing check on the later dates.

On removing each development group and refitting, development gain ranged from +1.48% to +2.65%. It was +2.29% without the busiest date, 061b. Leaving out each later day gave +0.12% to +2.50%. These are sensitivity ranges across dates and recurring wearers. The marked-start forecast won on 271 of 497 individual opportunities. Both individual extremes were on 061b. The largest saving was .75536 to .67024, and the largest loss was .60024 to .65272. At the date level 103a gained the most in absolute error, .00604, and 097a lost .00087.

The synthetic profiles changed which clock won as planned. With the beat plant, beat versus return errors were .001835 versus .004734 in development and .001835 versus .004237 later. With the return plant they were .004825 versus .001973 and .003908 versus .001856. These are idealized shapes without observational noise. They check that the clock comparison can distinguish the two timing rules at the planted shape. They give no sensitivity bound for a biological effect.

## Opportunities, source assignment and limits

The initial 1,592 same-role pairs lost 286 to gap limits, 228 to an earlier mark before the band, 63 to competing clicks and 96 to the issuance spacing screen. Of the 919 slots left, 417 lacked a listed return. The 502 issued marked returns included five in a portion of 106a with insufficient attachment support. All remaining 497 had continuous sensor samples within the planned coverage rules. The parent-rule replay also yielded 497. Every retained return matched a parent case by its three row locators. The other five were issued under the causal spacing procedure and omitted afterward by the attachment gate. The 417 unmarked slots do not establish silence.

The development dates have 139 chains and the later dates have 26. Both signs occur on each date. All ten dates, along with overlapping reannotations and other views, have been used before. The two FORK dates stay together in cross-validation and group deletion. The comparison is conditional on retrospective marks in the S19A table and nominal 10 Hz sensor time. The table supplies neither confirmed source localization nor direct arrival paths. Different animals can share a local role, and we cannot measure sender movement or determine whether the wearer heard a mark. The result rejects the specified response-timing forecast on these data and leaves weaker or different responses open. A decisive repeat needs new synchronized tags on both independently identified whales, continuous motion before the call and verified first click arrivals.

## Replay

Use the pinned [S19A retagged CSV](../../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant from Dominica Sperm Whale Project recordings. Its separate table terms are unclear. Use the ten original [S06 v2](../../SOURCES.md#s06-depth-and-posture) 10 Hz MATs by Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen, CC BY 4.0, with hashes from the [manifest](../../experiments/inputs.sha256). Place the inputs outside the checkout. Only aggregates and original code are included. Tested on Python 3.11.9, NumPy 1.26.4 and SciPy 1.16.2.

```sh
python -I -B experiments/recheck-return-clock-profile/score.py RETAG_CSV S06_DIR
python -I -B experiments/recheck-return-clock-profile/check.py RETAG_CSV S06_DIR
```

The commands also accept more than one S06 directory if the exact files are split. With the optional `--cases` argument to the scorer, write the complete case-loss table to a private path. OpenAI Codex wrote both programs. They share the immutable settings, file verification and sensor reader with the published 114b repair. The second rebuilds the opportunities, derives quaternion distances independently and fits by augmented least squares. It matched issuance, chain membership and coverage on all ten dates and the forward and earlier case losses within 1.1 × 10⁻¹⁴. Thirty prefix checks verified that removing later annotations and sensor samples left issued forecasts fixed through the tested cutoff.
