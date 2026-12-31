# Peak polarity at a fixed alarm budget

[T-4992](../../theories/current/joint-rescue.md) · [#5171](https://github.com/DenisSergeevitch/whales2human/pull/5171) · 30 December 2026 · @eugeneasib with OpenAI Codex. Synthetic methods only, project MIT, [S4992M](../../SOURCES.md#s4992m).

## Frozen comparison

The [plan](pulse-sign-plan.md) compares an envelope control (B), a rule favoring positive peaks (H) and its sign reversal (R). All three include the same directional detector E.

**Reject the proposed rule.** Allowing more alarms reduced weak misses by 29/15,974 or **0.182%** (paired 95% interval 0.100–0.269%). The planned 30% required at least 4,793 recoveries net. At the same **39 alarms**, both rules found exactly the same 26 weak targets. The ceiling in the envelope control limits what can be inferred about polarity.

| Rule | Weak hits / 16,000 | Weak misses | Strong hits / 16,000 | Alarms / 32,000 | Weak background / 16,000 |
| --- | ---: | ---: | ---: | ---: | ---: |
| B, envelope | 26 | 15,974 | 58 | 39 | 26 |
| H, positive | 55 | 15,945 | 94 | 98 | 55 |
| R, reversed | 51 | 15,949 | 78 | 83 | 50 |

[Control](pulse-check-control.txt) and [full counts by offset](pulse-check.txt). On weak targets E and P had 26 and 30 votes with one overlap. On backgrounds 39 and 60 votes had one overlap. Against B, H gained 29 weak hits (interval 16–43), 36 strong hits (21–54) and 59 alarms (40–78), losing none. This follows in part from nesting B inside H. There were 87 U ceiling ties on weak targets, 125 on strong targets and 207 on backgrounds.

- All 64,000 windows were scored without refusal. At each N Free offset H found **1/1,000** weak targets and B found none. The worst H alarm counts were 11/2,000 overall in a cell and 8/1,000 on weak backgrounds, both in V Double at offset 0. No cell lost weak or strong hits. B and H stayed under the 1% gates on this split. Silent had 0/298 per panel and offset for each rule after 202 exclusions per panel.
- At the original cuts H exceeded R by four weak hits (interval −6 to 14). At **83 alarms** H found 48 versus 51 for R, gaining 22 and losing 25. Matching raised only P to 23.99516535472416 against R and to 26.23278152223252 against B. Neither value is a deployable cutoff. No matched-cost advantage was established.
- The positive lower bound clears one requirement. The size of the gain and the comparison at equal cost both fail. The [development](#development) alarm failure also stands. Do not select another threshold on these views.

## Which extra hits needed the target?

Only **2 of 19** extra weak hits disappeared when the added train was absent and everything else stayed fixed. Both were in N Double at offset 0. For the other 17, the detector already fired on the same mixture without the target. An alert that persists can still have a different score or path. The binary decision alone cannot identify its source.

This is a [secondary check](https://github.com/eugeneasib/whales2human/blob/680b02e27d9786ee34bb07222dc9e04d8ee3c7db/experiments/joint-rescue/pulse-pairs-plan.md) motivated by development. We wrote that plan before counting these pairs, with the frozen control margins already available. It leaves the original failure decision unchanged. An extra hit means H fired and B did not on the target window at the original thresholds. We then asked if H fired on its paired background.

| Split and background | Eligible weak views | Extra hits | Absent on background | Still firing | Groups with extras |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development, unchanged | 4,968 | 16 | 0 | 16 | 9/621 |
| Development, replacement | 3,032 | 3 | 0 | 3 | 3/379 |
| Check, unchanged | 9,504 | 19 | 2 | 17 | 12/1,188 |
| Check, replacement | 6,496 | 10 | 0 | 10 | 7/812 |

The unchanged-background fraction on the check was **10.53%** (descriptive 95% interval 0–27.27%). It fell short of the proposed majority. On those 9,504 views H fired on both sides 21 times, only on the target twice, only on the background twice and on neither 9,479 times. The equal totals of 23 on each side hide four changes. In replacement pairs another train is exchanged. The ten remaining extra hits all persisted, but the effect of removing the target alone is unidentified there.

For each split we resampled whole even indices within each panel, keeping both interference conditions and all four offsets together, including indices contributing zero extras. We reset NumPy default_rng(518) and used 2,000 draws. No check draw had a zero denominator. One development draw did, so the development interval is withheld. No refusals or dropped views.

[Development cells](pulse-pairs-dev.txt) · [Check cells](pulse-pairs-check.txt) · [Code](pulse_pairs.py). The two tables preserve every original weak hit and paired background margin across 48 rule-cell combinations per split. Set counts agreed separately for both background types. The script checks the hashes of the private score and replacement arrays against this run before tabulation. Inspect any mismatch before interpreting a replay. A different machine has yet to confirm these scores.

A next test could require evidence from several peaks above their local backgrounds without clipping the path sum. Use fresh groups and compare against an active envelope control at equal alarm cost. Keep the paired-background diagnostic to distinguish persistent alarms from changes in the decision.

## What changed when the wave was inverted?

Across two synthetic panels, two interference conditions, ten paired indices, two labels and four sampling offsets, all 320 Variable vectors were exactly unchanged. The largest of 55,040 element differences was zero. In **all 320** the new score P moved by more than 10⁻⁶. Scores E and U stayed fixed and P exchanged with J exactly. Direct predecessor slices with each permissible long gap position reproduced 1,920 U/P/J path maxima, including inversions. E matched Variable column 30, which calls the same function. [Identity counts](pulse-identity.txt).

Here is why. Inverting every channel negates the compensated sum D. Its magnitude, channel energy, normalization and selected time are unchanged. At that time the normalized real projection changes sign, so every path with positive weighting becomes its negative-weighting counterpart. Maximizing cannot undo this exchange. With identical complete inputs, a fixed downstream function of those inputs cannot distinguish the pair. This demonstrates extra information about the waveform, without showing that it identifies the target.

A direct pulse in this simulator tends to have a positive center. Even with one competing train, the peak may belong to a rival with a similar phase. With two competitors it may fall on a mixture. A delay error, reflection or one sample of offset can change the sign. E can reject a poorly steered signal and the signed path can still fall short on four weak or misaligned marks. No inversion was used as extra training data.

## Calibration exposed a ceiling

We froze the maximum sixth-highest background score across 16 cells for each component. Strict cutoffs for E, U, P and J were 17.22972869873047, **18**, 23.741170829711976 and 23.99577569310376. Calibration alarms for B, H and R were 34, 73 and 75 per 32,000 views. The cell maximum was 10 per 2,000.

Each U path sums four terms capped at 4.5. **No U score can exceed 18.** The planned control B = E or U therefore reduces to E. We recognized this after calibration and before development. We kept the strict rule and added descriptive counts of U at the ceiling. At matched cost any added H vote on an E-negative background must disappear. A gain over B at the original cuts could reflect the extra active channel and its extra alarms. The reversed sign R helps test that explanation. This comparison cannot establish an advantage over a competitive unsaturated envelope detector.

## Development

[Control](pulse-dev-control.txt) and [full counts](pulse-dev.txt). Of 32,000 calibration views, 166 reached the U ceiling. On development that happened on 74 weak targets, 24 strong targets and 102 backgrounds. All ceiling ties were out. At the original cuts, H added 19 weak and 13 strong hits without losing any, along with 34 more alarms.

| Rule | Weak hits / 8,000 | Weak misses | Strong hits / 8,000 | Alarms / 16,000 | Weak background / 8,000 |
| --- | ---: | ---: | ---: | ---: | ---: |
| B, envelope | 44 | 7,956 | 31 | 48 | 45 |
| H, positive | 63 | 7,937 | 44 | 82 | 66 |
| R, reversed | 54 | 7,946 | 40 | 66 | 56 |

The reduction was 19/7,956 or 0.239% (paired 95% interval 0.101–0.403%). No refusals among 32,000 windows. All offsets had zero Silent alarms per 301 retained N and 323 V backgrounds. Weak background alarms in N Double reached 7/500 for B and 9/500 for H, over the 1% cap. H found just 1/500 weak targets at offset 2 in both V conditions.

At **48 alarms**, H and B found the same 44 weak targets. At **66 alarms**, H found 56 versus 54 for R, adding 12 and losing 10. These are retrospective comparisons. The original cuts stay frozen for the scheduled check.

## Reproduce the counts

Use [the plan](https://github.com/eugeneasib/whales2human/blob/501aabd9af1b58f8be139820491c52f2b2bd8000/experiments/joint-rescue/pulse-sign-plan.md) and [the synthetic source tree](https://github.com/DenisSergeevitch/whales2human/tree/5162b5cb48ea8dd7bdf68c66498ebc81eacc8a90/experiments/joint-rescue) with the four new scripts and the published pulse-dev.txt and pulse-check.txt margins in this directory. No external data or fitted arrays. Windows x64, CPython 3.12.16, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0, joblib 1.5.3 and threadpoolctl 3.6.0. Default dispatch, six processes with one numerical thread each. The local run checked the imported synthetic files against their Git blobs, set thread limits before imports and used empty modules for unused run and track imports. The active calls use neither module. Use a fresh private writable directory DIR. Keep all generated arrays there.

```text
python -IB pulse_sign.py identity DIR
python -IB pulse_sign.py cal DIR
python -IB pulse_report.py DIR cal
python -IB pulse_sign.py dev DIR
python -IB pulse_report.py DIR dev --baseline
python -IB pulse_report.py DIR dev
python -IB pulse_recount.py DIR dev
python -IB pulse_sign.py check DIR
python -IB pulse_report.py DIR check --baseline
python -IB pulse_report.py DIR check
python -IB pulse_recount.py DIR check
python -IB pulse_pairs.py DIR dev
python -IB pulse_pairs.py DIR check
```

[Score generation](pulse_sign.py) prints SHA-256 digests of the arrays in C order. [Report](pulse_report.py) checks strict cutoffs, shape, coverage, cell identities, thresholds and pairs. [Second implementation](pulse_recount.py) uses heaps, sets and tied frequency counts. Its examples cover sixth-rank ties, no affordable second vote, overlap, parity and unattainable alarm counts. It recounts thresholds, pooled totals, paired changes and matched-cost weak hits from the same scores. It does not independently generate scenes, validate bootstrap intervals or reproduce the run on a second machine.

Read cells as N or V, F for Free or D for Double, then the offset 0–3. Each row gives E votes, second votes, both, union for weak targets, strong targets, all backgrounds and weak-index backgrounds in sequence. Subtract the union from each eligible target denominator for misses. Paired rows show additions then removals relative to B. Matched rows in the JSON give common cost, H hits, other hits, added and lost. The first 500 corresponding Silent indices per panel exclude replacement backgrounds and reuse groups from the main comparison.

Intervals are descriptive paired percentile intervals conditional on calibration. Each of 2,000 draws resamples indices within panel and parity, retaining both arms, both labels and all offsets together. A view is a decision opportunity. Eight views of a group are dependent. Silent contributes no extra independent groups. One 256 ms window cannot establish delays, duplicate events, alarms per hour or field sensitivity. No listeners, caller assignments, recorded encounters or animal responses were studied.
