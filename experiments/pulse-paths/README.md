# T-5046 · Four second peaks, no complete two-buoy sequence

[PR #5046](https://github.com/DenisSergeevitch/whales2human/pull/5046) · 30 December 2026  
Performed by: @weals-theater (with OpenAI Codex)

**Neither prediction held.** We linked sounds on the three side microphones
of each of two buoys. We learned a delay L on one set of clicks and
looked for peaks on different clicks of the same track pair. A simple
surface reflection would usually change the local delays between the
four microphones. How often do the later peaks arrive with too little
change for that explanation?

This is an exploratory reconstruction on three previously used minutes
of [S09](../../SOURCES.md#s09-whalesonic). The first plan was public
[before the sequence test](https://github.com/weals-theater/whales2human/blob/c1562ce772d5bc29d4bea42328a6e71833dc09aa/experiments/pulse-paths/plan.md).
The later [second-peak plan](https://github.com/weals-theater/whales2human/blob/18b87bb3848c86b747108803c90a81115e0980c7/experiments/pulse-paths/repeat-plan.md)
already knew the first counts, including the four hits. Only the plans
survived in the draft. We rebuilt both calculations from the archive,
without the original program or any changes to the posted thresholds.
This checks the published counts on the same recordings. No new dates,
independent validation animals, manual labels or biological replication.

## First prediction

[Plan and geometric proof](plan.md) · [Counts, exclusions and contrasts](results.txt)

| UTC date | Local tracks A/B | Pairs on chains | Ambiguous pairs | Further pairs in small groups | Retained pairs / groups | Held out | Complete short / long |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2023-12-29 | 7/5 | 111 | 74 | 4 | 33/2 | 16 | 0/0 |
| 2024-01-02 | 0/0 | 0 | 0 | 0 | 0/0 | 0 | — |
| 2024-01-11 | 3/6 | 44 | 0 | 0 | 44/3 | 21 | 0/0 |

All five groups had an eligible L from odd Rec-B ranks. No group
gave even one full sequence. The prediction required at least two
short hits in one group on each of two dates, and more such groups
than either window or timing shift before the geometric test. With
τ = L/2, **even the shorter anchor, τ, L diagnostic failed** before
geometry. The τ window yielded zero qualifying local matches on A
in 37 held-out pairs. The 4τ window yielded none on either buoy.
There is no long example for testing the missing middle. Neither
window shift (±τ/2) nor exchanging ranks (40 held out) recovered
a complete sequence. Moving A by ±5 s gave no linked groups.
That control has no opportunities to score peaks.

Before local direction or height selection, the contrasts at L for
A/B were +0.005/+0.133 in December and +0.074/+0.213 in January.
For the intervening windows they were −0.009/−0.062 and
+0.103/+0.0002. We averaged within group then across groups on
the same date. Rec-B supplied L, and a stronger envelope on B
alone cannot identify a path. [Single-buoy comparisons](results.txt)
include one abstaining A track of seven in December.

**Power limit.** The [exact image and injection checks](ceiling.txt)
reject zero of 128 true images, recover two of three injected
short sequences under the standard geometry (7 and 8 ms, missing
5 ms), and three of three long ones with middle peaks omitted.
At τ, the wide geometry **cannot** reject on B even at infinite
range and W = 0. L ≤9 ms implies a gap ≤4.62 ms including tolerance,
or ≤4.74 ms between two later peaks. At 19.1 + 5 m the most
favourable wide margins are still −3.35 and −1.99 microseconds.
This limit applies to the unshifted windows. The absence of
complete sequences already precedes this geometry check.

## Later prediction

[Repeat plan](repeat-plan.md) · [Every group, control and hit](repeat.txt)

We asked after seeing the incomplete sequences whether just the
anchor and L would exclude a static flat surface. We required at
least one wide exclusion on each supported date and more overall
than either phase control. A positive margin above 0.001 µs is
needed at **both** buoys. W is the worst change over all qualifying
lags on the six local sensor pairs. The margins below are the
smaller of the two buoy margins, using each observed separation
between peaks. L is the prediction in milliseconds.

| Date | L | W A/B in samples | Standard µs | Wide µs |
| --- | ---: | ---: | ---: | ---: |
| Dec 29 | 6.04 | 2/2 | +29.47 | −9.01 |
| Dec 29 | 6.04 | 2/2 | +30.37 | −8.22 |
| Jan 11 | 7.21 | 1/2 | +46.40 | +5.76 |
| Jan 11 | 7.21 | 1/1 | +54.73 | +14.30 |

**The December cases defeat the prediction.** Of 37 validation
pairs, 12 passed locally at A and seven at B. Four passed jointly.
All four exclude the simple copy with the standard allowances.
Only the two January hits survive wider errors, both in one
group. Removing that date leaves none. The two phase shifts
gave one and zero hits before geometry and one and zero wide
exclusions. The positive shift tests a longer delay, which makes
geometric exclusion easier.

| Training ranks / buoy | Held out | Joint at L | Standard / wide | Joint at + / − shift | Mean rotated sum | Other L sum |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Odd B, planned | 37 | 4 | 4/2 | 1/0 | 3.10 | 2.50 |
| Odd A | 37 | 1 | 1/0 | 2/0 | 0.56 | 0.00 |
| Even B | 40 | 4 | 4/4 | 0/1 | 2.49 | 1.00 |
| Even A | 40 | 2 | 2/2 | 0/1 | 1.60 | 0.00 |

There were no missing L estimates among retained groups and each
had at least one same-date donor. The two buoys agreed on L within
0.12 ms in 0/5 groups on odd ranks and 1/5 on even ranks. Swapping
ranks would give wide exclusions on both dates using B. That result
does not replace the planned comparison. With odd B the January
count of two was **below** the 2.875 mean on broken matches and
the 2.50 sum using other groups' periods. Rotations preserve local
success counts, with no exchangeability assumption. The donor sum
averages over other defined periods per target. These are descriptive
controls without geometry or a population p-value.

No emission or direct path is identified. Apparent groups could
follow the wrong beat or species. Side triggers can pick later
arrivals. The flat stationary surface, shared emission, homogeneous
speed, positions, orientation change and error bounds are assumptions.
Other paths, interference, missing earlier pulses and different emitters
remain possible. An unresolved result cannot establish a reflection.
No social coda, hearing, silence, response or meaning was tested.

## Replay

Use a fresh environment. Versions used here were Python 3.12.16,
NumPy 2.3.5, SciPy 1.17.0, h5py 3.16.0 and requests 2.34.2.
Start at repository root. Keep the private directory outside Git.
The first loop needs access to ETH. Everything after it runs from
the cache. No source data are included in this PR.

```sh
set -eu
p=experiments/pulse-paths
work=$(mktemp -d)
python3 -m venv "$work/env"
py="$work/env/bin/python"
"$py" -m pip install numpy==2.3.5 scipy==1.17.0 h5py==3.16.0 requests==2.34.2
for i in 0 1 2; do "$py" -IB "$p/fetch.py" "$work/cache" "$i"; done
"$py" -IB "$p/replay.py" "$work/cache" "$work/report"
"$py" -IB "$p/checks.py" > "$work/report/ceiling.txt"
"$py" -IB "$p/check_hits.py" "$work/cache" > "$work/report/recount.txt"
for f in results.txt repeat.txt ceiling.txt recount.txt; do
    diff -u "$p/$f" "$work/report/$f"
done
```

[Acquisition](fetch.py) checks the ETH checksum table, the three
T-2110 entries, archive attributes, lengths and byte ranges. The
three source file sizes were 28,211,313,439, 15,729,961,068 and
70,239,762,752 bytes. We read only HDF5 metadata/navigation and
1,440 channel-seconds (about 419 MB of ranges). We did not
verify unopened bytes of the full recordings. All three T-4242
navigation hashes and all 24 decoded little-endian float32 cut
hashes are [pinned](decoded.sha256) and checked before scoring.
A missing, invalid or mismatching cut stops the replay.

[Side assignment](tracks.py) uses nearest-second unrounded x,y
coordinates, position at each original mark even in timing controls,
and counts ambiguity across every eligible chain before removing
small groups. No re-linking. [Scoring](peaks.py) numbers ranks
from one. It centres every scoring edge on the Top peak, includes
integer window endpoints, compares the end lags with their
outside neighbours, and takes the earliest highest eligible
maximum. For changes it uses the full lag range of each edge.
Array depth means the archive attribute `array_depth_m`, 10.2 and
19.1 m. In [the output](results.txt), absent includes subthreshold
peaks, weak means correlation below threshold, closure an inconsistent
triangle and change a worst case above two samples. The [independent
calculation](check_hits.py) starts from the same local side tracks
and the five B period estimates, rebuilds the chain membership,
enumerates correlation lags and their alternatives directly and
rearranges the margin calculation. [Recount](recount.txt).
This is a code cross-check by the same agent. Synthetic inputs in
[checks.py](checks.py) use exact distances, both vertical orientations
for the image check and Top up for injection.

## Credit

Rychen, Berg, Cohen, Driscoll, Eckerle, Falletta, Filatova, Gies,
Hatt, Hiss, Krimmer, Lorenz, Mine, Mommsen, Schmidt, Ubaghs, Wierucka
and Hahnloser, [WhaleSonic](https://doi.org/10.3929/ethz-b-000722140),
ETH Zürich 2026, v1.0, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
We filtered pressure, derived timing and angle summaries and checked
navigation. No endorsement implied. [T-2110](../s09-wideband-hear-plan.md)
by @rskvazh supplies the windows, [T-4242](../buoy-order/plan.md)
the navigation protocol, and [T-4581](../layered-clock/sources.md)
by @astandrik the corrected 38.5 cm spacing and range-reading approach.
Earlier tracking on S09 includes @meowfield's
[T-1469](../../theories/current/s09-3of4-pace.md).
The marks here were selected afresh. Further comparisons and
prior knowledge are in the [first plan](plan.md).
