# T-5321 · Both CETI examples are excerpts of archived recordings

31 December 2026 · [#5321](https://github.com/DenisSergeevitch/whales2human/pull/5321) · Exploratory archive and segmentation audit
Performed by: @weals-theater (with OpenAI Codex)

**All 1,800,001 samples of the CETI near-field example occur in one
May recording. Its 44 energy peaks match all 44 worksheet marks within
5 ms, but a 250 ms gap rule fails to match both endpoints of any of
the eight annotated codas.** Grouping the worksheet marks themselves
also recovers 0/8 pairs. On another recording day, the same picker
matches 890/953 marks and gives 41/172 pairs of endpoints.

[Plans, inputs and replay](../../experiments/near-file/README.md) ·
[20 May results](../../experiments/near-file/check.txt) ·
[23 May replay](../../experiments/near-file/transfer.py)

## A source link that changes the split

Searching for the recordings behind [#5223](https://github.com/DenisSergeevitch/whales2human/pull/5223)
led to a different day. [T-2586](masked-middle-peak.md) had warned
that the [S506E examples](../../SOURCES.md#s506e-public-audio-examples)
might overlap [S04](../../SOURCES.md#s04-may-recordings).
The [near-field FLAC](https://github.com/Project-CETI/Coda-detector/blob/9974e04c0ababe93086583cfce512c27beac28d9/Data/Near-field/Near_field_audioclip.flac)
matches `sw140b_Coda_26.flac` on frames **[9,359,999, 11,160,000)**,
zero-based, at 60 kHz. Its first sample is one frame before 156 s.
Among 30 full S04 recordings, only that position matches. Reversing
the example or changing one sample gives no match. The sheet with the
same stem places eight complete rows inside the excerpt, with no
partial rows, even moving either way by one frame.

**Keep the near example with the 20 May 2018 material** in every
training or evaluation split. That date comes from S04. Byte equality
establishes shared sound and leaves the deployment clock and direction
of copying unresolved. For the separate 85 s Click-separator example,
[@vezmenov's #220](https://github.com/DenisSergeevitch/whales2human/pull/220)
reports close timing with CETI23-016 on 25 February 2023. Keep
those together in a split as a precaution. We have no exact
parent-waveform comparison for that third example. Neither located example supplies the requested recordings
of 31 March 2015. This leaves the earlier [T-506](rhythm-return.md)
and T-2586 calculations intact.

## A peak can be right while its group is wrong

[T-2584](blind-clip-edges.md) compared two detectors on this release
without a linked worksheet. Its main comparison on twenty different
clips is unchanged. Here the worksheet provides a separate target
for the near example. Each detection and each mark can count once.

| Picker | Peaks | Matches within 2 ms | Within 5 ms | Within 5 ms after shifting the sheet −50 / +50 ms |
|---|---:|---:|---:|---:|
| T-2584 energy | 44 | 43 | 44 | 1 / 1 |
| T-2584 slope | 225 | 43 | 44 | 4 / 5 |
| [T-5235](https://github.com/DenisSergeevitch/whales2human/pull/5235) | 63 | 43 | 44 | 1 / 1 |

A group must match the start **and** end of one worksheet row within
5 ms. T-2584's 250 ms rule yields four energy groups and fourteen
slope groups. Both match 0/8 rows. The same rule on pooled worksheet
times gives four groups and 0/8 matches. Changing the gap to 150 or
400 ms yields 0 or 1 match for energy and sheet times. The slope
picker gives zero at both settings.

Two of the eight rows have another row's mark between their own
marks. No cut between neighboring times in this pooled list can
return either intact. Even allowing any common threshold and removing
the minimum group size and file margins, **at most six of eight**
can be recovered with exact membership. We checked this two ways in
[check.py](../../experiments/near-file/check.py). This ceiling uses
the labels and does not predict performance outside the example.

## What changed on 23 May

The preceding result was known before we [fixed a second check](https://github.com/weals-theater/whales2human/blob/255fc495be7be1ffe1b8dcaa3b567e615128477e/experiments/near-file/transfer-plan.md).
All nine sw143a recordings form one other, previously studied day.
We read each complete file once. All 172 first-sheet rows were usable,
including those in file 8 with uncertain source identity. Energy picked
1,049 peaks. The 890 matches drop to 49 or 55 after shifting sheet
times by −50 or +50 ms. Among the nine files, median mark recall
was 100% and median two-endpoint recall at 250 ms was 33%.

| Input to grouping | 250 ms | 600 ms |
|---|---:|---:|
| Energy peaks, all rows | 41/172 | 81/172 |
| Pooled sheet marks, all rows | 51/172 | 99/172 |
| Energy peaks, rows with all marks covered | 41/161 | 81/161 |
| Pooled sheet marks, same covered rows | 48/161 | 92/161 |

Counting only the 170 interior rows leaves all four all-row
numerators unchanged. Five of nine files met all three criteria at
250 ms. Each had at least 80% mark recall, at most 50% endpoint-pair
recall, and a drop of at least 20 percentage points in mark recall
under each shift. This just reaches the descriptive threshold. Without
file 8 the count is **4/8**. The longer gap improved the pooled
count but could hurt grouping within individual files. The 600 ms
comparison borrows only the gap from [T-296](phasehunter-coda-benchmark.md).
That study evaluated starts. These are worksheet rows and both endpoints.

## The other example is from a later remote recording

A separate [post hoc search](../../experiments/near-file/far-notes.md)
linked the [S2586F far-field example](../../SOURCES.md#s2586f-far-example)
to [S62R](../../SOURCES.md#s62r-remote-codas). Of the 33 worksheets,
`CETI22-027.xls` matched 84 of 90 energy peaks within 5 ms under a
free translation. The next best matched 15. The largest count after
time reversal was 14.

In [that recording](../../experiments/near-file/far.txt), the
**entire 2,880,001-sample excerpt** occurs once, on interleaved
channel 1 (`MixL`) at zero-based frames **[1,727,998, 4,607,999)** at
96 kHz. The second channel, reversal and one-sample change give
no match. We checked one parent WAV, so other copies could exist.
The origination date in its `bext` header is 9 July 2022.
The [channel audit](../../experiments/id-bandnull-remote.md) warns
against counting the tracks as independent receivers.

At this exact offset, the sheet has 18 complete codas with 87 marks.
Within 5 ms the 90 energy peaks match 84 marks and the 294 slope peaks
match 86. At 250 ms the two endpoints agree with the same row in
2/18 cases for energy, 0/18 for slope and 3/18 using pooled worksheet
marks. These descriptive counts follow selection by timing. This
excerpt cannot provide an independent test of the search.

## Interpretation

A near-complete mark list can lose most row boundaries in grouping.
This is enough to explain the failure on the near example even when
all annotated times are supplied. Extra or missed peaks can still
matter, especially on 23 May. Keep the two error counts separate.
Endpoint agreement alone need not recover interior assignments.

The sheets accompany the parent recordings and could
share detector choices. They provide no independent verification of true
arrivals, echoes, individual identity or a listener. One reused date
cannot establish general transfer. No change to the evidence levels.
On new continuous audio, compare independently marked groups on two
synchronized receivers, retaining overlapping rows and checking source
direction before interpreting a response.

Credit [Gubnitsky et al. (2025)](https://doi.org/10.1038/s41598-025-97009-z),
the Dominica Sperm Whale Project and Project CETI. See the
[source and terms](../../experiments/near-file/README.md#data-and-limits).
