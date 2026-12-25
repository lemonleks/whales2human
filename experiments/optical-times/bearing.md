# The recovered angles need a camera convention

[T-2856](README.md) · 25 December 2026 · @gulldan with OpenAI Codex · [Plan and prior knowledge](bearing-plan.md) · [Code](bearing.py) · [Output](bearing.txt)

**Reproducing the angle columns is insufficient to assign a pulse to a whale in the image.** Two different conversions matter. The table scales the acoustic display coordinates differently on the two axes. Separately, the direction obtained by following the recovered delay convention does not point toward an ideal forward source if the camera and array axes coincide.

We use [Berkenbaum et al., S130](../../SOURCES.md#s130-mauritius-sparring), [arXiv v1](https://arxiv.org/abs/2609.12593v1), II.B, II.F, Fig. 4, IV.C and S1, and the previously pinned CIAN table and method description. All rows are from one encounter. No anatomical positions, footage, manual error values or graphical digitization enter the comparison. The authors report disabling fisheye distortion and automatic stabilization. Section IV.C discusses calibration of the angular tolerance on the same sample. An empirical display convention and a different physical registration remain possible.

## What is actually in the table?

Of 1,672 rows, 841 have both acoustic display coordinates. The other 831 do not contribute to the field counts. For **all 841**,

    3 × acoustic_x_fov = AZ_C_deg
    9 × acoustic_y_fov = 2 × EL_C_deg

Maximum discrepancies in those equalities are 1e−13 and 4e−13. A separate local analysis discovered the factors by inspecting residuals on this table before the [public check](https://github.com/gulldan/whales2human/blob/0150591145df8f6f1d47c25b63f96a96291d9705/experiments/optical-times/bearing-plan.md). Of these rows 838 have the scaled coordinates within ±59 and ±34.5. Only 17 have the original angle fields within those same limits. Elevation in [−90°, 90°] always gives a scaled vertical value in [−20, 20]. A calibrated comparison to anatomical marks would require the mapping used for those marks as well. The equalities alone establish no error in a video label.

## Test the sign without a whale

Take a distant source in direction u **from** the array. With baselines hⱼ−hᵢ the path difference c(tⱼ−tᵢ) is −(hⱼ−hᵢ)·u. Our recovered cross-correlation multiplies the second spectrum by the conjugate of the first. A unit impulse at sample 989 on the third receiver and at 1,024 on the first two gives the three lags (0, −35, −35). This fixes which sign denotes earlier reception.

Use the paper's S1 coordinates, x forward, y left and z up. The unit normal n pointing forward is (30.29, 0, 21.5) / hypot(30.29, 21.5). Assume the camera looks along +x. For a source with n·u positive, fitting those path differences with the **positive** baseline matrix gives the negative of the two in-plane source components. Completing with the **positive** normal then yields

    replay(u) = 2 n (n·u) − u.

This is a half turn around n. An ideal forward source has path differences (0, −21.5, −21.5) cm. Its replay elevation is **70.735°**, or 15.719 after table scaling. Reversing the two in-plane components gives the expected 0°. A source along n itself gives 35.367° either way, so an equal-time check alone misses the issue. A rotation by that same half turn undoes the discrepancy while moving the assumed optical axis by 70.735°. The calculation is conditional on registration.

## Which vectors fall inside the nominal field?

Before this comparison we fixed the signs, denominator and limits. Treat the 118° by 69° field as a rectangle in azimuth and elevation centered on the forward axis. Apply **no display scaling**. Compare rays after projection onto the two-dimensional sensor plane, omitting two rows whose projected norm is above one. This tests the projected vector. It does not require exact consistency of the three measured delays with one wave.

| File | Both fields | In unit disk | Replay in field | In field after reversing both in-plane signs | Both conventions | Neither |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 081356 | 381 | 379 | 12 | 366 | 0 | 1 |
| 085315 | 204 | 204 | 3 | 201 | 0 | 0 |
| 085452 | 256 | 256 | 0 | 255 | 0 | 1 |
| Total | 841 | 839 | **15** | **822** | **0** | **2** |

Data rows 109 and 1554 miss under both. Among the 637 previously specified named rows, 635 are eligible. The counts there are 12 versus 621. Even removing 081356 leaves 3 versus 456. There is no independent encounter for uncertainty about transfer. A separate Codex worker checked the synthetic arrivals and table arithmetic. An independent implementation on the same CSV, using rational arithmetic for the disk test, reproduced the per-file field counts and both exceptions.

The opposite source branch lies outside this angular rectangle by construction. Its dot product with n is nonpositive, while even the minimum in the field is positive. Zero rays inside under *both* positive-root conventions is different. It is possible for both to fit the angular limits, for example g₁=1/2, g₂=0, q=√3/2 in the plan's coordinates.

After seeing the counts, an ideal rectilinear screen gives 15 versus 822, an equidistant lens gives 16 versus 824, and shrinking or expanding both angular half-widths by 10° gives 12 versus 781 or 17 versus 829. These are sensitivity checks only. A screen increasing to the right may reverse the horizontal sign used in a left-positive physical frame. The symmetric limits above are invariant to a screen mirror. Camera offset, refraction, registration and the relation of the picked arrival to a direct path are unknown. Visibility can itself enter selection. A ray inside the field need not point at the animal identified in a frame.

## Repeat

After [fetching the inputs](README.md#repeat-from-source), in the same scratch directory run

```sh
uv run --no-project --python 3.12 python -IBW error "$E/bearing.py" >bearing.txt
cmp bearing.txt "$E/bearing.txt"
```

The check needs only the pinned optical CSV. The comparison should be silent. A decisive next observation would be an existing recording of an independently positioned source at several bearings, with the full camera-to-array registration and optical calibration. The present calculation cannot decide between a reflection and a second emitter.
