# When two pulses keep their spacing up the cable

[What this tells us](../../theories/current/canyon-ray.md) · @gulldan with OpenAI Codex, 25 December 2026. An exploratory audit. The unit for the impossibility result is a **specific set of arrival marks**. A doublet is a candidate pair of pulses on the deep hydrophone, with assignments on three other channels. The receiver channels are observations of the same event.

## Reproduce

From the repository root on Linux, with uv, Bash, curl, sha256sum and cmp. Use a fresh working directory. The following downloads one public 463 MB FLAC from NOAA there, checks its SHA-256 before decoding, reconstructs decisions and compares five text reports. Python 3.12, NumPy 2.2.6, SciPy 1.15.3 and SoundFile 0.13.1.

```sh
E="$PWD/experiments/canyon-ray"
scratch=$(mktemp -d)
cd "$scratch"
bash "$E/replay.sh"
```

The [short example](witness.py) locates the pair in three file minutes and checks each baseline with exact integers. The [full selection](panel.py) starts at file sample zero. [Short-path checks](echoes.py) use the same three minutes. [Curvature](curvature.py) uses rational arithmetic. [Constructed emitters](verify.py) reproduce all eight predictions from the printed parameters in [solutions.csv](solutions.csv) with a separate distance calculation. Platform differences may affect the last printed digit. The optional search reruns the numerical discovery step in its own directory. The layered calculation needs only the standard library.

```sh
uv run --no-project --python 3.12 python -I "$E/layers.py" >layers.txt
cmp layers.txt "$E/layers.txt"
mkdir search
cd search
uv run --no-project --python 3.12 --with scipy==1.15.3 --with numpy==2.2.6 python -I "$E/search.py"
uv run --no-project --python 3.12 python -I "$E/verify.py"
```

The search has three fixed seeds. Optimizer versions can find different admissible points. A failed search cannot rule out a source. A feasible construction is a claim about distances, bounded times and a possible sequence of emissions. No claim covers signal amplitude, the entire wave field, or which arrival would dominate a detector.

## How the example was found

The [first plan](protocol/plan.md), [implementation decisions](protocol/implementation.md) and [file overlap](protocol/shared-recording.md) preceded scoring the two upper channels. These are local research notes, not public preregistrations. The [later plans](plan.md) disclose outcomes already known at each step. This compact independent recount reads the channels together since the rules are fixed. It repeats the principal comparisons. The first three-minute implementation asserted no clipped samples. The whole-file replay drops marks within ±196 samples of a rail, matching the original protocol. This removes one channel 2 candidate. An orientation check deliberately places a receiver below the deep reference in the calculation.

On O at nominal depth 275 m, 398,793 pairs were 40–350 ms apart. A unique possible first mark on N at 250 m remained for 367,436. The mirror fit was feasible for 256,783 and later models separated at the uppermost receiver for 138,753. After choosing 38,480 disjoint pairs by neighboring support and retaining those with support ≥4, the original test had 36,291. No late N times or upper channel marks entered this choice. The detector is not species specific.

[Full-file results](panel.txt). Parentheses give medians under 200 displacements in time. The late counts require an early hit on that sensor and retain its time under displacement. The one-third column uses the delayed emitter of [#2812](https://github.com/DenisSergeevitch/whales2human/pull/2812). Tolerance ±2 ms.

| Baseline | Eligible | First hit | Surface | One-third | Same position repeated |
|---|---:|---:|---:|---:|---:|
| 100 m | 36,291 | 3,225 (2,016) | 154 (182) | 191 (183) | 438 (182) |
| 75 m | 5,428 | 880 (338) | 37 (51) | 54 (52) | 220 (50) |
| 100 m with reversed direction | 36,291 | 3,431 (2,026.5) | 162 (187) | 148 (191) | 453 (187) |

No pair had a surface hit at both upper receivers. The [original sensitivity table](protocol/scores.csv) keeps hits at both tolerances, support levels, directions and alternative speeds. At 100 m only 134 of 3,225 early matches had the image alone, against 165 for the delayed source alone and 392 for the fixed repeat alone. A further 46 matched multiple alternatives and 2,488 matched none. Dropping a single minute could put the image 43 behind the delayed source and 288 behind the fixed repeat. Even at 1475 or 1525 m/s it lost to both. With ±4 ms tolerance and the larger separation requirement it scored 93 vs 120 and 273. The lower-support set at ±2 ms had 2 vs 4 and 20 from 88 early hits. The 3° tilt stress left 574 primary candidates with two image-only hits. The surface forecast failed. Many first marks can even be recovered with the wrong receiver direction. The [next search](protocol/diagnostic-plan.md) extrapolated the first delay linearly to predict both pulses. It found 1,170 matching pairs on both upper receivers, of which 1,071 had a separate late N match. This deliberately favors near-constant spacing. Among those, 681 had all six cross-channel waveform matches ≥0.60 in absolute correlation, compared with a median of 6 and maximum of 15 under 200 paired rotations. Require all four differences to the two far receivers to exceed 4 ms in magnitude and 669 remain across 11 file minutes. One date, no estimate of prevalence.

The [first bound](protocol/bound-plan.md) allowed each timing error to vary separately wherever the same mark occurred. At ±5 ms it excluded both specific models on both baselines for 14 of 1,071 pairs but none with both waveform and offset screens. The [joint test](protocol/joint-plan.md) keeps each mark consistent. Its [proof](proof.md) and [integer replay](witness.py) allow individual errors on all marks, h=250–300 m, speed 1400–1600 m/s, vertical span ≥90% of nominal and total sensor distance ≤102%. Among 669 selected pairs, at ±2, ±5 and ±10 ms the surface exclusions at both receivers are 667, 591 and 0. Exclusions of **both** models at both receivers number 85, 19 and 0. The 19 span eight file minutes. Dropping any minute leaves at least 12. The first of these 19 in time, disjoint row 11948 (zero based), gives the [example](witness.txt). This is a post-selection counterexample, not a fresh performance test.

### What was checked separately

The compact scripts reconstruct the main tables above from sound. The original analysis used 60 s buffered blocks for the waveform check. For speed the compact replay filters three seconds centered on each occupied second for that check only. Both procedures give 681 passing, 669 after the offset screen and the same first qualifying index. Detector timing still uses 60 s in both. Shape agreement alone cannot establish a shared path. Requiring a larger absolute offset of >14 ms on all four far measurements would keep 6 of the 19 and remove the example. Also requiring >5 ms on N would keep 5 and remove the example.

These additional aggregates preserve the exploratory steps and sensitivity checks. Their detailed rules are in the linked protocols. The compact command does not regenerate every diagnostic row. In the reports M is the surface path, B the one-third source and S a repeat at the same position.

* [Direction](protocol/orientation.csv) and [extra N checks](protocol/gates.csv) under the [diagnostic protocol](protocol/diagnostic-plan.md). With both orientations separated from zero and each other (U) the 100 m receiver gave 1,276 early matches against 1,052 inverted, 1,482 with zero delay and 3,028 under linear extrapolation.
* [Initial](protocol/exclusion.csv) and [joint](protocol/joint.csv) exclusions. In these two files “hits” count contradictions, “drop” the minimum after omitting one occupied minute. P has both upper matches, C adds N, D adds the offset test and 6 denotes six shape matches. The [hash](protocol/recovered.sha256) names the private intermediate assignments from the first computation.
* [Repeating short returns](protocol/repeat.csv) under the [alternating-pulse check](protocol/repeat-plan.md). The fitted lags passed the rotation and time-shift checks at three receivers, missing the rotation requirement on 75 m.

## Checks on the explanations

* [Apparatus](protocol/artifact-plan.md). Among 468 coherent pulses in ±60 s, the 1797-tick spacing appears once between neighbors. Two hundred other predicted cycles give no other hits within ±2 ticks. Both pulses have stronger relative energy at 2–3 than at 4–4.7 kHz under a contrast adapted from T-2560, by 4.27 and 7.75 dB. This cannot exclude an engine, electronics, a different animal or other propagation.
* [Shorter returns](protocol/short-plan.md). There are intervening signals. After 302 and 303 ticks on O, two short candidates resemble inverted copies of the respective main pulses (−0.725 and −0.726). No match to these templates reached 0.60 on another channel anywhere 10–115 ms after either main pulse. Across 70 local candidate pairs the image, one-third and unchanged models gave 0, 2 and 10 double matches on the two far channels. A [flat bottom at 345 m](protocol/floor-plan.md) gave zero in 35 feasible cases. This is the release depth, not a calibrated reflection depth. [Fitting separate lags by receiver](protocol/repeat-plan.md) recovered some recurring shorter signals. Their common origin is unknown. [Results](echoes.txt).
* [Positions along the ray](plan.md). At nominal h and c, a tilted line permits a delayed source at f=0.19518848. The largest residual is 4.7361 ms against an allowance of 5. A vertical search reached only 6.5767 ms. Letting depth, speed and cable scale also vary gave 4.1523 ms. All 27 searches and the distinct off-ray symmetry are checked in [geometry.txt](geometry.txt).
* [A sufficient bound for every fraction](curvature-plan.md). At 1 ms, the lower bound is +12.17970 m² s for nominal 25 and 100 m, +0.94649 for 25 and 75 m, and −93.29686 for 75 and 100 m. Only positive values exclude the ray. [Results](curvature.txt). Another implementation independently checked all integer microseconds from 0 to 2,000. The short baseline contains information missing from the two long ones.
* [Refraction](layers-plan.md). For a geometric arrival without an extra wait at the surface, in horizontally homogeneous, isotropic layers, the 100 m receiver gives a separate [set of constraints](layers.txt). At ±5 ms and ≤10 m horizontal separation a nonincreasing speed profile excludes a surface return. So does a profile confined to 1500–1550 m/s with monotone first path at that receiver. Envelopes 1450–1550 and 1400–1600 leave it open. The date has no verified timing tolerance, profile or cable orientation in this analysis.

## Source and scope

[S1812G](../../SOURCES.md#s1812g-gulf-receivers), BOEM, Cornell University and Woods Hole Oceanographic Institution, [NOAA NCEI](https://doi.org/10.25921/5zsb-7z22) (2023). [Original file and terms](protocol/source.md). Canyon on 7 July 2018 starting 06:59:29 UTC, 13,743 complete seconds, 9766 Hz. The [2018 report](https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/shru_2018/boem_ngomexpam_shru_2018_canyon/ancillary/GOM_PAM_2018_MP_SHRU_Rev_Final_Report_13Dec2019.pdf) by Ying-Tsong Lin and WHOI (2019), Tables 1–3 and section 4, and the [deployment metadata](https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/shru_2018/boem_ngomexpam_shru_2018_canyon/metadata/NGoMexPAM_SHRU_2018_Canyon.json) DATA_COMMENT document the array. Their respective SHA-256 hashes are f858a523f1846c17bfddfa57a5fbe4b9c631e886640c7c71140beb51b0728c8a and 67a4e178b28abf79e71446e3188af8b660f43ae75699e26719ea66659010c631. The instrument drift of 0.8 ms in six months is not an interchannel or arrival-picking uncertainty. No calibration of the errors by this clock claim.

Same water as [T-2560](../../discoveries/pace-of-the-hour.md) and [T-2634](protocol/shared-recording.md). Related [#2730](https://github.com/DenisSergeevitch/whales2human/pull/2730) uses other sensors with potential Gulf overlap. No biological replication. This study makes no reassignment of the codas in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7960844985). Direct and reflected arrival methods predate this test, including Aaron Thode [2004](https://doi.org/10.1121/1.1758972) and [2005](https://doi.org/10.1121/1.2049068).
