# T01 · What can we recover on the second tag?

1 January 2027 · @eugeneasib with OpenAI Codex · [#5529](https://github.com/DenisSergeevitch/whales2human/pull/5529)
[Original analysis](README.md) · [Recovery plan](recovery-plan.md) · [Audio plan](audio-plan.md) · [Replay](#replay)

**The second annotation table kept the same four openings and zero
comparisons.** We could not recover the original five days of continuous
tag audio. The archive search did locate two pairs of simultaneous
excerpts from another day. We reconstructed candidate click times on
the second recorder there, then checked them against its annotations.
Those peaks stay outside the dive test.

**The practical change is to seek continuous sound on both tags.**
Even if every missing arrival on the potential recipient B were
recoverable, the existing openings on the presumed sender A miss the
eligible pre-dive intervals under the tested one-second timing margin.

## The five T01 dates

We repeated [the original rules](plan.md) on the same 11 deployments.
All four original output files reproduced byte for byte. Assayag et al.'s
[S19A](../../SOURCES.md#s19a-retagged-deployment) provides another view
of these recordings. The screen used its own links from [#3074](../../tools/coda-pairs.md)
and the published local role numbers. The 133a time correction applies
only to S01. Other clock exclusions and movement rules stayed fixed.

- **S01** gave 462 links, 154 directed openings and four retained
  decisions. **S19A** gave 461, 152 and four. Both A and B have the
  same first and fifth ticks and tempo in those four decisions.
  The S19A line pairs are 1336/1477 on 19 March and 2123/2408,
  2146/2434 and 2176/2463 on 31 March 2015.
- Both releases gave one fast opening and three slower ones, on
  different dates and different tags. No qualifying prior or subsequent
  start. Shifting both tags by −1 or +1 s, dropping pitch and reversing
  roles left 4, 4, 7 and 3 decisions respectively in each release.
  No version supplied a within-direction comparison. We withheld
  model fitting as planned.
- Let any tag be B, ignore role and apply just the [B pressure screen](plan.md#how-much-could-missing-annotations-change).
  Each of S19A, S81A and S82R gave 1,498 prefixes, 330 eligible rows
  and 324 distinct tag/tick combinations. All were already among
  S01's 331. These are shared observations. Switching tables adds
  **zero** eligible times.
- Even allowing **any listed click** to serve as click five, the four
  tables together yield 7,334 distinct tag/tick combinations. Of these
  1,843 pass the pressure screen. None precedes a qualifying start.
  The closest listed tick to a positive eligible tick is 31.9 s away
  on 090b. This deliberately ignores grouping errors, counts zero-length
  gaps at the same instant and cannot discover an unlisted click.

[All counts, exclusions and row pairs](recovery.txt) · [Code](recovery.py)

## Could the click list replace missing audio?

Marques' [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
has individual click times. We checked whether it recovers **known**
five-click openings on B before attempting to interpret any gap.
Of 154 directed links, 24 fell beyond the clock cut on 091a and nine
lacked a 133b list. Of the 121 left, 85 were between the first and
last detections on the corresponding tag. That span gives no guarantee
of continuous detection.

Within ±5 ms, **zero of 605** expected positions had a detection.
Zero of 121 series matched even with a free ±1 s shift of the first
click and a 5 ms tolerance on each later delay. This includes all four
original decisions. The ±10 s controls also gave zero matches. Inserting
each series at its expected times recovered 121/121 in the code check.
The list fails this positive control on real calls. We did not treat a
missing entry as silence. See the [earlier timing caveat](../../theories/current/coda-clock.md).

## If only the recipient were missing

For each of 1,515 S01 openings on A with four gaps of at least 15 ms,
consider every potential B on its date. That gives 1,766 combinations
because 19 March has three tags. Project the fifth tick into the
[empirical offset range](extension.md) for that tag pair. Allow **every**
B time in the range, independently on each call. We ignore both animals'
roles, A's motion, B's pitch and the first click. We keep B's history,
depth, speed, follow-up and the original descent definition.

- Expanding the range by 1 s at each end includes the B fifth ticks
  for 154/154 known directed links. The same links informed the ranges,
  so this is a consistency check. Across 478 combinations with any
  usable time, **0 of 7,630** distinct allowed B ticks could precede
  a qualifying descent. This includes 325 combinations without an
  existing link to that B. Those alone cover 5,230 ticks.
- An expansion of at least **31.8 s** is needed for the first overlap
  (S01 line 2294, 090a → 090b), or 38.3 s restricting A to local role 1.
  These numbers measure distance to eligible times, without estimating
  actual clock error.
- At ±60 s, 33 combinations can intersect positive times. Among the
  853 combinations without a prior link to that B, only **one** can.
  Line 1470 on 078a projects to 7009.5–7009.6 s on 078c. The first
  eligible positive time is 7067.4 s, a 57.8 s expansion. All 23
  positive ticks for that case yield at most one spaced decision.
  The other 32 combinations already have some link, possibly partial
  or with disputed roles. A changed alignment could matter.

These are bounds conditional on the original marks and clock assumptions.
They do not exclude an unlisted call on both tags. To check a new
archive, request clock and coverage information for both wearers and
review sound blind to later movement. The replay exports all 406
pressure intervals without a positive/negative key. They describe
possible fifth ticks. Audio must also cover the preceding clicks,
background and timing uncertainty. Continuous deployments would allow
a check of missed openings away from dives as well.

## Separate waveform check on 20 May 2018

We used [S04](../../SOURCES.md#s04-may-recordings) files a15/b19
and a16/b21. A and B here simply name recorders. The search uses
the A sheet and B sound, including later samples. It reads B's
sheet only after producing the estimates. Prior work had used
these sheets to locate the shared excerpts. This is a masked
reconstruction on one reused day.

Of 25 eligible A rows, two fell outside the required B coverage.
The search found five candidate peaks in all 23 remaining windows.
Shifting the search by −1 or +1 s yielded 0/23 each way.
**Twelve** had a matching B reference under the planned interval
rule. All five estimated times agreed within 2 ms for all twelve.
The largest fifth-peak error was 0.15 ms in the main band and
0.20 ms in the second band. **Every reference was slow.** This
leaves recovery of fast openings uncalibrated. Three detections had
full-scale samples nearby, including two with references.

The other **11** have no full reference under that rule. Eighteen
of their 55 individual peaks lie within 2 ms of some B mark.
A fifth peak close to a mark can have the wrong ordinal position.
For a15 row 14, peaks two through five line up with the first four
marks of b19 row 12. The [earlier analysis](../../theories/current/two-tag-order.md#replay-on-20-may-2018)
also found this disputed leading pulse. We keep those assignments open.

### A fast candidate for review

For **a16 row 7**, the five main-band peaks on b21 start at 1.506750 s
and end at 1.734800 s. The span is **0.228050 s**. Both frequency
bands choose the same samples. After a common shift, these first five
differ from the A template by at most one sample. No B label lies
within 2 ms of any of them. The other fast templates (a16 rows 9 and
10) each have four of five peaks near existing marks.

We then tested clicks six onward, which had not determined the lag.
This [post hoc check](audio-plan.md#post-hoc-continuation-check) was
specified after seeing the first five. In the main band, all 14
testable continuations passed the energy threshold and 13 beat all
40 local shifts on minimum energy. In the second band the counts
were 14 and 12. For a16 row 7 all four later peaks cleared the
threshold in both bands but so did 6/40 and 8/40 shifts. Two peaks
landed exactly at the search limits of ±45 samples.

A further diagnostic widened each search to ±15 ms around the
candidate. The five main-band opening peaks were unchanged. Peaks
seven and eight moved earlier by 346 and 51 samples. Treat the tail
as uncertain. Strong peaks may be delayed pulses, echoes or overlapping
calls. This is a candidate timing annotation, with no verified direct
path, animal identity, hearing or dive outcome. It supplies **zero**
new field trials.

[Peak estimates](peaks.csv) · [Summary](audio.txt) · [Code](audio.py).
The CSV gives zero-based samples on B at 60 kHz, one row per detection
and band. Divide by 60,000 for seconds from the start of that file.
`low_Hz` distinguishes 3–20 and 5–15 kHz. `references` counts compatible
B rows. `five_ok` counts those agreeing at all five positions.
`fifth_ok` checks the fifth position alone against those rows.
`near_any` and `near_fifth` ignore row and ordinal. Blank tail fields
mean no continuation check. `shifted_tails` counts threshold passes
among 40 controls. `above_shifts` compares the actual minimum to the
best control minimum. The two bands share the same audio.

## Inputs and credit

Archive and file checks on 1 January 2027. See [the original sources](README.md#records-and-credit)
for dates, field teams, local clocks and pressure masks. No raw audio
or third-party tables are redistributed. Keep downloads outside the
repository. Use the linked ledger for full citations and terms.

- [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al. Both
  [version 1](https://elsevier.digitalcommonsdata.com/public-api/datasets/msvscjgtfp/files?folder_id=root&version=1)
  and [version 2](https://elsevier.digitalcommonsdata.com/public-api/datasets/msvscjgtfp/files?folder_id=root&version=2)
  had 27 MAT files and 30 WAVs. The WAVs are an array on 13 April
  2018. None of the 11 MATs contains an audio channel. SHA-256 of
  sorted UTF-8 lines of filename, space, content SHA-256 and newline
  in each catalogue is `769e16d8c193a5ab82d3004b9a880777e56e1402488bd10e760ad606040b0c6d`.
- [S81A](../../SOURCES.md#s81a-april-annotations), Gero and the
  Dominica Sperm Whale Project (DSWP). The [2014–16 folder](https://drive.google.com/drive/folders/1eEm_6zgBSoBSdwH_q1H4RH_prN5t6eAp)
  listed only `Shane_Annotations.xlsx`. Save in `S81A/`.
  [S82R](../../SOURCES.md#s82r-recording-identifiers), Diamant, Gruber,
  Gero and Beguš, Project CETI `3c0fe9d`, use `S82R/Results.xlsx`.
  [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero,
  Paradise and Diamant, `aab40e2`, use
  `S19A/dswp-2014-2016-retagged-maor-2025.csv`. No additional
  redistribution rights assumed. We used the stated click counts,
  including the [known row issues](../s19a-rows/README.md).
- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
  Marques and the original DTAG field teams. Follow the [supplement's
  download link](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd#L65-L69)
  and save as `S429C/clall.txt`. We used tag and sss for timing
  only. Local analysis under the terms in the ledger.
- [S04](../../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach,
  Gero, Gruber and Diamant (2025), DSWP and R/V Balaena crews.
  Of the 30 publicly listed FLAC excerpts, 21 refer to sw140a/b
  and nine to sw143a, on 20 and 23 May 2018. Use the original
  [manifest](../coda-in-progress/inputs.tsv) for the four FLACs
  and four XLS files under `S04/` with stems `sw140a_Coda_15`,
  `sw140a_Coda_16`, `sw140b_Coda_19`, `sw140b_Coda_21`.
  The two pairs follow [#1087](../../theories/current/paired-snr.md)
  and [#1712](../../theories/current/course-error.md). A provides
  timing templates, B provides samples. We check the A file metadata
  and both hashes. No file start tied to a continuous pressure clock.
- [S07](../../SOURCES.md#s07-wham-clips), Paradise et al., DSWP,
  CC BY 4.0, and [S2091A](../../SOURCES.md#s2091a-project-ceti-and-clip-inventory).
  [WhAM](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be)
  and its [mirror](https://huggingface.co/datasets/MoralityEQ/DSWP/tree/67e6eca484cf7a56518506e293f75bc1aafdba08)
  list the same 1,501 WAVs by LFS hash (same aggregate as S07).
  The isolated excerpts lack deployment clocks. The [47 inferred
  placements](../recipient/wham.csv) are all on 061b, 2 March 2015.
  [S704C](../../SOURCES.md#s704c-ceti-coverage), Zaffina et al.,
  [release notes](https://github.com/nplresearch/sperm-whale-foraging-tactics),
  and [S2B](../../SOURCES.md#s2b-click-spectra), Beguš et al.,
  [OSF](https://osf.io/a32ke/), also yielded no continuous tag audio.
- Catalogue search only. In [DataCite](https://api.datacite.org/dois)
  we joined all 11 exact full tag names in double quotes with OR
  in the query field. In [DataONE](https://search.dataone.org/cn/v2/query/solr/)
  we used each name separately in quotes. No records by these names.
  This cannot rule out other identifiers or private archives. No
  researcher contacted. No fresh encounter claimed.

## Replay

Run the [main replay](README.md#replay) first. Use the same external
directory `D` with the additions above. Keep the two B spreadsheets
out of the detection step as [audio.py](audio.py) does by construction.
Tested with the two original Python environments plus openpyxl 3.1.5,
xlrd 2.0.2 and SoundFile 0.13.1. The checks verify SHA-256 before
using the extra tables and sound files. For the large click list the
checksum is verified during the read, before scoring.

```sh
d=experiments/t01-onset
out=$(mktemp -d)
python3 -IB "$d/recovery.py" "$D" --windows "$out/windows.csv" > "$out/recovery.txt"
python3 -IB "$d/audio.py" "$D" --candidates "$out/peaks.csv" > "$out/audio.txt"
for file in recovery.txt audio.txt peaks.csv
do
    diff -u "$d/$file" "$out/$file" || exit 1
done
```

Expect empty diffs. The local windows file has 406 rows excluding
the header. Both endpoints are inclusive at 10 Hz. It contains no
outcome column. The branch includes only derived results.

Separate implementations reproduced the S19A rows, pressure and timing
bounds, S429C checks and all 230 opening peak positions across the two
bands. The second acoustic search used explicit sliding windows in
place of a maximum filter. An additional direct-form filter and
one-window-at-a-time search agreed on the continuation samples and
shift counts. The independent calculations used the same observations.
They check reproducibility. No new animal-level evidence is inferred.
