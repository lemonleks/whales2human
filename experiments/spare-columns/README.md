# Two unused columns follow the clicks at shifted times

[T-2867](https://github.com/DenisSergeevitch/whales2human/pull/2867) · @gulldan with OpenAI Codex · 25 December 2026 · [Plan and prior observations](plan.md) · [Output](audit.txt) · [Open question](../../theories/current/spare-columns.md)

**The time of a selected click helps locate a matching transient on two more channels of the file.** Both match on 933 of 1,326 rows at a tolerance of half a millisecond. A single fixed offset per channel can explain at most 605. Yet the delay **between** the two channels is predicted worse than by a constant in all three sections. A delayed electrical copy or a common recording artifact could pass the first test.

**[Follow-up on the pressure sign](polarity.md).** Reversing one sign and fitting a different model gives 581/933 close delays on selected clicks but only 55/371 on other timing hits. Just ten of the latter pass two geometric screens. The revised test also fails against a neighboring click in the last file.

[Berkenbaum et al., S130](../../SOURCES.md#s130-mauritius-sparring) describe three functional hydrophones. Their five-column WAVs make it possible to inspect the other two columns. All indices below start at zero except data rows after the CSV header. The original measurements use **0, 1, 4**. Their delay field B02 refers to **0 and 4**. Here the extra columns are **2 and 3**. Nothing here changes which instruments are known to work.

## Why look for a shift?

In 081356 a millisecond starting at each location time on column 0 had a median root mean square level 33 times that of the two flanking windows 10 ms away. On columns 2 and 3 the ratios were only **0.014 and 0.010**. The flanking window itself often contained the transient. A scan identified maxima at +10 ms in that file and around −8 to −9 ms in the other two. The original simultaneous-level screen failed. We had seen all three profiles before fitting the timing rule. This is exploratory within one encounter on 4 May 2023. No independent test dates.

[The trigger](timing.py) recovers all 1,672 supplied location times on column 0. On each other column, use the most supported shift in the first 32 seconds of each of the first two files. These gave +2,463 then −2,001 samples on column 2 and +2,494 then −2,028 on column 3. Interpolate or extrapolate using the filename times and within-file samples. The 346 fitting rows include 274 joint matches. The whole-file filter and normalization use future samples. This is a retrospective alignment test.

## How often do both match?

A hit needs detected events on **both** columns within 128 samples of their respective predictions. Zero uses the original time. Frozen keeps the first fitted shift. Decoy is the largest hit count across twelve offsets applied to both predictions together. Local refits two constants on the scored section itself, separately maximizing each column's count. The last comparison favors local offsets by design.

| File and rows | Test rows | Line | Zero | Frozen | Decoy | Local |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 081356 from 32 s | 383 | 344 | 3 | 339 | 4 | 358 |
| 085315 from 32 s | 612 | 400 | 9 | 3 | 26 | 407 |
| 085452 entire | 331 | 189 | 4 | 1 | 17 | 201 |

The preselected count and margin conditions hold in every section. No target fell outside the files. First misses at column 0 samples 9,469,337, 8,197,770 and 22,122 have timing errors of (−1,365, −1,595), (−544, −477) and (−217, −231). The 393 misses do not establish silence. The 085315 section supplies most rows. Dropping it leaves 533/714 hits against 7 at zero. Dropping each of the other sections in turn gives 589/943 and 744/995. These are dependent sections, so no click-level confidence interval is warranted.

* At any pair of fixed integer offsets in ±30 ms the number of joint matches cannot exceed either single-column count. Searching even with access to all the test rows gives separate ceilings of 605 and 632. A change between files is enough to beat that bound. The line does **not** identify a clock process. File-specific constants do very well.
* The partially overlapping validated lists give 462/698, 573/928 and 262/458, against the best decoys of 8, 38 and 27. The first frozen shift wins there on the first file, 484 to 462. No names or video tracks enter this comparison.
* Training peaks have 93 and 24 tied choices on column 2, 115 and 8 on column 3. All 16 combinations of their extrema pass. Joint counts span 324–359, 400–404 and 189–193 at these corners. These ranges measure ambiguity of the fit.

**Additional sensitivity after seeing those results.** Hold the training tolerance fixed and enumerate the Cartesian product of every tied training choice (including interior points, excluding gaps). Reapply the same two pass conditions and all timing controls separately at each choice. All 2,053,440 pass at ±128 samples for both lists. On location rows the full ranges are 324–359, 400–405 and 188–193. The worst advantages over zero and the decoys are 321, 374 and 170 rows. **None pass** across all sections when the test tolerance alone is narrowed to ±64 samples (0.25 ms). Even the largest counts for the second and third files are only 266/612 and 161/331. This failure applies to the vote. The original report inferred a coarse resolution limit from it. The following check overturns that inference.

## What sets the quarter-millisecond result?

**Correction, 31 December 2026.** [@YevgeniyMovsesov’s independent recount](https://github.com/DenisSergeevitch/whales2human/pull/2867#pullrequestreview-6578947083) reproduced the original 409 and 70 output lines on the same complete files and proposed a different way to center the line. We reproduced the timing comparison from the seven pinned inputs. A second Codex worker independently reconstructed the median shifts and counts from these same files. This is a post hoc sensitivity check on one encounter. [Method](plan.md#recheck-of-the-timing-interpretation) · [Code](recenter.py) · [Counts](recenter.txt).

Keep the 78/88 and 196/258 joint fitting hits selected by the original line at ±128 samples. Use their median event offsets as the two anchors for each column. Column 2 gives +2,542.5 and −2,076.5 samples, column 3 gives +2,507 and −2,101. In 085315 both lie outside the original [winning ranges](audit.txt#L210-L213) of −2,032 to −2,001 and −2,035 to −2,028. Searching every tie in that vote could never have found these centers.

| Location rows | Original vote at ±64 | Medians at ±64 | Zero | Best of 12 shifts of median line | Medians at ±32 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 081356 from 32 s | 25/383 | 341/383 | 1 | 2 | 280/383 |
| 085315 from 32 s | 88/612 | 384/612 | 3 | 13 | 320/612 |
| 085452 entire | 124/331 | 176/331 | 3 | 10 | 86/331 |

At ±64 samples (0.25 ms), recentering gains 689 and loses 25 matches, **901/1,326 versus 237/1,326**. All three sections clear both thresholds. At ±32 the last section falls below half. At ±128 the medians give 956 versus 933. All waveform and delay tests below retain the original 933.

**The choice of marks matters.** At ±64 the same median line gives 476/698, 528/928 and 214/458 on the overlapping validated lists. The last section fails. Restricting those lists to marks more than 8 ms from every location in the file gives **150/314, 151/311 and 53/127**, below half in every section despite only 3, 8 and 2 matches at the best shifted controls. In total that is 354/752. The finer alignment holds for selected location rows. It cannot establish clock accuracy, separate sensors or a second animal.

## Is there more than an energy peak?

For each joint match, compare the first millisecond on column 0 to the best matching cut on each spare column, allowing either polarity. Use the weaker of the two correlations. Substitute the preceding or following matched click's two recordings together with identical search freedom. All 933 cuts had coverage. The table gives wins over each substitute and strict wins over both on the same row.

| File | Rows | Median score, real / preceding / following | Beat preceding | Beat following | Beat both |
| --- | ---: | --- | ---: | ---: | ---: |
| 081356 | 344 | .643 / .550 / .542 | 253 | 270 | 212 |
| 085315 | 400 | .653 / .547 / .552 | 302 | 289 | 241 |
| 085452 | 189 | .702 / .579 / .575 | 155 | 155 | 136 |

Each win rate against one neighbor exceeds 55%. The only adjacent pair under 8 ms apart, rows 800 and 801, gave one win and one loss. Restricting substitutions to the same supplied name, scene and track gives 213 and 219 wins out of 297 in 081356, 123 and 117 out of 156 in 085452. No such groups in 085315. These names already use acoustic information. This check is conditional on timing hits and can reflect click strength or recording quality as well as shape. It does not verify identity.

## Can the two columns supply another direction?

[The delay fit](direction.py) used a **common** window for 2 and 3. The 274 training hits gave a prediction in samples of −12.7122 + 0.6240 B01 + 0.0345 B02. A simple direction-dependent delay should improve on the training median (−27.8013) and beat rotations and misplaced windows. All 1,672 rows had complete windows. Only timing matches enter the primary fit and score.

| File | Mean absolute error / median baseline | Within 3 samples | Center on unshifted time | Center 32 ms early |
| --- | ---: | ---: | ---: | ---: |
| 081356 | 34.52 / 26.47 | 19/344 | 17 | 31 |
| 085315 | 35.28 / 34.40 | 20/400 | 24 | 32 |
| 085452 | 31.09 / 24.56 | 13/189 | 26 | 41 |

Each control fits its own training regression. Only 52/933 are within three samples against 104 a full 32 ms early. Row 91 gives +52.94 when the model expects −12.99. Rotating within named groups barely changes error (32.55 to 32.85 or 33.06, 30.68 to 30.93 or 31.03). Including timing misses also fails. In the output the extra “pooled” lag summary joins **only the first two** test sections. The final file is always shown separately. Lag settings 0–3 mean predicted center, original center, 32 ms early, 32 ms late.

This rejects one way of using these columns geometrically. Unknown polarity, different out-of-plane positions, channel processing, competing pulses and echoes can break the fit. No calibration here separates reflection from another whale. A recorder association cannot show what a recipient heard or did.

## Reproduce

Use Linux with Bash, sha256sum and uv. [S130](../../SOURCES.md#s130-mauritius-sparring) has no verified separate data licence. Use existing copies you have permission to use, about 750 MB. Set `S130` to the absolute path of the directory containing `01_data/` with the paths in the [three WAV](audio.sha256) and [four table](../sparring-raw.sha256) manifests. From the repository root run

```sh
method="$PWD/experiments/spare-columns"
scratch="$(mktemp -d)"
ln -s "${S130:?Set S130 to the input directory}" "$scratch/inputs"
cd "$scratch"
bash "$method/replay.sh"
```

Expect seven checksum confirmations, `Spare-column checks match`, `Polarity and additional event checks match` and `Median timing checks match`. [The script](replay.sh) reads local inputs only and compares [the original audit](audit.txt), [the polarity test](polarity.txt) and [the timing correction](recenter.txt) byte for byte. No manual decisions, video, third-party notebooks or model files. The [first commit](https://github.com/gulldan/whales2human/commit/67315bc77980cf86b8f53b0be6f29da4a01d9afd) disclosed the earlier local timing and direction results and fixed the additional constant, corner and waveform comparisons before calculating them. Codex implemented the analysis. A separate Codex worker reconstructed the main counts, delay fit and waveform comparisons from the same original inputs. This checks implementation only.
