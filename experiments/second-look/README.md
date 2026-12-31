# A second fit for rejected peaks

31 December 2026 · @Serouce with OpenAI Codex

[Argument and limits](../../theories/current/second-look.md) ·
[Savannah plan](plan.md) · [locked revision](https://github.com/Serouce/whales2human/blob/2ba6e373f70f57477df857b5a83d70794b331b82/experiments/second-look/plan.md) ·
[implementation](https://github.com/Serouce/whales2human/tree/198f2f0ad79d43e106638c3c2d3eb7b2d517486a/experiments/second-look) ·
[results before adding a veto](https://github.com/Serouce/whales2human/tree/ca1e0f32c88fbf96e610ca2be105becfbcfbaf90/experiments/second-look) ·
[Blake follow-up plan](veto-plan.md) · [locked revision](https://github.com/Serouce/whales2human/blob/c242b86fcd2f373fc1f9afd0db674f1e943557fd/experiments/second-look/veto-plan.md) ·
[implementation](https://github.com/Serouce/whales2human/tree/e90cf57104c3804fd30398556e4fbff685567dcd/experiments/second-look)

## Use the detector

[center.py](center.py) leaves all existing studies alone. From a
Python session with this directory on the import path, for a complete
four-channel float32 recording at 16 kHz, in channel order from the
archive and with a matching row from [recorders.csv](../whale-minutes/recorders.csv),

```python
from center import detect, links
ordinary, candidates = detect(wave, links.calibration(row), strict=True)
seconds = candidates.t / 16000
```

The two sets are separate. Each has local sample times `t`, directions
`u` and [lander](../adeon/lander.py) rows. Keep the provenance of
any extra marks. Omitting `strict=True` tests only the two earlier beats.
The dated experiments used 180 s inputs starting at sample zero.
Segmentation affects noise estimates and the presence of neighbours.
This is offline. Neither mode needs a witness, test-site times or edits
to the existing detector.

The first pass uses [#4624](../across-the-gap/links.py) kernels.
The second passes the same power to the same fitting code and
prepends 24 zeros to the filtered signal, shifting only the fit
relative to each rejected peak. It uses a private function namespace
so other analyses never see changed kernels. The strict version
checks neighbours symmetrically in the complete first guarded set.

## Quick check from the deposited counts

Python and NumPy from the repository root, assertions enabled.
Both score scripts read their local tables by default.

```sh
python -I experiments/second-look/score.py
python -I experiments/second-look/score.py --days
python -I experiments/second-look/strict_score.py
```

Expect **held** on both specified engineering comparisons. The first
prints 3,466 ordinary, 3,927 with all refits, 3,663 guarded. The second
prints 1,796 ordinary, 1,879 guarded, 1,849 strict. Net gains are
194/4,427 and 52/2,337. No added guarded or strict flags on their
respective constructed negatives. Keep the two tests separate.

* [files.csv](files.csv) and [dates.csv](dates.csv) count all ordinary
  marks and extra marks only in each added column on untouched audio.
  They also give selected site counts, including zero. [by-day.csv](by-day.csv)
  is the second command's output. For the follow-up one file is one date.
* [trials.csv](trials.csv) and [veto.csv](veto.csv) have one row per
  selected sample. Keep leading zeros. The first digit in each condition
  scores time alone, the second time with direction. Zero means no match,
  1 an ordinary match, 2 only the more permissive addition, 3 an addition
  accepted by both. Prefer 1, then 3, then 2 in a tie. In Savannah the
  two additions are all refits and guarded. In the follow-up they are
  guarded and strict. Compare codes 1 and {1,3} for each primary test.
* [near.csv](near.csv) gives distances in samples to the nearest
  ordinary mark, the nearest ordinary within 6° and the nearest other
  guarded addition, blank if none. This descriptive check came after
  Savannah scoring. [blake.csv](blake.csv) describes the old searches
  at the transferred centre and at the probe peak. Interpret peak
  matches only on hits. The final two columns are retrospective.

## Waveform replay

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire and JASCO Applied Sciences (2020), Jennifer
Miksis-Olds and the ADEON team, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90).
Follow [NOAA NCEI access and citation terms](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3AADEON_Raw_Data).
Thanks to @lemonleks for the inventories and geometry, @abarsegov
for the lander, and the earlier work in [#4490](../past-noise/detector.py),
[#4624](../across-the-gap/links.py), [#5142](../neither-day/plan.md)
and [#5213](../both-edges/plan.md). No new manual annotation.
[Input pins](inputs.sha256) and [additional pins](veto.sha256)
include the parent manifests. Check the first 42 bytes of each FLAC
and decoded interleaved signed little-endian int32 cut before scoring.
The receipts cover the requested audio, not every byte of the object.

Tested with Python 3.12.10, NumPy 2.5.3, SciPy 1.18.1 and libsndfile
1.2.2 on a little-endian host. Set `SNDFILE_LIB` to the installed
library if needed. Use one thread per BLAS worker. Use a fresh
directory outside Git for outputs. The first runs need access to the
public NOAA archive for FLAC ranges, or the existing parent caches.
Allow several GB. Replace 3 with 1 for a single worker. The optional
third argument of run.py and veto.py is an existing external cache
containing the corresponding clips subdirectory.

```sh
python -I experiments/second-look/test.py
python -I experiments/second-look/run.py ../second-out 3
python -I experiments/second-look/near.py ../second-out ../second-out 3
python -I experiments/second-look/veto.py ../second-out 3
python -I experiments/second-look/verify.py ../second-out ../second-out
python -I experiments/second-look/verify.py ../second-out ../second-out --veto
python -I experiments/second-look/strict_score.py ../second-out
```

For the development-only check point the second path below at
[the pinned #5229 study](https://github.com/Serouce/whales2human/tree/3ecf0e36a69df6792d4a425148b47d6f3e1c47a3/experiments/unmarked-blake) inside a separate
checkout of its repository at `3ecf0e36a69df6792d4a425148b47d6f3e1c47a3`.
The public fork branch was `research/unmarked-blake`. Existing cuts
can be reused by passing the #5229 cache after that path, and the
output directory last. With no cache the command obtains the ranges.

```sh
python -I experiments/second-look/blake.py ../parent/experiments/unmarked-blake ../second-out
python -I experiments/second-look/score.py ../second-out
```

Compare generated CSVs with the deposited ones ignoring CRLF.
[verify.py](verify.py) independently shifts the entire filtered
waveform, refits *all* peaks, reconstructs the edits and checks
the output codes. It shares the decoder, array solver and calibration.
The 12 Savannah files include the first per unit and every negative
flag or guarded extra sham time (385 sites × 4). The first cut per
unit on later testing adds 58 sites × 5. The main run also checks
every untouched baseline time and direction against the old detector.
No external analyst reviewed the results here.
