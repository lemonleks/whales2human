# Breaking a timing tie on new recordings

[Plan](plan.md) · [File split](views.csv) · [Audio digests](audio.csv) ·
[Track offsets](tracks.csv) · [Input versions](inputs.sha256)

Use Python with assertions on. Tested on little-endian Python 3.12.10
with NumPy 2.5.3, SciPy 1.18.1 and one numerical thread.

## Recount without downloading sound

From the repository root with NumPy run

```sh
python -I experiments/tie-break/score.py
```

Expect `ocean gain failed beats smaller error failed`. The cross-site
test has 212 comparisons. Fixed delay selects the simultaneous recording
180 times, the combination 201 times and the smaller error 209 times.
The last rule also selects three impossible rivals. The lower endpoint
for the planned gain is zero. The same-buoy test is inconclusive.

### Check case 25 by hand

Take id 25 from [links.csv](links.csv) and its `ocean` row in
[pairs.csv](pairs.csv). The middle is 326,957. Predictions 326,988
and 326,997 miss by 31 and 40 samples, both within 64. Subtract
the anchor delay from the other three delays. Their largest absolute
residuals are 73 for T03B and 51 for F069. Both fail 22. Choosing
the smaller error picks F069, a different year. The right-hand
intervals are 6,084 for target T03A, 6,079 for T03B and 6,400
for F069. Only the difference of five samples passes 96. Neither
left-hand comparison passes. This is one of the 21 additional choices.

## Rebuild from sound

Use SciPy and libsndfile as well. Set `SNDFILE_LIB` to the library
path if automatic discovery fails. Use an empty directory **outside**
the checkout. The commands below use about 13 GB of network reads
and retain about 5 GB on disk. Keep the same working directory
between commands. No manual labels or choices are required.

```sh
python -I experiments/tie-break/test.py
python -I experiments/tie-break/rebuild.py ../tie-out
python -I experiments/tie-break/compare.py ../tie-out
python -I experiments/tie-break/score.py ../tie-out
python -I experiments/tie-break/verify_audio.py ../tie-out ../tie-out
```

Expect the last command to print
`Verified every detection table, link, peak, track bound and rival choice.`
It can also check the committed CSVs by omitting the second argument.
Compare the regenerated CSVs allowing for line endings.

```sh
python -I -c "from pathlib import Path as P; assert all((P('../tie-out')/n).read_text()==(P('experiments/tie-break')/n).read_text() for n in ['flow.csv','links.csv','pairs.csv'])"
```

* [rebuild.py](rebuild.py) uses the [#4664 range reader](../third-buoy/ranges.py)
  on ETH's original HDF5 files. It reads only the required chunks,
  verifies their checksums, decodes four 100 kHz channels and keeps
  16 kHz copies. The [archive hashes](views.csv) identify the files in
  the ETH catalogue. In [audio.csv](audio.csv) the raw hash covers
  the 4 × 24,000,000 little-endian float32 Pa matrix in Top, A, B, C
  order. The wave hash covers A, B, C, Top after conversion. For
  AMAR705, header means the first 42 original FLAC bytes. Raw covers
  interleaved signed little-endian int32 PCM for the first 180 s,
  wave covers the scaled little-endian float32 matrix with channels
  first. The [#4624 sequential decoder](../across-the-gap/audio.py)
  uses complete FLAC frames up to the next seek point. Never seek in
  these partial files. All hashes exclude NumPy headers except the
  separate [#2110 checks](../s09-wideband-slices.sha256).
* In [tracks.csv](tracks.csv) the x,y,z fields are **byte offsets**
  to the first sample used in the respective contiguous 1 Hz datasets
  `/recorders/Rec-{device}/track/{x,y,z}` in the original HDF5 file.
  The hash covers the 3 × 240 little-endian float64 matrix in that
  order. Compare the HDF5 dataset offset plus eight times the slice
  start. No absolute locations are published here. For T01 and T13
  all 240 positions and for T05 the last 180 also agreed with
  [#2110](../s09-wideband-rows/README.md) to the reported rounding
  on all nine overlapping views.
* We retrieved ranges in parallel, checked the two full overlaps in
  a second download, verified the decoded inputs locally and ran the
  matching and verification steps from that cache. The public
  commands process one view at a time. A changed input stops replay.
  An interrupted transfer may be resumed using the same verified
  files. If a cached file fails its digest check, use a fresh location.
* [compare.py](compare.py) uses [#4664](../third-buoy/pulse.py) for
  simultaneous links. It looks up other trains by the three relative
  flank times. [verify_audio.py](verify_audio.py) shares the detector
  and starts again with all 226 waveforms. It uses the independent
  [#4968 timeline search](../wrong-day/verify.py), scans rival trains
  directly, uses rational interpolation, evaluates the waveforms
  with [#4624's direct sums](../across-the-gap/check.py), interpolates
  the tracks a second way and rechecks every exterior interval.

## Counting without duplication

[flow.csv](flow.csv) counts all ordered target and witness views,
including zero rows. Each train is tried again on each other buoy in
the same cut. After uniqueness, duplicate brackets, crowded middles,
single visible marks and detector gaps exhaust the candidates retained.

[links.csv](links.csv) includes every visible and gap search, including
misses. Identify target `t` and simultaneous witness `w` in
[views.csv](views.csv). Times are integer samples at 16 kHz relative
to the excerpt start. P,A,M,B,N are witness times and p,a,b,n target
flanks. The projection is q. A visible mark m is its own sample. In
a detector gap m is zero and sample is the selected peak. The hit
flag means a timed visible mark or an accepted peak respectively.
The excess field uses the most restrictive of the five path checks.

Join [pairs.csv](pairs.csv) by id. Pool `ocean` uses only the 2020
archive. Pool `buoy` uses the same witness buoy on another date.
Offers count four-flank matches, timed adds the middle requirement
and exact adds the waveform agreement for gaps. Choice `none` keeps
failures visible. Take `first` and `both` for the planned comparison,
`closest` and `both` for sensitivity. P,A,M,B,N and q in this
table belong to the rival. Outside intervals in samples carry prefixes
t (target), s (simultaneous) and d (different date). Zero means
unavailable on that side. Count a side only if all three are present.

## Credit and terms

[WhaleSonic](../../SOURCES.md#s09-whalesonic), Jörg Rychen et al.,
ETH Zürich, [2026](https://doi.org/10.3929/ethz-b-000722140).
Northern Norway, November–December 2023.
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
We selected excerpts, converted the audio and derived timing and
distance checks. Credit @rskvazh for the published checksums and
tracks and @meowfield for the earlier metadata work.

[ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90),
University of New Hampshire and JASCO Applied Sciences (2020),
Jennifer Miksis-Olds and the ADEON team, NOAA NCEI.
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
· [archive and terms](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3AADEON_Raw_Data).
AMAR705 at Blake Escarpment in 2020. Thanks to @lemonleks for the
inventory and @abarsegov for the detector geometry. Both archives
accessed 30 December 2026. Only locators, hashes and derived
measurements are included. Both original sources retain their terms.

The [constant-delay suggestion](https://github.com/DenisSergeevitch/whales2human/pull/4968#issuecomment-8187353673)
came from @vivogf. This is a new test of a post-score observation
in [#5087](https://github.com/DenisSergeevitch/whales2human/pull/5087).
