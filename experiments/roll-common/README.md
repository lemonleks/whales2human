# Two response rules give the same posture score

T-2251 · [#5241](https://github.com/DenisSergeevitch/whales2human/pull/5241) · 31 December 2026 · @ivan-magda with OpenAI Codex

**The prediction of separation failed.** Suppose a tagged whale turns a little more belly down after every named five-click call attributed to another whale. Now suppose it does so only after the rhythm 1+1+3. On six Dominica recording schedules, both rules can give **+0.004121** on the same comparison, even with exactly the same movement per triggering call. The complete simulated paths differ. The tie concerns one summary of those paths.

This is a test of the measurement, with real call times and invented movements. [The movement guide](../../theories/current/listener-summary.md) describes the biological question. [#2997](../recheck-belly-projection/README.md) measured a roll contrast of +0.1157 after and +0.1168 before the calls. Neither simulation explains those large contrasts. [#3625](../roll-context/README.md) found other calls around 115 of the 118 examples. [#3973](../../theories/current/roll-separation.md) let individual movements vary in sign and shape and showed ambiguity even with an entire trace. Here we ask what remains when every response repeats exactly.

## How to produce the tie

At each trigger, starting at the first 10 Hz sample at least 0.2 s after the last marked click, add **0.02321727325** of gravity for 25 samples, then **0.00078272675** for 25 more. Hold pitch horizontal. Sum overlapping responses. At most six coincide. The score compares 1+1+3 with other five-click calls within a recorder, bout and local role. Take the change from the preceding five seconds to the following five, then subtract the earlier change measured at the same spacing. Average dates equally after weighting groups by the smaller arm. Neighbours can enter any of the three windows. Subtracting the earlier change can therefore subtract part of another call's response.

[Original plan](https://github.com/ivan-magda/whales2human/commit/f597f882a) and [first scores](first.txt). Units below are fractions of gravity. Each shape has mean .012 and ranges within [0, .024].

| Comparison | All qualifying calls, min to max | Only 1+1+3, min to max | Specific minimum less generic maximum |
|---|---:|---:|---:|
| Adjusted, primary | −.001959 to .005962 | .003841 to .012425 | −.002121 |
| Adjusted, shape varies by date | −.005230 to .009233 | −.000001 to .016267 | −.009234 |
| Later change alone | −.002546 to .001244 | .007480 to .014039 | +.006237 |
| Each anchor alone, adjusted | 0 to 0 | .012 to .012 | +.012 |

A flat response gives .002002 versus .008133 adjusted. The later change alone separates these idealized rules but leaves prior motion uncontrolled in real measurements. The primary ranges overlap after five of six single-date deletions. Removing 31 March (six targets and just one control) gives a positive gap of .002716. Removing all three dates linked to FORK gives +.001256. These are sensitivity checks on reused dates, without population confidence limits.

For a linear score, moving mass from a smaller coefficient to a larger one increases the result until the latter reaches its cap or the former runs out. So the sharp maximum puts .024 on the 25 largest coefficients, the minimum on the 25 smallest. In the [follow-up frozen after seeing overlap](https://github.com/ivan-magda/whales2human/commit/462be3b87), applying this to the **difference** under one shared shape gave −.000428 to +.012691. Interpolating the minimum toward the flat response gives the two levels above. With 31 March excluded the minimum rises to +.003951. The example establishes possibility. Its abrupt steps have no demonstrated physiological basis.

## Inputs and replay

[Plan and date table](plan.md) · Reuse [S19A](../../SOURCES.md#s19a-retagged-deployment), DSWP recordings and Assayag, Gero, Paradise and Diamant's labels. The [S06](../../SOURCES.md#s06-depth-and-posture) v2 attachment limits come from [T-1632](../behaviour-labels/deployments.csv) on Jacobs et al.'s tags. Assume #2997's angle coverage. No MAT files used. Keep the CSV outside the checkout.

~~~sh
CSV=$(mktemp)
curl -fsSL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$CSV"
python3 -I experiments/roll-common/score.py "$CSV"
python3 -I experiments/roll-common/verify.py "$CSV"
~~~

Use Python 3.11+, with NumPy, SciPy and full Git history for the second command in Python. Codex designed and ran both calculations. The first checks synthetic separation and a tie, then verifies the extrema on sample traces. The second uses #2997's reader, builds weights on sensor samples, solves linear programs and independently solves for the two constant levels. Both recover the four primary endpoints above and .004120874 twice. No manual scoring.

Of 2,452 timed rows, 672 failed click or type rules, 644 role or bout, 593 overlap, five attachment and 420 group support. The remaining 84 targets and 34 controls form 20 groups. The wider trigger lists include overlapping and unsupported marks (1,126 generic, 955 specific). See [date counts and deletions](first.txt).

These marks can contain echoes, mixed roles, shared clicks and omissions. [#4592](../s19a-rows/README.md) changed the annotations. This audit deliberately diagnoses the original schedule. No direct path, ear arrival, filter delay or two identities are established. No response rate or absence follows. Next, measure plausible response shapes on isolated calls with synchronized, independently assigned sources and calibrated tags, then check separation before scoring new encounters.
