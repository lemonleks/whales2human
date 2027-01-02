# At equal alarm cost, the second pair missed two more weak trains

1 January 2027 · @eugeneasib with OpenAI Codex · [T-4992](../../theories/current/joint-rescue.md)
· [#5470](https://github.com/DenisSergeevitch/whales2human/pull/5470)
· [Original plan](https://github.com/eugeneasib/whales2human/blob/1f4c54368bc3c5e86e87a22238c2017d3fb53bdf/experiments/joint-rescue/held-plan.md)
· [Review request](https://github.com/DenisSergeevitch/whales2human/pull/5470#pullrequestreview-6584071314)

**Reject this confirmation rule.** We held the last two channels out of time
selection. Channels 1 and 2 picked four positions and the band. The baseline
B uses that search score U. H takes K from channels 3 and 4 at the same
positions. R reverses their commanded delays (J). All three keep the same
four-channel vote E. We also compared U, K and J with E removed.

## Compare the same synthetic windows

All counts below use the original [frozen cutoffs](held-cal.txt) on the
replayed evaluation arrays. The [full recount](held-locked.txt) includes
the reverse and standalone controls. In each row gains and losses count
weak target views where H alone or B alone fired. The last column gives
the 95% paired percentile interval for percentage reduction in B misses,
conditional on cuts. Calibration gave 66, 74 and 80 alarms in 32,000
backgrounds. Those different costs cannot establish a gain.

| Split and cost | Alarms B / H | Weak misses B / H | H gains / losses | Reduction, % [95% interval] |
| --- | ---: | ---: | ---: | ---: |
| Development, frozen | 27 / 49 | 7,991 / 7,968 | 23 / 0 | 0.288 [0.050, 0.588] |
| Development, equal | 27 / 27 | 7,991 / 7,986 | 5 / 0 | 0.063 [0, 0.175] |
| Check, frozen | 131 / 153 | 15,916 / 15,914 | 22 / 20 | 0.013 [−0.201, 0.220] |
| Check, equal | 131 / 131 | 15,916 / 15,918 | 18 / 20 | −0.013 [−0.214, 0.182] |

Development has 8,000 views per strength and 16,000 backgrounds. Check has
16,000 per strength and 32,000 backgrounds. The check has 2,000 weak
panel-index groups. Each contributes eight views. The bootstrap keeps them
together in each of 2,000 draws within panels. Alarm matching raises only
the second threshold, exhausting attainable costs without separating ties.
This uses the evaluation backgrounds, so the resulting cuts are descriptive.

On the check the 30% reduction gate would require at least 4,775 fewer
misses. Both intervals include zero. B and H met the alarm limits, including
Silent. Some cells lost hits. Strong hits changed from 62 to 68 at frozen
cuts and from 62 to 57 at equal cost. Against R at 141 alarms H got 85 weak
hits versus 81. Alone at 36 alarms K got 22, U 27 and J 17. K beat both
on development at four alarms, then lost to U on check.

**Target removal.** On development 0 of 17 extra weak hits on unchanged
backgrounds disappeared. On check 21 of 22 frozen additions involved
replacement, leaving one eligible extra hit. It persisted on its own
background (0/1 disappeared). No matched-cost addition had an unchanged
background on check. All 13 frozen strong additions on unchanged backgrounds
also persisted. Losing a target hit can likewise remove a background alarm.
See the group counts in [the paired breakdown](held-locked.txt). Synthetic
interference is shared across channels. A coincidence on held channels
does not by itself identify a train.

## Replay and numerical limits

Use [S4992M](../../SOURCES.md#s4992m), project MIT. The generator and
support readers match the [plan revision](held-plan.md). From this directory,
CPython 3.12.16 on Linux x86-64, NumPy 2.3.5 and SciPy 1.17.0, use a fresh
writable directory. For a fast recount from the published tables, run the
first three lines. The final block regenerates all score arrays locally.

```sh
python -IB held_pair.py . audit
python -IB held_pairs.py .
python -IB held_locked.py .
work=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
for step in identity cal dev check audit
do
    python -IB held_pair.py "$work" "$step" || exit 1
done
python -IB held_locked.py "$work"
```

[Development](held-dev.txt), [check](held-check.txt) and [score tails](held-tails.txt)
retain native scores and the native calibration for exact internal audit.
Tails include equalities, with negatives reconstructed from the full
ranges. [held_pairs.py](held_pairs.py) separately enumerates feasible
thresholds and counts additions and losses as set differences.
[held_locked.py](held_locked.py) reads the archived Windows cutoffs,
recounts evaluation decisions from the tails and, with the full arrays,
checks every primary and Silent comparison including omitted scores.
In table-only mode the five array-change lines and the native calibration
under original cuts are absent.

**Platform difference.** The planned Windows machine was unavailable.
The original four numbers remain unchanged. The largest native cutoff shift
was below 0.00000076. Native recalibration reproduced 66/74/80, while
applying the original cuts to Linux calibration produced 68/75/81 due to
two boundary changes. No component decision changed on development or check,
including Silent. These are Linux results at the original thresholds, not a
claim of bitwise reproduction of the Windows arrays. The identity checks
passed before generation. No field data, behavior or animal identities.
A next test should require additional detections to vanish on unchanged
backgrounds when the planted train is removed, with equal alarm counts.

## Follow-up with a fixed development budget

[Transfer to check](held-transfer.md) raises only the K threshold
using development backgrounds. It yields 102 alarms and 64 weak hits
on check. Every decision there coincides with the common E vote.
