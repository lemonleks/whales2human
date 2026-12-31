# Can the five spectra predict where another role begins?

T-951 · [#951](https://github.com/DenisSergeevitch/whales2human/pull/951)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/161b5eb3c80029039d96fc4fc7d6a3aa911b48ab)
· [Replay](../../experiments/README.md#spectra-and-gap-pairs)

**Retire both forecasts.** Two of [thirteen comparisons](https://github.com/weals-theater/whales2human/tree/72c6b1e4289088a3ed55e4b7896667e87ff63cd8/experiments/rhythm-tests/spectrum)
merited further testing. A strong final spectral peak appeared to
predict closer matching of the first two pauses of B to some pair of
pauses in A. This cue increased error when added to a model including
squared distances and earlier activity. A second cue predicted the
direction of change slightly better than that model but lost to a
constant. Both failures held after each single-date omission.

## What a pair of pauses measures

At the end of a five-click wearer call A, take its four gaps in
sequence. Consecutive pairs give three points X, Y, Z in a plane.
P and B are the first two gaps in each of two calls credited to
the same local nonwearer slot. P provides history and B is marked
immediately after A. Condition on the specified slot occurring next.
The forecast concerns pairs of interclick gaps in the annotation.
Local numbers may be reassigned. We cannot infer an individual
listener, reception or an independently responding caller.

- **Nearest.** Outcome is minus the shortest Euclidean distance
  from B to X, Y or Z, divided by the duration of A. Expect a larger
  value as the peak spectral mass of A's fifth click rises relative
  to the average of the first four.
- **Bearing.** Outcome is the cosine between B−P and X−P, zero for
  either zero vector. Expect a larger value as the absolute change
  in spectral roughness from clicks 1 to 2 exceeds that from 4 to 5.
  Roughness is the sum of absolute differences between adjacent
  frequency-bin masses. This angle describes the direction of timing change.

Take the [T-946](https://github.com/DenisSergeevitch/whales2human/pull/946)
label selection from Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) and Beguš et al.
[S58B](../../SOURCES.md#s58b-spectral-labels). Match A's wearer name,
credit and coda number and require duration agreement within 1 ms,
all five automatic labels, and no other same-date tag with a competing
wearer credit within 2 ms on all gaps. Require three or more marks,
positive gaps and unique starts within the recording. Use B starting
50 ms to 10 s after A ends and the latest eligible P ending 50 ms
to 60 s before A starts. Retain A with one complete set of five
[Beguš and Sprouse S182C](../../SOURCES.md#s182c-click-spectra)
spectra. Normalize 34 bins in [2,10) kHz to sum to one per click.

For role 2 all 199 eligible triples had spectra. Roles 3 and 4
added 13 and 8. Dropping singleton dates left 198 and 219 triples
respectively in original and pooled tests, both on 16 tags and
11 dates. These panels used 506 and 564 distinct S19A rows.
For disjoint tests keep the earliest A by date, tag, start and
line without sharing any P,A,B row. Applying the singleton filter
next left 134 and 151 cases on 15 tags and 10 dates.
None of this creates new recording dates.

## What survives a stronger comparison?

Reproduce the screen using 21 timing, activity and label predictors,
five spectral summaries, all six distances among P,X,Y,Z divided by
A's duration and the target substituting P for B. Use ridge 10 with
free intercept and training standardization. Score absolute errors,
averaging within date then equally across held-out dates. For the
screen the displaced control rolls the test cue by half the date's
cases, rounding down, in tag, A start and line order. Neither cue
holds its initial gain against history after omitting its best day.
For nearest the gain changes from +.000627 to −.000311 on omitting
16 April 2014. For bearing it changes from +.002968 to −.000288
on omitting 24 April 2014.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the bearing loses
with all dates already (−.00005), and more without 24 April 2014
(−.0044). With the joined codas cut apart too it is −.0033 and −.0077.
The page keeps its answer.

For the planned challenge add the six squared distances and
T-946's slot indicator, log slot and log count of other slots plus
one. Project nearest predictions to at most zero and cosines to
[−1,1]. Displace the cue by substituting every other same-day
value in turn. Separately shift the five spectra within each A
by each nonzero cyclic offset. Refit using that alignment in all
cases, keeping original history. Average the four losses. This
tests position specificity. Exchanging click positions need not
preserve the data distribution.

| Forecast | Cases | History | Plus cue | Median | Displaced | Cyclic |
|---|---:|---:|---:|---:|---:|---:|
| Nearest screen | 198 | .046861 | .046234 | .052819 | .047291 | .047038 |
| Nearest original | 198 | .047670 | .049194 | .052819 | .048587 | .048319 |
| Nearest disjoint | 134 | .029986 | .030571 | .054308 | .030110 | .030665 |
| Nearest pooled | 219 | .046393 | .047150 | .051076 | .046709 | .047303 |
| Nearest pooled disjoint | 151 | .032136 | .032366 | .051917 | .032167 | .032986 |
| Bearing screen | 198 | .699039 | .696071 | .646538 | .688949 | .708054 |
| Bearing original | 198 | .720359 | .716184 | .646538 | .715090 | .728878 |
| Bearing disjoint | 134 | .702353 | .699285 | .663725 | .694365 | .712414 |
| Bearing pooled | 219 | .684013 | .680219 | .638066 | .678824 | .692382 |
| Bearing pooled disjoint | 151 | .667650 | .665252 | .659113 | .659240 | .680546 |

The cyclic column for the screen is a new diagnostic using the
original features. The other four screen losses reproduce the
previous run. All panels had at least 30 cases, five varying
dates and eight nonmodal values. Mean slopes for the original
challenges were +.002993 and +.045409. Failure against a single
control in either full challenge sufficed to retire a forecast.

## Which days mattered?

Gain is control loss minus augmented loss. Resample the scored
dates 9,999 times, seed 43946. Omit each scored date in turn.

| Panel and rival | Wins | Gain | Central 95% range | Omission range |
|---|---:|---:|---:|---:|
| Nearest original, history | 4/11 | −.001524 | −.004324 to .000117 | −.001782 to −.000211 |
| Nearest original, cyclic | 4/11 | −.000875 | −.002555 to .000278 | −.001119 to −.000151 |
| Nearest pooled, history | 2/11 | −.000757 | −.001912 to −.000085 | −.000856 to −.000217 |
| Bearing original, history | 6/11 | .004174 | −.007128 to .015475 | .001337 to .008028 |
| Bearing original, median | 2/11 | −.069646 | −.172738 to .043500 | −.107462 to −.034786 |
| Bearing pooled, median | 2/11 | −.042153 | −.140348 to .076676 | −.084061 to −.015256 |

On S19A lines 1843/1845/1846, 26 March 2015, nearest observed
−.015183. Original challenge error rose from .068327 to .103197.
On 3015/3016/3017, 10 April 2015, bearing observed .944028. The
error rose .096185 to .286350, against .263925 with the median.
The replay prints all date losses, comparisons and worst misses.
An independent reconstruction from B, scalar spectra, complex
coordinates and QR in raw units checks 530 mean losses using
shared source reading and baseline history. The date intervals
condition on fitted models, and do not account for selecting
questions. More informative evidence would require independent
encounters with assigned callers, earlier timing and a rule
specified before those spectra were examined.
