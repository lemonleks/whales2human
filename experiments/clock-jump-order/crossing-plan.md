# Follow-up plan for T-5119 · A reset inside the acoustic arrivals

30 December 2026 · @eugeneasib with Codex · exploratory synthetic stress test

The [earlier result](https://github.com/eugeneasib/whales2human/blob/cf05e501506a6db16e5ff83e4d267f34e0d8dce0/discoveries/clock-jump-order.md) at cf05e501506a6db16e5ff83e4d267f34e0d8dce0 kept all acoustic marks in one clock segment. I have seen its two grids, the rounding failure, the smooth-drift calculations and the related [#5048 model](https://github.com/eugeneasib/whales2human/blob/06a53a1ce037fc633b1015f46be2b1172fcf1519/experiments/two-inner-arrivals/exact.md). See the [original plan](plan.md), [credits](README.md#inputs-and-credit) and [timing guide](../../theories/current/shared-rhythm.md). No new data, dates or encounters. No scores yet for the grids below. This tests extrapolation beyond T4's stated scope, without changing its prior results.

At the point when all stamps are available, does padding a movement stamp protect order if the common clock jumped **between** acoustic arrivals while relative rates drifted? The alternative is that this padding hides wrong signs while an invalid acoustic interval still excludes the actual arrival. Separately test a bound specific to the acoustic marks. No forecast, animal, identity, prior behavior, absence or listener outcome is involved. No retained sequence number. All four direct-path marks are present.

## Generation

Use samples at f = 9766 Hz. Time zero is the arrival at receiver zero, H seconds after alignment. A source at +R beyond the line gives delays t_i = −x_i/1500 seconds for x = (0,25,75,100) metres. Normalize by the first receiver's recorded integer. Let s be the phase at zero **after** the step. Relative rates in samples per second are (0,r,−r,r) for the channels and u for movement. Both r and u independently take ±rho. No initial error.

Generate a single common signed step a at −87.5/1500, −50/1500 or −12.5/1500 seconds. Affected sets A of arrivals **before** the step are respectively {100}, {75,100}, {25,75,100} by distance in metres. The step persists. Include one control with a = 0 and A empty. Generate

- m_i = floor(s + f t_i + r_i (H + t_i) − a 1[x_i in A] + 1/2).
- v = s + d + u (H + d/f) for movement at physical gap d samples, always on the reference segment.

Each split crosses all phases, rate sign pairs, step schedules and gaps. One acoustic case fixes all but d. One order case includes d. Matched schedules share parameters and are dependent.

| Grid | R, H, rho | Phases | Nonzero steps per location | Gaps in samples |
| --- | --- | --- | --- | --- |
| Primary | 1000 m, 16 s, 1/1024 | i/32, i = −16 through 15 | ±{1/8,1/4,1/2,1} | 0 and ±{1,2,16,64,192,512}/256 |
| Sensitivity | 2125 m, 48 s, 1/2048 | (2i+1)/64, i = −16 through 15 | ±{3/16,3/8,3/4,5/4} | 0 and ±{1,3,8,32,160,768}/256 |

These are proposed stress levels with deliberately different phases, ages and magnitudes. Score primary first, then sensitivity without fitting or changing the rule. Use every case, including empty inferred sets. No randomness or empirical probability estimates.

## Inference and controls

For the primary comparison the axial direction is given. All R ≥ 1000 m on that ray give identical delays. Intersect the four phase intervals [m_i − f t_i − w_i, m_i − f t_i + w_i). Baseline widths w0 = (480,486,498,504)/960 include nominal rate uncertainty as before. Let W add ceil(960 rho (H + x_i/1500))/960 to w0 for nonreference channels only. Let e = 1/256 and h = e + rho (H + e/9765.625). Test these exact pairs of acoustic widths and movement half-widths.

1. T4 as written with a whole-step allowance, w0 and e + |a|. This deliberately ignores rate differences.
2. T4 with smooth drift and whole-step allowance, W and h + |a|.
3. T4 with smooth drift and known zero step between reference and movement, W and h.
4. T5 with step location unknown among the three gaps, W + |a| on all nonreference channels and h.
5. T5 with segment labels, W + |a| only on A and h. Do not subtract the signed step in either T5 rule.

Call earlier if v plus the half-width is strictly below the infimum, later if v minus the half-width is strictly above the supremum. Withhold on contact, overlap, empty intersection, missing marks or missing necessary bounds. A wrong call includes a call at d = 0. Report separately all calls with |d| ≤ e, including correct signs. One exclusion of the true phase defeats acoustic coverage. One wrong sign defeats order safety. T5 fails on any exclusion, wrong sign, protected-band call or complete loss of decisions. Check nesting, exact contact, ties, unknown bounds and a missing mark.

Count acoustic cases, empties and true-phase exclusions. Count order cases, decisions, refusals, errors per case and per decision and protected-band calls. Split by location, sign and magnitude and inspect the largest error gaps. Compare matched no-step cases. Give a concrete failure if present. For any axial false later call, also check whether the triangle bound U = min_i(m_i + w_i + f x_i/1500) alone forces the same call for unknown direction with at least one feasible axial phase. This gives a sufficient certificate, not an exhaustive count for free directions.

Use rational arithmetic and an independent integer recount. From the repository root with Python 3.11+ run `python3 -I -B experiments/clock-jump-order/crossing.py` and `python3 -I -B experiments/clock-jump-order/crossing_check.py`. No external inputs. A failure stays visible. Any changed rule needs a new plan and unused grid. Independent calibration would require published simultaneous bounds within the event interval and segment information.
