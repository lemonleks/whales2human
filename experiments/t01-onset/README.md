# T01 · Can the paired records test a new dive after click five?

1 January 2027 · @eugeneasib with OpenAI Codex · [#5529](https://github.com/DenisSergeevitch/whales2human/pull/5529)
[Question guide](../../theories/current/dive-intention.md) · [Plan before scoring](plan.md) · [Post hoc checks](extension.md) · [Replay](#replay)

**Four openings survived. The only fast one came from a different day
and a different pair of tags than all three slower ones.** There is no
within-pair comparison. Whether a fast opening helps predict another
whale's dive remains open.

The useful distinction for data recovery is **which tag is missing the
mark**. Even giving every plausible five-click opening on the potential
recipient's tag a possible caller, zero of 331 distinct eligible times
led to a qualifying descent. Recovering calls only on the caller's tag
cannot change that result while those recipient times stay fixed. This
was a follow-up analysis on the same recordings.

**[Recipient audio follow-up](recovery.md).** Replaying S19A kept the
same four decisions. With A fixed, even an arbitrary B arrival in the
observed offset range widened by 1 s cannot supply a qualifying start.
Check both streams. The [candidate peaks](peaks.csv) are from a different
date without paired movement coverage. They do not enter this score.

**[Independent detections on both tags](both.md).** The two May pairs
yielded 23 disjoint five-peak matches. Only two of 12 reference
openings matched as consecutive peaks. Neither excerpt pair could
be placed on the depth clock. For the original dates the updated
[motion limit](both.md#how-much-could-two-new-annotations-buy)
is 168 possible comparisons under generous assumptions, 117 without
19 March. There are still zero observed comparisons.

**[Complete-record search](bundle.md).** We checked all 27 S06
movement files. The closest new alignment is 2 March 2015. Of 140
prefixes supported by audio on 061b, 84 project onto motion histories
on both tags. No 061c waveform was available to check the arrival.
The original results reproduced. No additional date qualified.

## What was being predicted?

At the fifth click on tag B, does the first-to-fifth interval on A
(under 0.500 s versus longer or equal) improve a forecast based on both
animals' recent motion and calling history? The strongest alternative is
shared preparation for a dive. In [#14](../../theories/current/paired-descent.md)
all 28 later movements were already underway before the clicks.

Here B must still be shallow and pass the speed and pitch checks at
clicks one and five. Over the next 60 s we look for the start of ten
consecutive positive one-second depth increments gaining at least 5 m
in total. B must reach 30 m within 120 s of that start. This requires
180 s of follow-up. Start means the beginning of a qualifying interval
on the filtered 10 Hz grid. It cannot date an animal's decision.
A one-second increment can straddle the physical onset.

We fixed the [rules and decision to withhold](plan.md#outcome-and-forecast)
in [the first commit](https://github.com/eugeneasib/whales2human/commit/bb65a48b87d634da682e1fb95830601715f1b31c).
This is an exploratory replay. Earlier results and the planning
calculation were known. All five dates have already been studied.
There was no independent test split.

## Where the comparison disappears

The [dialogues and tag records](#records-and-credit) give 3,840 rows
and 462 candidate links across tags. A link connects two annotations
of a possible common sound. A comparison needs **two** openings of
different tempos with the same provisional caller A and recipient B.

1. The first failing check removed 15 shared or partial links, 6 short
   openings, 3 with a gap under 15 ms, 220 without the required local
   role combination, 43 with differing gaps and 21 with competing marks.
   That left **154 directed links**.
2. Before motion or spacing, only 31 March 2015 had both tempos in
   either direction. On 090a → 090b there were 15 fast and 44 slow,
   on 090b → 090a there were 9 and 4. Even arbitrary matching gives
   at most 15 + 4 comparisons on that one day. The earlier
   [#5120 timing limit](../descent-dates/links.md) used different
   links and timing constraints. Our looser count omits those constraints.
3. On the main screen, 69 links lacked usable history, 4 lacked
   follow-up, 60 failed depth, 2 speed and 9 pitch. The 180 s spacing
   rule on B removed 6 more. [Full counts and rows](score.txt).

The fast opening was 078a → 078c on 19 March 2015 (S01 lines 1350 and
1501, header counted). The slower ones were 090a → 090b on 31 March
(2157/2442, 2180/2468 and 2210/2498). There were no qualifying starts
after these four openings and no completed events in their preceding
60 s. Dropping either date removes a whole tempo class.

Moving both clocks by −1 or +1 s kept four openings each time, changing
one slow example each way. Omitting pitch kept seven. Reversing roles
kept three. Every version gave zero comparable pairs and zero starts.
The shifts test sensitivity only. Clock uncertainty could be larger.

The plan required comparable directions on at least three dates and
starts on at least two. Both counts were zero. We stopped before the
two model fits, Brier loss comparison, tempo shifts and refits by date.
There is no estimated gain, confidence interval or p-value for T01 here.
Pooling the two dates would confound tempo with the animals and day.

## The pressure prediction failed

We predicted that the depth records alone would allow **fewer than
154 pairs** even with perfect recovery. The calculated upper bound
was **218**. We withdraw that proposed obstacle. The bound grants a call
at any eligible tenth of a second, ignores A, pitch and click one,
and allows each tag to be B. It keeps B's depth, speed, history,
follow-up and spacing rules. This cannot tell us how many calls occurred.

Of 680,889 allowed ticks, 41,263 preceded qualifying starts. These
overlap heavily. On each tag we packed decisions at least 180 s apart
and rounded half the maximum down. The sum came from 440 decisions.
For tags 119, 078, 090, 091 and 133 the pair limits were 35, 67, 56,
19 and 41. Removing 19 March (078) leaves **151**. Removing the speed
check gives 222 overall and 154 without that date. At most 68 pairs
could have differing outcomes under the primary relaxation. This
separate bound uses the maximum number of positive decisions per tag.
The maxima need not be jointly attainable.

Why 154? In the [planning scenario](plan.md#what-could-this-study-detect),
independent fast and slow outcomes have rates 20% and 10% against a
specified 15% and 15%. At 5% size the optimal randomized test using
just those two counts has power 34.82% at 40 pairs, 79.87% at 153 and
80.09% at 154. The one-sided exact paired test reaches 75.52% at 154.
[Enumeration](power.txt) includes smaller effects, null checks and
the hypothetical ceilings. The threshold is specific to these simple
hypotheses. Its numerical match to the 154 directed links is coincidental.
It gives no required number of field days or power for the proposed
forecast. With zero pairs the test is undefined.

## Which missing marks could matter?

After seeing 218 we [specified two additional checks](https://github.com/eugeneasib/whales2human/commit/e068f4c0ffc56d5d7b3122ead2c4534b773815c9)
before computing them. Both are post hoc. [Rules](extension.md) ·
[Results by tag](checks.txt).

- **Keep the times on B.** Accept any local role and any A. Among 1,515
  listed prefixes with the first four gaps each at least 15 ms, 56 fast
  and 281 slow rows passed B's pressure screen. Several fell on the same
  grid tick on the same tag. The 331 distinct tag/tick combinations
  contained **zero** positives, even before spacing. Spacing permits
  at most 28 decisions. Taking the smallest of the fast maximum, slow
  maximum and half the combined maximum rounded down per tag gives at
  most **nine comparisons**. Any stricter assignment with these fixed B
  marks is a subset. Timing corrections, changed prefixes or newly
  found arrivals on B could change this result. The 331 times are
  dependent and cannot be treated as 331 independent trials.
- **Allow missing marks on both tags.** Require only that A could have
  a valid pressure history somewhere in the observed range of relative
  offsets expanded by 1 s on each side. The bound becomes 177 pairs,
  at most 52 with different outcomes. Expanding by 60 s gives 179 and
  52. This deliberately permits a different offset on every call.
  Neither range establishes clock alignment or simultaneous exposure.

**Next test, updated after the [follow-up](recovery.md).** Check continuous audio on both tags for missed arrivals, with
annotators blind to subsequent movement and matched coverage away from
dives. For confirmation, use the [#147 inventory](../../theories/current/paired-data.md)
on independent paired dates. Verify both wearers, source and direct
arrival, bounded clock error, both tempos for the same direction and
enough pre-call motion and follow-up. Group repeat animals and shared
recordings before splitting. Calibrate the full forecast and its
controls before releasing outcomes. A common dive can still explain
a forecast gain. No inference here about hearing, intent or meaning.

## Records and credit

- [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma, Gero, Payne,
  Gruber, Rus, Torralba and Andreas (2024). Gero and the Dominica Sperm
  Whale Project collected and originally annotated the records.
  [Project CETI dialogues CSV](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)
  at `7228c8e`. Separate data reuse terms unclear. Link only.
- [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs, Gero, Malinka,
  Tønnesen, Beedholm, DeRuiter and Madsen (2024).
  [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0.
  Recomputed from depth, pitch and sampling rate on 11 tags. The two
  sources cover the same encounters. We used 2014-04-29 (119ab),
  2015-03-19 (078abc), 2015-03-31 (090ab), 2015-04-01 (091ab)
  and 2016-05-12 (133ab). The first three overlap the earlier paired
  test. No second count from reannotations.
- [#3074](../../tools/coda-pairs.md) by @lemonleks supplies candidate
  links. The local role 1 on A and role above 1 on B are proxies.
  Competing clicks, echoes, wrong assignments or travel time may
  mislead. The links use retrospective marks and would need independent
  validation for a live forecast. We used [T-1632 wear estimates](../behaviour-labels/deployments.csv)
  with margins, [#1927 pressure faults](../pressure-faults/faults.csv)
  with padding and [clock corrections and cuts](../../tools/known-faults.md)
  on 133a, 078c and 091a. Published pitch may drift. All constants
  are in the [plan](plan.md#input-and-eligibility).
- Prior work includes @vezmenov's [F05](../listener-plan.md),
  @yes-i-like-pina-coladas' [#14](https://github.com/DenisSergeevitch/whales2human/pull/14),
  @ormeilu's [#147](../../theories/current/paired-data.md) and
  @Billibonk's [#5120](../descent-dates/README.md).

### Search for independent records on 1 January 2027

No qualifying independent collection was verified in the material
checked. We consulted the [project request register](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and [paired data review](https://github.com/DenisSergeevitch/whales2human/pull/1476).
No requests were sent and no fresh outcomes were opened.

- [Vogt et al., S147C](../../SOURCES.md#s147c-logger) show paired
  loggers in Fig. 9A. We could not verify accessible paired streams
  with independently attributed codas and timing bounds.
- [Engelhaupt et al., S300E](../../SOURCES.md#s300e-virginia-pair)
  report a Virginia pair on 7 May 2025. The duration discrepancy
  and uncalibrated depth prevent using the report as a paired series.
  [S300C](../../SOURCES.md#s300c-which-tags-overlapped) and
  [WHOI profile metadata, S4289W](../../SOURCES.md#s4289w-woods-hole-profile-metadata)
  identify possible overlap on 11 September 2002 and 14 June 2003.
  We could not establish paired coda arrivals there.
- [S3530A](../../SOURCES.md#s3530a-project-ceti-inventory). The 26
  public Project CETI default trees still matched [@loglapa's snapshot](../paired-echoing-archive.md#snapshot)
  (2,145 file entries, no truncated tree). To repeat, list public
  repositories of Project-CETI and request each default branch's
  recursive Git tree. Sort by short repository name, join name, one
  space, tree SHA and newline per repository, then hash as UTF-8.
  SHA-256 `a6cc66ebc4d3770f1173e6a972e31a3c9ae3183c6be8c5cb285885c3de568ed1`.
  Tree metadata cannot exclude data inside files, releases or other
  archives. This search is limited to the sources named here.

## Replay

From the repository root, set `D` to an external directory. Manually
save the linked CSV as `$D/S01/sperm-whale-dialogues.csv`. In `$D/S06/`
place the following files from the [v2 catalogue](https://elsevier.digitalcommonsdata.com/public-api/datasets/msvscjgtfp/files?folder_id=root&version=2).
Use one file per suffix letter. Append `prh10.mat` to `sw14_119a,b`,
`sw15_078a,b,c`, `sw15_090a,b`, `sw15_091a,b` and `sw16_133a`.
The last file is `sw16_133bprh13.mat` (12.5 Hz). See [download notes](../../SOURCES.md#s06-depth-and-posture).
The programs check the [input hashes](../inputs.sha256). No manual
label decisions are needed for the replay.

```sh
d=experiments/t01-onset
python3 -IB "$d/score.py" "$D" > score.out
python3 -IB "$d/recount.py" "$D" > recount.out
python3 -IB "$d/checks.py" "$D" > checks.out
python3 -IB "$d/power.py" 218 0 151 > power.out
for x in score recount checks power
do
    diff -u "$d/$x.txt" "$x.out" || exit 1
done
```

The three arguments are the primary ceiling, observed pairs and ceiling
after removing the largest date. Expect empty diffs. Tested on Python
3.12.16 with NumPy 2.3.5 and SciPy 1.17.0, and Python 3.13.5 with
NumPy 2.2.4 and SciPy 1.15.3.

[Recount](recount.py) reads the original inputs separately from
[score](score.py). It sorts five-sample windows, searches forward for
the next depth crossing, packs decisions backwards and projects
intervals for the offset check. It [agrees](recount.txt) on the rows,
counts, outcomes and bounds. [Checks](checks.py) recovered 4/4 planted
descents starting 30 s later versus 0/4 flat futures, preserving the
observed histories. Synthetic tests include the 60 s and 120 s limits,
ongoing motion and lost coverage. They check code behavior only.
[Power](power.py) enumerates rational probabilities before rounding.
No original recordings, annotation tables or private identifiers are
included in this contribution.
