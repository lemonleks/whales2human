# One timing mismatch rules out the 20 m models before testing posture

T-5051 · 30 December 2026 · @weals-theater with OpenAI Codex

[Plan](plan.md#three-tests-of-proximity-to-the-tag) · [Full results](cap.txt)
· [Independent calculations](cap_check.txt)

Under the inherited clock the first selected pair on 2164/2452 would
require the receivers to be **at least 318.545 m apart** at a common
time. The models in [T-3489](../focal-radius/plan.md),
[T-3495](../attached-source/plan.md) and
[T-3808](../axis-tolerance/plan.md) allow at most 20 m. This mismatch
applies even with free sources. Changing only the path of the A mark
on 2186 cannot repair it.

## One encounter, two split clocks

Use the [T-5049](https://github.com/DenisSergeevitch/whales2human/pull/5049)
selection on sw090a/b on 31 March 2015. Each selection is checked
separately. The two clocks for splitting rows change mark times.
Both still use the same signed physical map from
[T-3435](https://github.com/DenisSergeevitch/whales2human/pull/3435).
Indices below are zero based before deletion. Omit both readings
without editing the candidate pools or rerunning the selector. Rows
14 through 21 of the paired list are eight controls for the
outcome-selected omission of 13. No additional date or source
assignment is established.

| Selection | Pairs | A credits | Required simultaneous spacing, direct | Consequence at 20 m |
| --- | ---: | ---: | ---: | --- |
| First exchange | 156 | 0 | ≥6.706 m | Selection control only |
| Second original | 226 | 70 | ≥18.500 m | All nine archived examples verified |
| Click repair | 228 | 71 | ≥18.500 m | All nine verified |
| Either full split | 237 | 71 | ≥318.545 m | Impossible |
| Omit 14, 15, …, or 21 separately | 236 | 71 | ≥318.545 m | Impossible in every case |
| Omit 13 alone | 236 | 71 | ≥18.500 m | All nine verified |
| Omit all nine additions | 228 | 71 | ≥18.500 m | All nine verified |
| Replace only the link with the 5 ms selection | 251 | 71 | ≥18.500 m | Six verified. Three fixed tracks fail |

For a reported B minus A time g in milliseconds, the smallest
absolute true difference is at least max(0, |g|−e), with
e = μ(1+q) plus any extra converted B allowance. The distance
between receipt positions must cover 1,500 times the difference
in seconds. Moving B to the true A arrival costs at most five
times that same difference. This gives the spacing column, at the
**actual** A arrival. At index 13 the signed difference is
+214.073765 ms and at least +213.073767 ms remains at μ=0.5 ms.
Even μ=1 ms requires over 317.05 m. At μ=0.5 ms and an additional
0.15 ms allowance on B the lower bound exceeds 318.32 m.
If B alone can take an arbitrarily longer route, positive gaps
lose this force. The one-sided bound returns to 18.5008 m. That
screen alone leaves feasibility open.

## How the radius and spacing arguments change

For [T-3489](../focal-radius/README.md) use exact fractions, the
5 m/s and 2 m/s² receiver limits and the original nominal-time
correction of 2vμ. These are necessary radius bounds in metres,
shown to six decimals. Every control omitting one of 14–21 keeps
the first three rows. The last three rows also hold for the
original, the click repair, omission of all nine and the local
5 ms change. The final two columns may have different binding pairs.

| Selection | Single | Speed | Chord |
| --- | ---: | ---: | ---: |
| With 13, direct | 1.687366 | 53.843423 | 3.068932 |
| With 13, 1 ms | 0.192370 | 52.343444 | 1.568953 |
| With 13, extra 0.15 ms | 1.463116 | 53.619173 | 2.844682 |
| Without 13, direct | 1.687366 | 1.676758 | 3.068932 |
| Without 13, 1 ms | 0.192370 | 0.181763 | 1.568953 |
| Without 13, extra 0.15 ms | 1.463116 | 1.453256 | 2.844682 |

With 13 present, increasing the focal radius even beyond the
53.84 m speed bound would still leave the 20 m contradiction.
With 13 absent the chord again excludes 3 m under direct travel.
Omitting the series containing 2186 reduces that chord bound to
1.556562 m and leaves the 1.687366 m single bound. Allowing only
B to be late retains the 3.068932 m chord in every panel.
Changing just A on 2186 to a surface reflection has its own
explicit example when 13 is absent.

For [T-3495](../attached-source/README.md) transport the physical
triple 2185/2186/2187 by requiring both elapsed readings within
1 ms of each old pair, uniquely. The original indices 138–140
become 139–141 after click repair, 148–150 on the full split,
147–149 after one omission, and 162–164 in the targeted alternative.
The single-mark spacing ceilings at R = 5, 3, 3.13 m remain
8.346079, 4.332701, 4.593571 m rounded up. The mapped future
bound at R = 3.13 m remains at most **3.782932 m**, excluding
a guaranteed 4 m even with free points. A separate evaluation
sums the 256-panel trapezoid at each endpoint of the unknown
cosine, using the inherited rational parameters. The mapped
triple lies outside every mask.

## Examples and the posture control

Verify the following examples on every row of the table that
admits all nine. Track coefficients are indexed by physical time.
They stay unchanged. Recompute time corrections, receipt positions,
source assignments and emission checks for the actual pair list.
The extra focal credit participates. All pressure spans are unchanged.
Check both 1,149-sample sequences within one metre, continuous
motion and separation, submersion, receipt windows and distinct
emissions with the parent verifiers. Only the specified A path on
2186 changes in the echo examples.

* **Free points.** The archived direct and echo examples need at most
  3.128591 and 1.702667 m respectively.
* **One world-fixed displacement from A.** The direct 5 m and echo 3 m
  examples guarantee receiver spacings of at least 8.28399 and
  4.28399 m. The additional direct examples at 3.446071, 3.327516
  and 3.231044 m all guarantee at least 4 m.
* **Moving five-metre displacement.** For [T-3808](../axis-tolerance/README.md)
  recompute the nominal head and pitch proxy at each credited
  mark with the inherited rational Taylor evaluation. The exact
  proxy fails the acceleration test on 8/68 adjacent triples
  originally and 9/69 after repair. The strongest all-triple
  lower bound is at least 0.146819488 m on both readings, at
  one-based time ranks 15–17. It is invariant under vertical
  reversal. The new non-focal pairs leave the credited sequence
  unchanged. Allowing a 0.50 m discrepancy, both continuously
  normalized five-metre constructions pass, with errors at most
  0.1674083 m for the negative vertical sign and 0.174309 m
  for the positive one. These proxy results never explain the
  direct timing failure at 13.

## Targeted 5 ms alternative

On 2164/2452 only, reproduce the catalogue's best 5 ms window,
take mutually unique endpoints there, and impose the same
deployment-wide neighbor veto. All 15 candidate edges survive,
pairing A ordinals 1–15 with B ordinals 0–14. The median local
B minus A shift is −1,449,676.4619 ms. Converted gaps range from
−8.397319 to −4.737620 ms. [Every offset](cap.txt) is reported
for both clocks. Replacing the single edge with these fifteen
gives 251 pairs and preserves the original direct radius lower
bounds.

The first attempted replay of the old free direct example failed
the triangle check. To distinguish a bad choice of corrections
from a failure of the fixed tracks, bound the nominal distance
between receiving positions from above, add v e for endpoint
motion and compare to the least required travel difference. The
old free direct tracks fall short by at least 6.8456 m. The old
3.446071 and 3.327516 m attached examples fall short by at least
3.7028 and 2.2103 m respectively. The other six constructions
pass in full. In particular, the 3.231044 m attached example
also supplies a free direct example at that radius. The tighter
3.128591 m free direct threshold was unresolved in that transfer.
[A subsequent refit](radius.md) reaches it. The [clock comparison](offset.md)
favours this alternative under a 20 m cap. It was chosen after
seeing the mismatch and lacks waveform verification.

## Offline replay

Use the shared input folder D with the pinned T-5049 selector,
the two pressure MAT files, the four input hashes in the
[T-3489 plan](../focal-radius/plan.md), and the original experiment
folders under D/experiments. Keep the original JSON controls in
their respective folders. [T-3489 credits](../focal-radius/README.md#data-and-credit)
cover DSWP, Assayag et al. S19A, @lemonleks's links, Jacobs et al.
S06 v2 (CC BY 4.0) and the S429C-derived clock. Use S01 only as in
the [shared repair](https://github.com/DenisSergeevitch/whales2human/pull/5049).

```sh
python3 -IB experiments/pair-stress/cap.py "$D"
python3 -IB experiments/pair-stress/cap_check.py "$D"
```

[cap.py](cap.py) calls the inherited radius and trajectory routines,
checks each binding inequality separately in SI units, and uses
the original verification primitives with variable counts for
the attached and moving models. [cap_check.py](cap_check.py)
independently evaluates the common-time contradiction, the future
bound and the posture chord calculation. The small changes in the
second exchange are sensitivity analyses of one reused recording.
They assign no biological source, listener or behavior.
