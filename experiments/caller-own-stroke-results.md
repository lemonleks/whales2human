# caller-own-stroke: output of the frozen run

[Plan](caller-own-stroke-plan.md) (commit `978d4fb`) · [scorer](caller_own_stroke.py) (development selection and `FROZEN_CUE = "C1"` committed in `8d23563` before the held run) · [result page](../theories/failed/caller-own-stroke.md)

The four commits of the plan, scorer, held run and first post hoc round are timestamped between 11:44 and 11:53 on one day. Git shows their order, not when each step was done.

`$D` is a local copy of the source files listed in SOURCES.md, holding `S01/retag.csv` (S19A) and `S06/` (the prh files).

```sh
python3 -I experiments/caller_own_stroke.py --retag "$D/S01/retag.csv" --tags "$D/S06" --held
```

The `--dev` run prints the first two sections only. Output of the `--held` run, copied unchanged (the tag-by-tag development counts are shortened to the total line):

```
## Development dates
[13 development tags, all sha256 ok; sw106a skipped 94 edge points]
total points 3189; C1+ 955; C2+ 228; mean Y 0.898

## Development selection (leave one development date out)
 C1
  2014-04-16: n=144 cue+=53 rival=0.21172 cue=0.21236 gain=-0.00064 scored
  2014-04-24: n=106 cue+=26 rival=0.20885 cue=0.21037 gain=-0.00151 scored
  2014-04-29: n=304 cue+=97 rival=0.23853 cue=0.23846 gain=+0.00006 scored
  2015-03-02: n=1021 cue+=347 rival=0.24549 cue=0.24549 gain=-0.00000 scored
  2015-03-19: n=330 cue+=86 rival=0.31310 cue=0.31304 gain=+0.00006 scored
  2015-03-26: n=448 cue+=177 rival=0.19845 cue=0.19870 gain=-0.00024 scored
  2015-03-31: n=836 cue+=169 rival=0.22151 cue=0.22202 gain=-0.00051 scored
  C1: equal-date mean gain -0.00040; positive on 2/7 scored dates
 C2
  2014-04-16: n=144 cue+=23 rival=0.21172 cue=0.21312 gain=-0.00140 scored
  2014-04-24: n=106 cue+=6 rival=0.20885 cue=0.20846 gain=+0.00040 scored
  2014-04-29: n=304 cue+=28 rival=0.23853 cue=0.23861 gain=-0.00009 scored
  2015-03-02: n=1021 cue+=79 rival=0.24549 cue=0.24569 gain=-0.00020 scored
  2015-03-19: n=330 cue+=20 rival=0.31310 cue=0.31322 gain=-0.00012 scored
  2015-03-26: n=448 cue+=25 rival=0.19845 cue=0.19844 gain=+0.00001 scored
  2015-03-31: n=836 cue+=47 rival=0.22151 cue=0.22247 gain=-0.00095 scored
  C2: equal-date mean gain -0.00034; positive on 2/7 scored dates
selection: C1 -0.00040, C2 -0.00034 -> chosen C1 (default: neither positive)
frozen cue model on all 3189 development points: cue coefficient (per unit cue, log-RMS units) -0.0095; standardized weights const=+0.898 turn0=+0.015 turn1=+0.006 depth=-0.011 vspeed=+0.067 pitch=+0.059 absroll=-0.017 rollsd=-0.003 activity=-0.000 ownhist=-0.010 elapsed=-0.031 stroke0=+0.250 stroke1=+0.079 C1=-0.004

## Held-out dates
sw091a 2015-04-01 sw15_091aprh10.mat sha256 ok codas=119 own=56 ownfast=43 points=174 C1+=47 C2+=36 skipped={} names(own)=TBB:56
sw091b 2015-04-01 sw15_091bprh10.mat sha256 ok codas=128 own=54 ownfast=49 points=157 C1+=49 C2+=44 skipped={} names(own)=SAM:54
sw097a 2015-04-07 sw15_097aprh10.mat sha256 ok codas=44 own=15 ownfast=13 points=52 C1+=13 C2+=11 skipped={} names(own)=TBB:15
sw100a 2015-04-10 sw15_100aprh10.mat sha256 ok codas=47 own=25 ownfast=0 points=69 C1+=22 C2+=0 skipped={} names(own)=LAIUS:25
sw100b 2015-04-10 sw15_100bprh10.mat sha256 ok codas=173 own=55 ownfast=17 points=154 C1+=48 C2+=17 skipped={} names(own)=SOPH:55
sw103a 2016-04-12 sw16_103aprh10.mat sha256 ok codas=134 own=47 ownfast=0 points=218 C1+=45 C2+=0 skipped={} names(own)=UNID:47
sw115b 2016-04-24 sw16_115bprh10.mat sha256 ok codas=45 own=7 ownfast=0 points=50 C1+=7 C2+=0 skipped={} names(own)=LADYO:7
sw133a 2016-05-12 sw16_133aprh10.mat sha256 ok codas=52 own=31 ownfast=20 points=108 C1+=30 C2+=20 skipped={} names(own)=JOCASTA:31
sw133b: excluded (no own codas)
sw134a 2016-05-13 sw16_134aprh13.mat sha256 ok codas=42 own=17 ownfast=0 points=60 C1+=13 C2+=0 skipped={'edge': 2} names(own)=LAIUS:17
total points 1042; C1+ 274; C2+ 128; mean Y 0.947

## Held-out test, frozen development models, cue C1
  2015-04-01: n=331 cue+=96 rival=0.18839 cue=0.18824 gain=+0.00015 scored
  2015-04-07: n=52 cue+=13 rival=0.24516 cue=0.24495 gain=+0.00021 scored
  2015-04-10: n=223 cue+=70 rival=0.16476 cue=0.16488 gain=-0.00012 scored
  2016-04-12: n=218 cue+=45 rival=0.18198 cue=0.18179 gain=+0.00019 scored
  2016-04-24: n=50 cue+=7 rival=0.23360 cue=0.23419 gain=-0.00059 scored
  2016-05-12: n=108 cue+=30 rival=0.12245 cue=0.12245 gain=-0.00000 scored
  2016-05-13: n=60 cue+=13 rival=0.16955 cue=0.17002 gain=-0.00047 scored
  held: equal-date mean gain -0.00009; positive on 3/7 scored dates

## Rotation null (999 draws; own codas rotated within each tag's covered time)
null mean -0.00019 95th pct +0.00006 p=0.269

## Future placebo (own coda starting in (t+15, t+20]), fitted on development
  2015-04-01: placebo+=71 gain=+0.00260
  2015-04-07: placebo+=9 gain=-0.00419
  2015-04-10: placebo+=57 gain=-0.00098
  2016-04-12: placebo+=39 gain=+0.00008
  2016-04-24: placebo+=7 gain=+0.00396
  2016-05-12: placebo+=14 gain=-0.00213
  2016-05-13: placebo+=5 gain=-0.00279
placebo mean gain on scored dates -0.00049 (real -0.00009)

## Sensitivities (do not change the verdict)
  without 2015-04-01: -0.00013 (2/6)
  without 2015-04-07: -0.00014 (2/6)
  without 2015-04-10: -0.00009 (3/6)
  without 2016-04-12: -0.00014 (2/6)
  without 2016-04-24: -0.00001 (3/6)
  without 2016-05-12: -0.00011 (3/6)
  without 2016-05-13: -0.00003 (3/6)
  one tag per date ['sw091a', 'sw097a', 'sw100b', 'sw103a', 'sw115b', 'sw133a', 'sw134a']: -0.00015 (2/7)
  drop held tags whose own-coda Name appears in development ['sw091a', 'sw097a', 'sw100b', 'sw133a']: -0.00005 (3/5)
  drop cue points with a heard coda within 1 s of the cue coda (155 points): +0.00002 (4/5)
  secondary outcome window (t+5, t+15], refit on development: -0.00006 (4/7)
  descriptive mean Y by cue per held date: 2015-04-01 0.945 vs 0.943; 2015-04-07 0.672 vs 0.963; 2015-04-10 0.997 vs 0.929; 2016-04-12 1.034 vs 0.991; 2016-04-24 0.754 vs 0.857; 2016-05-12 0.934 vs 1.114; 2016-05-13 0.904 vs 0.635

## Verdict (plan rule)
NOT HELD
```

## Independent recount

[caller_own_stroke_check.py](caller_own_stroke_check.py) shares no code with the scorer. It rereads the S19A table and every prh file, rebuilds the grid, features and outcome, refits both models on development and scores the held dates. The rotation null is not recomputed. With G ≤ 0 the verdict does not depend on it.

```sh
python3 -I experiments/caller_own_stroke_check.py "$D/S01/retag.csv" "$D/S06"
```

```
sw133b no own coda
dev points 3189 cue 955
held points 1042 cue 274
0401 n=331 cue=96 gain=+0.00015
0407 n=52 cue=13 gain=+0.00021
0410 n=223 cue=70 gain=-0.00012
1604 n=218 cue=45 gain=+0.00019
1612 n=108 cue=30 gain=-0.00000
1613 n=60 cue=13 gain=-0.00047
1624 n=50 cue=7 gain=-0.00059
equal-date gain -0.00009, positive 3/7
verdict without rotation: NOT HELD (G <= 0)
```

(Date keys: 0401 = 2015-04-01, 1604 = 2016-04-12, 1612 = 2016-05-12, 1613 = 2016-05-13, 1624 = 2016-04-24.)

The recount copies the date split, the release cutoffs and the edge rule from the plan and scorer, and hard-codes the frozen cue C1. It does not redo the development selection, placebo or sensitivities.

## Post hoc after independent review

These were written and run after the held result and after review. They do not change the planned verdict. *After a second review*, section D was withdrawn and the readings of B and C were corrected (notes below).

```sh
python3 -I experiments/caller_own_stroke_posthoc.py --retag "$D/S01/retag.csv" --tags "$D/S06"
```

Output (per-tag load lines omitted; they match the main run except sw106a, which has 56 development points and 93 edge skips under A; sw134a keeps its 2):

```
## A. Plan reading of the edge rule: finite samples in (t-21, t+12]
total points 3190; C1+ 955; C2+ 228; mean Y 0.898
  selection: C1 -0.00039, C2 -0.00034
total points 1042; C1+ 274; C2+ 128; mean Y 0.947
  2015-04-01: n=331 cue+=96 rival=0.18832 cue=0.18817 gain=+0.00015 scored
  2015-04-07: n=52 cue+=13 rival=0.24505 cue=0.24484 gain=+0.00021 scored
  2015-04-10: n=223 cue+=70 rival=0.16470 cue=0.16483 gain=-0.00012 scored
  2016-04-12: n=218 cue+=45 rival=0.18187 cue=0.18167 gain=+0.00020 scored
  2016-04-24: n=50 cue+=7 rival=0.23355 cue=0.23415 gain=-0.00060 scored
  2016-05-12: n=108 cue+=30 rival=0.12241 cue=0.12241 gain=-0.00000 scored
  2016-05-13: n=60 cue+=13 rival=0.16951 cue=0.17000 gain=-0.00049 scored
  held (plan reading, cue C1): equal-date mean gain -0.00009; positive on 3/7 scored dates

## B. Free cue effect on held dates (residual of the frozen rival regressed on C1, per date)
  2015-04-01: cue+=96 residual difference -0.0732  raw difference +0.0014
  2015-04-07: cue+=13 residual difference -0.1497  raw difference -0.2911
  2015-04-10: cue+=70 residual difference +0.0215  raw difference +0.0682
  2016-04-12: cue+=45 residual difference -0.0472  raw difference +0.0426
  2016-04-24: cue+=7 residual difference -0.1910  raw difference -0.1027
  2016-05-12: cue+=30 residual difference -0.1091  raw difference -0.1804
  2016-05-13: cue+=13 residual difference +0.1593  raw difference +0.2699
  equal-date mean residual difference -0.0556 log units, 95% t-interval -0.1641 to +0.0528 (7 dates)

## C. Proxy check: detrended pitch RMS (deg) in 10 s windows over whole records
  tag: surface (depth < 10 m) | steep descent or ascent (|v| > 0.8 m/s, depth > 50 m) | deep level (|v| < 0.2, depth > 300 m)
  sw061b:  5.96 (n=1330) |  2.18 (n=860) |  2.43 (n=301)
  sw078a:  1.56 (n=926) |  2.16 (n=860) |  1.92 (n=408)
  sw078b:  1.32 (n=711) |  2.55 (n=241) |  2.16 (n=193)
  sw078c:  5.23 (n=1803) |  2.98 (n=979) |  2.98 (n=339)
  sw085a:  2.36 (n=1523) |  2.26 (n=731) |  1.89 (n=326)
  sw090a:  2.01 (n=1205) |  2.79 (n=985) |  2.66 (n=305)
  sw090b:  1.96 (n=1059) |  3.70 (n=909) |  3.17 (n=293)
  sw091a:  4.53 (n=1477) |  2.54 (n=1112) |  3.13 (n=280)
  sw091b:  2.12 (n=1353) |  2.66 (n=950) |  2.38 (n=216)
  sw097a:  1.99 (n=525) |  2.48 (n=888) |  2.23 (n=254)
  sw100a:  1.19 (n=855) |  1.75 (n=332) |  1.90 (n=134)
  sw100b:  2.00 (n=1311) |  2.89 (n=894) |  2.46 (n=261)
  sw103a:  9.61 (n=2686) |  2.38 (n=732) |  2.18 (n=303)
  sw106a:  0.80 (n=1241) |  2.77 (n=799) |  2.21 (n=284)
  sw106b:  3.16 (n=1268) |  2.75 (n=686) |  2.64 (n=408)
  sw114a:  7.26 (n=2365) |  1.88 (n=648) |  1.98 (n=308)
  sw114b:  9.10 (n=1849) |  3.02 (n=933) |  2.43 (n=281)
  sw115b:  7.75 (n=616) |  1.85 (n=98) |  3.70 (n=57)
  sw119a:  2.31 (n=725) |  1.90 (n=1232) |  2.12 (n=300)
  sw119b:  2.75 (n=499) |  3.18 (n=973) |  3.15 (n=390)
  sw133a:  1.67 (n=970) |  2.52 (n=641) |  2.05 (n=498)
  sw133b:  5.40 (n=2902) | 11.04 (n=125) |   nan (n=0)
  sw134a:  1.16 (n=1433) |  2.12 (n=453) |  1.99 (n=195)
```

This output was rerun after section D was removed from the script and is unchanged otherwise.

Reading:
- A: the plan's own edge rule gives the same held counts and gain. The scorer's t + 15 rule removed a single sw106a point more than the plan's rule.
- B: estimated freely, pitch variability after an own coda is 0.056 log units lower than the frozen rival expects (about 5%). The across-date 95% interval runs from −0.164 to +0.053 (about −15% to +5%), with 5 of 7 dates negative. Effects in that range are neither shown nor excluded.
- C: the measure is about 2–3° in steep descents and at deep level alike. At the surface it ranges from 0.8° to 9.6° by tag. Whales stroke in both of the deep states ([T-1335](../theories/failed/swim-rhythm.md) measured 0.155–0.235 Hz in steady descents and ascents), so this table cannot say whether the measure tracks strokes. See R3 below.

*Replaced after the second review:*
- Section D printed "frozen cue coefficient b = -0.0098 … largest possible gain p*b^2 = 0.000025 (reached only if the true effect equals b)", and the reading said: "the most the frozen model could ever gain (0.000025) is below the 95th percentile of the rotation null (0.00006). The HELD branch of the plan rule was out of reach". p·b² is the gain when the true effect equals b, not a ceiling: the gain grows with the true effect. −0.0098 is the refit under A; the frozen coefficient is −0.0095. The form needs p(1 − p). Section D is removed from the script; R1 below replaces it.
- B: "Effects of up to about ±15%". The interval is about −15% to +5%.
- C: "It does not separate active descent from level swimming … It is pitch variability, not a validated stroke measure." The table could not show the first part.

## Post hoc after a second independent review

Written and run after the second review ([caller_own_stroke_review.py](caller_own_stroke_review.py)). R4 was added on 25 December 2026, after the other parts had been run, for two data checks merged meanwhile. None of this changes the planned verdict. Points, models and the rotation null are the scorer's, as run.

```sh
python3 -I experiments/caller_own_stroke_review.py --retag "$D/S01/retag.csv" --tags "$D/S06"
```

About 10 s. Expected output: [caller-own-stroke-review-output.txt](caller-own-stroke-review-output.txt).

- **R1 Power.** The frozen cue coefficient is b = −0.00947 and the held cue share p = 0.263, so p(1 − p) = 0.194. For a true held effect β (log units), the planned gain is about p(1 − p)(2βb − b²). It is zero at β = b/2 = −0.0047 and then grows by about 2|b|p(1 − p) = 0.0037 per log unit (0.0023 exactly for the frozen models on these points). At β = b it is 0.000017. With β added to every held outcome that has the cue, and the planned score, the scorer's rotation null (999 draws, seed 20261223) and the placebo rerun: β = 0 reproduces the planned run (−0.00009, 3/7, p .269). β = −0.025 gives −0.00003 (p .134, not held). β = −0.05 gives +0.00002 on 5/7 (p .053: inconclusive). β = −0.06 gives +0.00005 on 5/7 (p .034, placebo −0.00055: HELD), and so does every larger effect tried. In free terms, a pass needed a held effect of about −0.11 log units (−0.106 missed, −0.116 passed): about twice the estimate of B and inside its interval. Weakly powered, not impossible.
- **R2 Disputed credits.** The rule of T-1938's R5 (same click count, every ICI within 2 ms, a shared tag-to-tag offset) flags 102 own codas, 51 pairs: 37 on sw119a/b, 8 on sw090a/b and 6 on sw091a/b. T-1335 removed the same list. Without them 80 development and 10 held cue labels change. Development still picks C1 (C1 −0.00037, C2 −0.00024), the coefficient is −0.0086, and the held gain is −0.00006 on 4/7 dates. NOT HELD (G ≤ 0, so no rotation was needed).
- **R3 What the outcome tracks.** In the outcome windows of all 4,231 points, a median 61% of the detrended pitch variance lies in a 0.12–0.30 Hz band that contains T-1335's stroke rates, 10% below and 12% above. Deeper than 10 m it is 71% in the band. At the surface (1,230 points) it is 43%, with 28% above 0.30 Hz. The outcome's Spearman correlation with stroke-band pitch RMS is +.86 (+.79 at the surface). With stroke-band dorso-ventral acceleration (Aw z) RMS it is +.49 (+.41 at the surface, +.57 deeper). Free held effects of the cue: stroke-band pitch −0.078 (−0.194 to +0.038, 5/7 negative), stroke-band Aw z −0.059 (−0.242 to +0.125, 4/7), with the two prior windows of the rival measured like the outcome. With the planned rival unchanged: −0.095 (−0.222 to +0.031) and −0.002 (−0.296 to +0.292). So the outcome is mostly stroke-band pitch motion, but it agrees only loosely with the accelerometer. Whether it tracks strokes is open.
- **R4 Posture in doubt.** On ten S06 files the published whale frame drifts within dives ([drifting posture](../discoveries/drifting-posture.md), #2647). Nine are scored here: sw106b, sw114b, sw061b and sw090a in development, sw091a, sw100a, sw103a, sw133a and sw134a held. sw115b (held) is off by about 74° throughout (same page). sw106b, sw114b and sw119b have one wrong axis sign, which corrupts heading but not pitch ([compass repair](../discoveries/compass-repair.md), #1613). Without these 11 tags, 1,388 development points on 6 dates and 363 held points on 3 dates remain. On them the development cue helps (C1 +0.00127, C2 −0.00076; coefficient −0.0811). But the held gain is −0.00024, positive on 1 of 3 dates: NOT HELD. The free held effect is −0.035 (−0.310 to +0.240). On the remaining tags the outcome's correlation with stroke-band Aw z is +.56.

Not checked: the pressure faults audited in [#2032](https://github.com/DenisSergeevitch/whales2human/pull/2032). Depth and vertical speed are rival features here, and depth splits R3.

## Post hoc, after the maintainer's review (29 December 2026)

The plan lists sw133b as a held tag; the scorer dropped it for having no credited own coda, a rule copied from T-1938 that this plan does not state. S19A leaves `Focal` blank on all its 157 codas, so its caller is unknown and its points are coded as without the cue. [`caller_own_stroke_133b.py`](caller_own_stroke_133b.py) keeps it, repeats the plan's rotation null and placebo, takes its pitch sign both ways, reads the two 12.5 Hz files both ways, and adds runs inside documented wear. Its full output is [saved](caller-own-stroke-133b-output.txt), about 30 s. Run A repeats the planned held score, p and placebo exactly.

| Run | Held points | Gain | Dates | Rotation p |
|---|---:|---:|---:|---:|
| A. Planned run, without sw133b | 1,042 | −0.00009 | 3/7 | .269 |
| B. sw133b kept, read as the scorer would (its pitch upside down) | 1,262 | +0.00024 | 4/7 | .298 |
| B1. sw133b kept, pitch sign from inside documented wear | 1,262 | **+0.00015** | 4/7 | .298 |
| B2. As B, 12.5 Hz files indexed at 10 Hz | 1,262 | +0.00015 | 4/7 | .210 |
| C. As B1, held points inside documented wear | 1,245 | +0.00016 | 4/7 | – |
| D. As C, development inside documented wear, refit | 1,245 | +0.00017 | 4/7 | – |
| E. Without sw133b, both splits inside documented wear, refit | 1,042 | −0.00010 | 3/7 | – |

Every run with p reads not held by the plan's rule (p > .20). Without 2016-05-12, B and B1 give −0.00011 (3/6).
