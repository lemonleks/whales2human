# Can we see both whales before a surface departure?

[T-4413](https://github.com/DenisSergeevitch/whales2human/pull/4413) · [#5567](https://github.com/DenisSergeevitch/whales2human/pull/5567) · @Billibonk with OpenAI Codex · 1 January 2027 · exploratory audit

[Question and limits](../../theories/failed/who-goes-down.md#can-we-add-the-callers-movement) · [Plan and order of work](plan.md) · [Expected output](result.txt)

Of 21 entries assigned to another whale in the published comparison, **one**
links to a row credited to a second tag wearer. That entry has the receiver
already below the surface band. **None of the nine surface entries** has
such a link. The comparison uses the parent's counts. We never score a
subsequent dive.

## Why two dates suffice to check seven

We first admit more candidates than the parent could use. Keep all explicit
links with one wearer and one other label on the same coda. On the full
archive this leaves 213 of 461 links on only four dates. Another 51 credit
both wearers, 187 credit neither, and 10 have a missing label. These are
links, not independent calls. Restrict to the seven published receiver dates
and apply the necessary preceding-list rule only to the receiver. An earlier
entry ending by the candidate end must be inside any end cut that retains
that candidate. Ignoring earlier entries ending later can only enlarge the
set. The two included entries with no role on 133b have no link at all.

| Date | Receiver entries in parent | Possible directed entries before depth | What narrows the count |
| --- | ---: | ---: | --- |
| 2 March 2015 | 3 | 0 | No directed link passes |
| 26 March 2015 | 1 | 0 | No directed link passes |
| 31 March 2015 | 8 | 1 | Explicitly included in the [parent plan](../who-turns/plan.md#data). Both tags were deeper than 22.5 m. |
| 1 April 2015 | 3 | 1 | B had yet to reach 200 m in the record. [Rule 2](../who-turns/plan.md#rules) excludes it. Both tags were deeper than 22.5 m. |
| 10 April 2015 | 2 | 0 | No directed link passes |
| 12 April 2016 | 2 | 0 | No directed link passes |
| 12 May 2016 | 2 | 0 | No directed link passes |

Even admitting the April candidate cannot supply a surface case. On both
dates both pressure traces stay below the surface band from the first marked
click through the local decision second. Wear bounds contain each call.
On 1 April the longer history and follow-up interval runs outside one wear
interval and across a clock skip on the other tag. Each comparison here is
local to a tag. We never need the erroneous wall times. Grouping consecutive
dates also puts both candidates in the same block.

## Reproduce

Use Python 3.12 and SciPy (checked with 1.16.0). Run at the repository root.
Set `T` to the unmodified S19A CSV and `D` to a folder containing the four
original MAT files under their published names. No network use during replay.

```sh
E=experiments/paired-surface
python3 -IB "$E/audit.py" "$T" "$D" > audit.out && cmp audit.out "$E/result.txt"
python3 -IB "$E/recount.py" "$T" "$D" > recount.out && cmp recount.out "$E/result.txt"
```

[audit.py](audit.py) checks the source hashes, reads the parent's day counts,
scans the prior lists and uses SciPy for pressure. [recount.py](recount.py)
uses the printed quotas, unordered line pairs and decimal time, and reads
the MATLAB v5 elements with the Python standard library. The second program
checks the four pressure files independently. Both programs were written by
Codex. This checks arithmetic on the same data. The nine-entry denominator
comes from the [published surface check](../who-turns/when.txt). Neither
reader rebuilds all control sets or requires all 23 pressure files.

## Credits and versions

- [S19A](../../SOURCES.md#s19a-retagged-deployment), Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, Dominica Sperm Whale Project. [Retagged CSV at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). Separate dataset terms unclear. Link only.
- [S06](../../SOURCES.md#s06-depth-and-posture), Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0. Use `sw15_090aprh10.mat`, `sw15_090bprh10.mat`, `sw15_091aprh10.mat`, `sw15_091bprh10.mat`. The two readers pin the file hashes. Initial pressure repairs follow [s06.py](../../tools/s06.py). No orientation fields used.
- [Merged S3092L](../../SOURCES.md#s3092l-cross-tag-links), @lemonleks's [T-3074 list](../../tools/coda-pairs.md). Wear intervals from @yesetsissenov's [T-1632](../behaviour-labels/README.md). Selection and existing observations by @sergey-nechaev, [T-4413](../who-turns/plan.md). All records reused. No new encounter, contact or release.

## What the other tag recorded

[@sergey-nechaev's review](https://github.com/DenisSergeevitch/whales2human/pull/5567#pullrequestreview-6585620944)
reported a breakdown from the parent program. We knew those counts before
reconstructing them. This is a follow-up to the original plan. It does not
change the 1/21 or 0/9. A separate local plan specified the time and wear
checks before the unmatched intervals were compared.

| Evidence for the receiver entry | All | At surface |
| --- | ---: | ---: |
| Linked row credits the second wearer | 1 | 0 |
| Both lists attribute it to another whale | 6 | 3 |
| The date has linked tags but no nearby mark on the partner list | 6 | 2 |
| No tag pair linked on that date | 8 | 4 |
| Total | 21 | 9 |

The six entries where both lists say “other” reduce to **four linked pairs
on 31 March**, two represented at the surface. Both labels could be right
if a third whale called. The labels alone cannot decide. For five of the
six entries without a nearby mark, the entire comparison interval fits
both published wear intervals without crossing the known skip under the
shift model below. This does not establish sound coverage or silence.

### Rebuild the table

Use the same files as above plus Jacobs et al. S06 v2
`sw16_133bprh13.mat` in `D`. The [reader](views.py) checks its SHA-256.
The original two programs still need only the four files listed above.

```sh
python3 -IB experiments/paired-surface/views.py "$T" "$D" > views.out
cmp views.out experiments/paired-surface/views.txt
```

1. On days 090 and 091 use both tag lists, including entries without
   direct links. Follow [rules 1–4](../who-turns/plan.md#rules). Let
   `n = floor((min(sample count, end cap * rate) − 1) / rate)`. End caps
   in seconds for 090a/b, 091a/b and 133b are 36851/32480, 31520/29540
   and 16260. Keep listed ends below n. Apply the 1800 s list gap and
   require decision second below n−1080 and a depth of at least 200 m by
   then. Sample at whole seconds with nearest-sample ties to even.
   This superset already has exactly eight and three entries respectively,
   the parent's quotas. Thus no control selection has to be guessed.
   Take both 133b entries by the parent's explicit locators. At 12.5 Hz
   use [the documented pressure repairs](../../tools/s06.py) including
   linear interpolation around 70.5–73.9 s and 8405 s. The fourth fault
   lies outside the cut. For these 13 entries count receiver depths at
   most 22.5 m at decision. Four other dates have no S19A pair in the
   crosswalk. Subtract from 21 and nine for their combined contribution.
2. Count direct links both ways. Check that the selected linked rows
   have a single reciprocal partner before collapsing double views.
   Keep the two blank labels in the original sample. Neither has a link.
3. For each of the three linked days, bound the shift from the other
   tag to this one across **all** shared codas. The low end is the
   smallest receiver start minus partner end. The high end is the
   largest receiver end minus partner start. Expand each end by 0.4 s
   (twice the 0.2 s [link allowance](../../tools/coda-pairs.md)) plus
   20 parts per million times the later local wear end. On 091 add
   another 11.23 s on each side for the 091a skip. A mark is nearby if
   any shifted partner interval intersects the interval from 360 s
   before receiver start through 360 s after decision. Touching counts.
   All directly linked entries pass that check. No unmatched entry does.
   Also require that the full comparison interval on both tags lies
   between attachment (inclusive) and detachment (exclusive) and avoids
   6432 s on 091a for every such shift when counting wear coverage.
4. This is sensitivity to the listed links, not independent clock
   calibration. A missing annotation, a mistaken match or a third animal
   can change what we infer. Codex also checked the counts locally by
   shifting the comparison interval in the opposite direction with decimal
   arithmetic and reading native samples with a separate MATLAB reader.
   These are checks on the same recordings.
