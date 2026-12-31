# Re-check of T-2647: does the tag sit still while the published posture drifts?

Owner @aklto, with a Claude Code agent (Opus 5.5) · 26 December 2026 · plan committed before any run of the program below.

## What is re-checked

[T-2647 · Drifting posture](../../discoveries/drifting-posture.md) (@sergey-nechaev, [#2647](https://github.com/DenisSergeevitch/whales2human/pull/2647), merged 24 December 2026) says: on 10 of the 27 S06 movement records the published turn from tag to whale (`A` → `Aw`) changes during dives, but the tag did not slide. The deciding number: the nose found from pressure in the tag's own frame moves −0.00 (−0.06 to 0.04) degrees per degree that the file claims, to the side, over 49 dives on 9 tags ([plan rule 10](../nose-axis/plan.md#added-on-24-december-2026-after-the-first-result-and-before-the-second-run), [slide.txt](../nose-axis/slide.txt)). The line between "sat still" and "slid as published" was 0.34. Its [second program](../nose-axis/second.py) was written by the same agent after the results. LOG.md lists "a second hand for the nose method" as its next step. No independent re-implementation is on record.

**Not blind.** I have read the page, the plan and the published numbers. I have not read `slide.py`, `axis.py` or `second.py` beyond their names and I do not import them. My program is written from the text of the plan. I have not run anything on the accelerometer, compass or posture of any S06 file for this study.

## Which progress check

None can pass. This is a check of a measurement, on recordings used many times. The posture repair is used by later work (for example [T-2868](../../discoveries/tagged-companions-course.md) and the [posture audit](../posture-audit/README.md)), but no level of the bar rests on it. If the re-check fails, the support for `put_right` and for "the tag sat still" is weakened, and the README discovery table has no row to change. The bar stays where it is either way.

## Data

S06 (Jacobs et al., [SOURCES.md](../../SOURCES.md#s06-depth-and-posture)), the 27 `prh` files, verified against [nose-axis/inputs.sha256](../nose-axis/inputs.sha256) on 26 December 2026 (27 of 27 match). Read with [tools/s06.py](../../tools/s06.py) with `repair=("faults","end")`: depth faults of T-1927 mended and the record cut where the tag came off. The compass repair is **not** used, because the test runs in the tag's own frame and the plan of T-2647 leaves 106b and 114b out instead. On-whale times from [deployments.csv](../behaviour-labels/deployments.csv) (`on_whale_s`, `off_whale_s`). Nothing else.

## Rules (all constants here)

1. **Blocks.** Non-overlapping 5 s blocks (round(5·fs) samples) from the first sample. Per block: mean depth `p`, mean `A`, mean `Aw`, mean `M`, mean `Mw`. Blocks with any missing value are dropped. Gravity in the tag frame `g = mean A / |mean A|`. Ascent speed `v_k = −(p_{k+1} − p_{k−1}) / 10 s`; blocks without both neighbours are dropped.
2. **Published turn.** For each block, the rotation `R` (tag → whale) that best maps the block's unit `A` and unit `M` onto unit `Aw` and unit `Mw` (orthogonal Procrustes / Kabsch on these two pairs of vectors, equal weight). `C = Rᵀ` maps whale axes into the tag frame; its first column is where the file says the whale's nose lies in the tag frame, its second column the right side.
3. **Dives.** Runs of consecutive blocks deeper than 10 m lasting more than 300 s that reach 200 m, with every block between `on_whale_s` and `off_whale_s`, and at least 100 blocks.
4. **Drifting file.** A file drifts if in at least one dive the first column of `C` turns by 5° or more between any two blocks of that dive (the threshold of T-2647's seventh part). T-2647 counts ten such files (it does not list them all on its page, and I do not look them up); my own count and list are reported, whatever they are, and used.
5. **Nose.** Least squares of `v` on the three parts of `g` and a constant. Blocks whose miss exceeds max(0.05 m/s, 3 × 1.4826 × median absolute miss) are dropped and the fit repeated until no change, at most 20 times. Nose = slope vector / its length. r² over all blocks of the dive with the final coefficients.
6. **Readable.** r² ≥ 0.80, and the noses of odd and even 120 s pieces (24 blocks each, counted from the first block of the dive) lie within 10° of each other.
7. **Seen and said (halves).** Split each readable dive at its middle block. Fit the nose `n₁`, `n₂` in each half (rule 5). Let `C_m` be `C` at the middle block. Azimuth `az(u) = atan2(u_y, u_x)` and elevation `el(u) = atan2(u_z, u_x)` of a whale-frame vector. *Seen side* = az(C_mᵀ n₂) − az(C_mᵀ n₁). *Said side* = az(C_mᵀ c₂) − az(C_mᵀ c₁), where `c_h` is the normalised mean of the first column of `C` over half h. Up or down the same with `el`. Angles wrapped to (−180°, 180°].
8. **Slope.** Over all readable dives of drifting files (excluding 106b and 114b, where one sensor axis has a wrong sign, and dives with |said side| > 45°, which are listed): the weighted median of all pairwise slopes (seen_i − seen_j)/(said_i − said_j), weight |said_i − said_j|, pairs with |said_i − said_j| < 0.5° skipped. 95% interval: 5,000 bootstrap draws of whole tags (seed 2647).
9. **Planted slides (my own calibration).** In readable dives of the files that do not drift, a slide about the tag-frame axis nearest the whale's dorsal axis (third column of `C`), growing linearly from 0 at the first block to ψ at the last, ψ drawn uniformly from −30° to 30° (seed 9). *Real slide*: the rotation is applied to `C` and the data `g` is rotated the opposite way, so the nose really moves in the tag frame as the file claims. *False slide*: only `C` moves. Ten plants per dive. The slope of rule 8 on each set. **My line** = the midpoint of the real and false planted slopes.
10. **Verdict R0 (reproduction).** *Sat still* if the whole 95% interval of the side slope lies below both my line and 0.34. *Slid as published* if it lies wholly above both. Otherwise undecided.

## Attempts to break it (planned now, none run)

- **B1 · another split.** (a) First third against last third of each readable dive instead of halves, same rules 7 to 10 (thirds are fitted alone). (b) Rule 8 without the four tags on which T-2647 set its rules (061b, 061c, 115b, 134a). Breaks it if either interval reaches my line.
- **B2 · another signal, no pressure and no compass.** The side axis of the body from tail beats in the **accelerometer** (T-2647 used the compass for this). `A` of the tag frame, band-passed 0.12 to 0.35 Hz (Butterworth order 4, forward and back, on the full record, missing set to 0 before filtering and dropped after), samples of the half deeper than 20 m, the 5% with the largest band-passed magnitude dropped. The side axis is the eigenvector of least variance; *clear* if the next eigenvalue is at least 1.3 times as large; its sign is chosen to agree with the second column of `C_m`. Seen and said as in rule 7, with the second column of `C` and the azimuth of the side axis in the whale's horizontal plane, `atan2(−u_x, u_y)`. Both halves must be clear. Same slope, bootstrap and planted line (planted on the same signal). Breaks it if the interval lies wholly above its line; supports it if wholly below.
- **B3 · the sharpest case.** In the dive of 133a in which `C` turns by about 180° (T-2647: 17,084 to 19,546 s), windows of 300 s moved by 60 s, each nose fitted by rule 5 (r² ≥ 0.6 required for the window). For each window: angle between its nose and the nose of the first window (tag frame), and angle between its nose and the first column of `C` at the window's middle. **Breaks it** if in the last third of the dive the window noses lie nearer to the file's nose than to the first window's nose. **Supports it** if they stay within 20° of the first window's nose while the file's nose moves more than 90° away. The same two angles are reported for every drifting dive with |said side| ≥ 20°.

**What would break T-2647:** R0 or B1 slope intervals above my line or 0.34 (the tag slid as published); or B2 above its line; or B3 window noses following the file. **Undecided** results weaken it and will be reported as such. A confirmation needs R0 below both lines, and B1 and B3 not breaking it.

## Rival named, not separable here

A whale that swims askew of its own length (sideslip, crabbing in a current) moves the pressure nose without any tag slide. This would bias toward "slid", not toward "sat still", so it cannot make a false confirmation; it can make a false break. B2 does not depend on the direction of travel and separates them in part.

## Units

Dives are not independent: one tag gives several. Every interval draws whole tags. Counts are given per tag and per dive, with every exclusion. Tags of one day (for example 090a/b/c) are different whales on one encounter; I report the result without each date.

## Closest work

- Merged: [#2647](https://github.com/DenisSergeevitch/whales2human/pull/2647) itself (all 27 files, all dives); [#2669 posture audit](../posture-audit/README.md); [#904 frame QC](../../theories/current/frame-qc.md); [#1613 compass repair](../../discoveries/compass-repair.md); [#1632 moved-tag marks](../behaviour-labels/README.md#where-the-tag-moved-on-the-whale). Every dive I use was used by #2647.
- Open PRs searched on 26 December 2026 in `open-prs.tsv` for posture, nose, frame, drift, slide, roll, heading: none re-checks T-2647. Nearest by words only: #3297 (clock offset drift of arrival times), #3195 (common angular drift at Blake Escarpment), #3129 (tag rotation and stereo delay), #3073 (companion turns on T-2868). None tests whether the S06 tag slid.

## Note, 26 December 2026, while coding and before any run

- **Rule 9, sign.** "The data `g` is rotated the opposite way" is wrong. If the whale axes in the tag frame turn by a rotation Q (`C` becomes `QC`), gravity in the tag frame becomes `Qg`, the same way. A real slide is planted as `C → QC` and `g → Qg` (for B2 every band-passed `A` sample → `QA`). A false slide moves `C` only. The intent of the rule, a nose that really moves as the file claims, is unchanged.
- **Rule 4.** "Between any two blocks" is computed exactly, as the largest angle between the first columns of `C` over all pairs of blocks of the dive.

## Note, 26 December 2026, after the results and a second review

Nothing above was changed. Three of its statements are wrong or incomplete. The [result page](README.md) has the corrections.

- **"No independent re-implementation is on record."** There was one. @DenisSergeevitch recomputed the deciding number with their own version in the review of [#2647](https://github.com/DenisSergeevitch/whales2human/pull/2647). [T-2654](../which-sensor/README.md) had its own code for the nose, and [T-2775](../few-days/README.md) had given the number a wider range. [Earlier work](README.md#earlier-work).
- **"The README discovery table has no row to change."** It has a row for T-2647. The result agrees with it, so it stays.
- **Rule 1, block time.** At 12.5 Hz (133b, 134a) a block of round(5·fs) samples lasts 4.96 s, not 5 s. The [result does not change](posthoc_review.txt).
