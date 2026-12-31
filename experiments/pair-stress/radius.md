# A refit recovers the 3.128591 m direct example on all 251 pairs

T-5051 · 30 December 2026 · @weals-theater with OpenAI Codex

[Post-score plan](radius-plan.md) · [Earlier failed transfer and 5 ms selection](cap.md#targeted-5-ms-alternative)
· [New controls](radius.json) · [Replay](radius.txt) · [Independent checks](radius_check.txt)

**The tighter radius works after refitting the receiver paths.**
With the 15 pairs selected in the catalogue's 5 ms window on
2164/2452, one new set of controls fits all 251 direct pairs on
both split clocks. The source can be placed within **3.126608 m**
of A at emission on each of the 71 A credits. Separate free points
are allowed, including within a single series. The previously checked
3.068932 m lower bound still applies. The remaining interval for
the necessary radius is less than 5.8 cm wide.

This is a sensitivity of one already examined sw090a/b encounter.
The old free direct tracks still fail on these 251 pairs. The
ordinary 237-pair selector still violates the 20 m cap. The new
example uses a different selection chosen after seeing the problem.
It cannot verify that the 15 alternatives share real emissions or
that a tag was attached to a particular source.

## Construction

Use the [same inputs, hashes, credits and split clocks](cap.md#offline-replay)
and the [T-3489 free direct rules](../focal-radius/plan.md). The first
planned attempt with [the parent linear search](../focal-radius/search.py)
on the accumulated-time panel provided the archived controls. The
common spacing step is 250 ms. The horizontal projection changes
sign at 29,132 s. The proposed objective radius was 3.128641 m,
including the polygon approximation and padding. The physical
verification below uses the actual rounded controls. No further
search or adjustment on the S01 timing version was needed.

Keep the two local readings strictly inside their ±0.5 ms windows.
On positive A credits move A 499 µs earlier and B 499 µs later.
Elsewhere shrink the converted gap toward zero using equal and
opposite local shifts of at most 499 µs. For chosen arrival
times a and b and a chord of length H between the receiving
positions, put the source on the chord at fraction
(1−1500(b−a)/H)/2 from A, with seconds and metres. Positive
triangle slack puts it strictly between submerged endpoints.
Subtract the A range divided by 1,500 to obtain the emission time.

| Check on both timings | Verified bound |
| --- | ---: |
| Paired emissions, positive A credits | 251, 71 |
| Pressure samples per tag | 1,149 |
| Maximum pressure discrepancy | ≤0.206273 m |
| Maximum simultaneous spacing | ≤18.904267 m |
| Maximum speed | ≤4.604816 m/s |
| Maximum acceleration | ≤1.995025 m/s² |
| Minimum gap between emissions | ≥11.069902 ms |
| Minimum triangle slack | ≥1.999868 mm |
| Sufficient radius from the T-3489 speed bound | ≤3.128591 m |
| Sufficient radius from the emitter and A positions at emission | ≤3.126608 m |

The paths pass within 0.458726 m at one grid time. The free model
has no minimum spacing requirement. This witness cannot establish a
four-metre floor, a shared moving source or a posture constraint.

## Verification

[radius.py](radius.py) runs the original [exact checker](../focal-radius/verify.py)
on both selections with the same archived controls. Its radius bound
uses a speed allowance for A's motion during propagation.
[radius_check.py](radius_check.py) shares the selector but reads clock
constants from the original plan, reconstructs the pressure ranges
from the selected marks and independently evaluates the splines by
rational de Boor interpolation. Both checks use control differences
for whole-interval motion and corresponding controls for separation.
The second implementation encloses H on a 10⁻¹² m grid. It bounds
the distance from the source to A at the earliest allowed emission
by checking both endpoint source fractions, then allows A to travel
at 5 m/s across the emission-time enclosure. It checks submersion,
strict timing errors and disjoint emissions separately.

Use Python 3.12, SciPy and NumPy, with D as in the shared replay and
P the folder holding this study's scripts. The parent experiment
folder under D must include focal-radius/plan.md, sample.py,
geometry.py and verify.py. Only an optional refit needs search.py.

```sh
P=experiments/pair-stress
python3 -IB "$P/radius.py" "$D" "$P" "$P/radius.json"
python3 -IB "$P/radius_check.py" "$D" "$P" "$P/radius.json"
```

To repeat the search with an unused path OUT outside the repository,
run the following. Other solver versions may return different paths.
The archived integer controls suffice to check the claim.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB "$P/radius.py" "$D" "$P" "$OUT" --refit
python3 -IB "$P/radius_check.py" "$D" "$P" "$OUT"
```
