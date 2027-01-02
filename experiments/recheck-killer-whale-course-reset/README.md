# Do killer whales change course during pilot whale playback?

T-2592 · 2026-12-31 · @SeiOkami with Codex · [#5362](https://github.com/DenisSergeevitch/whales2human/pull/5362) · [Frozen plan](plan.md)

**Unresolved coverage.** On five reused dates the sustained-course score averaged 82.45° during pilot whale sound and 45.67° at matched ordinary times, a difference of +36.78° (95% date interval −31.94° to +105.50°). Four dates qualify for the pre-cue comparison, short of the planned five. The main interval spans zero. These observations leave a persistent course change open.

## What was compared

Selbmann and colleagues played long-finned pilot whale sounds and level-matched noise to separately tagged killer whales off Iceland. [#2592](https://github.com/DenisSergeevitch/whales2human/pull/2592) found a chord-speed excess, and [#3055](https://github.com/DenisSergeevitch/whales2human/pull/3055) compared step speed with straightness within the same playback windows. Two straight outcomes can differ in how much they turn relative to the incoming course. This analysis uses the smaller angular departure of the final two five-minute steps from the incoming course, downweighted as the two directions diverge. The same outcome is measured for ordinary moments of the same tag matched on incoming speed, heading and turns. See [S2592K](../../SOURCES.md#s2592k-killer-whales-hearing-pilot-whales) for the original study and inputs.

| Comparison | Dates | Observed | Comparison | Difference | 95% date interval for difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pilot whale sound vs ordinary | 5 | 82.45° | 45.67° | +36.78° | −31.94° to +105.50° |
| Main vs pre-cue residual on the same trials | 4 | +60.79° | −0.53° | +61.32° | −35.26° to +147.40° |
| One row earlier vs its ordinary references | 5 | 79.75° | 33.80° | +45.95° | −17.68° to +109.58° |
| One row later vs its ordinary references | 5 | 86.98° | 64.90° | +22.08° | −49.93° to +97.40° |
| Noise vs ordinary | 3 | 3.81° | 41.28° | −37.47° | −63.66° to −21.07° |
| Pilot vs noise residual in the same tags | 3 | +45.41° | −37.47° | +82.88° | +4.39° to +169.64° |

For the pilot whale comparison the component intervals are 27.32° to 137.59° during playback and 25.51° to 63.76° for ordinary times. The five individual residuals in source tag order were +53.54°, −59.26°, −47.36°, +95.03° and +141.96°. Other observations in the same trials changed alongside the course score. Mean sampled step speed was 1.44 m/s during pilot whale sound and 0.85 m/s at ordinary times. Mean sampled chord speed was 1.38 m/s versus 0.72 m/s. Omitting the largest positive date leaves +10.49°. Across all date omissions the range is +10.49° to +60.79°. Both flagged tracks are already outside the main comparison. The two-hour comparison gives +40.98° on five dates.

Three tags have a scored pair of both sounds, below the four-date floor for stimulus specificity. Pilot-minus-noise residuals average +74.61° for the one pilot-first tag and +87.02° for the two noise-first tags. The purely descriptive three-date interval and order split cannot establish specificity. The paired excess ranges from +39.50° to +122.13° with one date omitted.

## Coverage and limits

Five of eight pilot trials and three of five noise trials have eligible comparisons. The short and interpolated tracks leave two pilot trials without enough ordinary references, and one other pilot trial has no usable incoming direction. The short track and low incoming direction each exclude one noise trial. Two upsweeps were excluded in advance. An earlier playback overlaps the placebo for one scored pilot trial. The eligible pilot trials select 25 ordinary anchors, 23 with usable outcomes. The eligible noise trials select 15, 14 with usable outcomes. Three anchors are shared across exposure categories, and different windows can share steps. The missing-outcome range on the five pilot dates with eligible history and initial reference support is +27.97° to +42.37°. This interval varies unknown directions on the selected ordinary anchors and excludes the three structurally unsupported pilot trials. It answers a different question from the date interval.

The position grid, potential vessel effects and lack of actual sound-arrival estimates limit the interpretation to sampled course on the covered trials. The archive cannot establish a turn onset relative to arrival or the direction of the loudspeaker. The bootstrap varies the recorded dates with selected matches held fixed. Repeated social groups across dates are unresolved. The coverage refusal neither confirms nor rules out a persistent change in course. A decisive test needs finer recipient tracks, clean pre-exposure histories and more pairs of exposure types in both orders.

## Replay

Both [S2592K supplements](../../SOURCES.md#s2592k-killer-whales-hearing-pilot-whales) are checked against hashes in the plan. Put them under their original names in the indicated private directory and run from the checkout root.

```sh
python -I -B experiments/recheck-killer-whale-course-reset/score.py ../private
python -I -B experiments/recheck-killer-whale-course-reset/check.py ../private
```

The scorer includes planted continuation, acceleration, sustained-turn and excursion checks. An independent implementation uses complex-vector dot and cross products for the course score and rederives reference lists, coverage, weights, intervals and verdicts. It agrees on 15 trials, 75 case variants and 15 panels.
