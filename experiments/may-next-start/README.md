# Recount next starts on two tags

[T-5095](../../theories/current/may-next-start.md) · [Retrospective plan](plan.md) · [PR](https://github.com/DenisSergeevitch/whales2human/pull/5095)

## Reproduce the count

From this directory use Python 3.12.16 with assertions enabled.
[The count](count.py) uses the standard library and the 39 rows of
[derived matches and failures](arrivals.tsv).

```sh
python3 -IB count.py
```

Expect 3/46 in the main count, 5/48 when the two clock rivals are
allowed, 0/5 requiring envelope support as well and 0/14 after
excluding rail hits instead. The last two checks each start from
the main list. The four main numerators and denominators in order
A15, B19, A16, B21 are 0/10, 2/8, 1/14 and 0/14.

## Rebuild from the recordings

[Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025)](https://doi.org/10.1038/s41598-025-97009-z)
released the May material. [S04](../../SOURCES.md#s04-may-recordings)
credits DSWP and Project CETI fieldwork and annotations. Obtain the
four [recordings](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE)
and four [worksheets](https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K)
listed in [inputs.sha256](inputs.sha256). Put them in a single local
directory with original basenames. Use the terms of the release.
The article licence alone does not grant redistribution rights for
the files. No audio or worksheets are included here.

For [the measurement](match.py) add NumPy 2.3.5, SciPy 1.18.1,
SoundFile 0.14.0 and xlrd 2.0.2.

```sh
python3 -IB match.py /data/may
```

The program verifies SHA-256, reconstructs the table in memory and
checks every cell. It also recomputes 3/46 and 5/48 using the original
sheet times for eligibility. The printed intervals can differ because
a sheet may mark only a suffix, or a pressure maximum may differ
from a worksheet time. No signal-only discovery of the initial
annotations is claimed.

## Matching rule

1. Take the first sheet, one-based row numbers including the header,
   nonempty first cell below the header, nonempty times from column E
   onward. The 60 kHz mono files are A15/B19 and A16/B21 on one day.
   To predict the B sample from A, add 1.190 s or subtract 18.280 s
   respectively. Reverse the sign for B to A. These offsets were
   already known. Require all cores to be covered in both clips with
   a 55 ms edge guard.
2. On signed PCM16 apply fourth-order Butterworth bandpass design at
   2–20 kHz forward and backward. At each source mark rounded to the
   nearest sample find the largest 24-sample RMS in ±120 samples.
   Compare the centred 60-sample waveform to all receiver windows
   within ±720 samples of the mapped centre. At each end use the
   median RMS of 100 disjoint 60-sample blocks in the surrounding
   100 ms as noise, floored at one. Use the refined source centre
   and its mapped receiver centre before lag adjustment.
3. Require absolute cosine ≥.55 and both RMS levels ≥12 dB above
   noise. Score each passing sample by absolute cosine times receiver
   RMS divided by receiver noise. Slide a shared 31-sample lag
   corridor one sample at a time. Take each pulse's largest passing
   score inside it. Demand all first three and at least half the
   train. For at least two of the opening pairs a winning alignment
   must reach 1000 RMS on one or both sides. Prefer valid corridors,
   then greater support, then greater sum of log2 scores, taking
   the earliest maximum. For the level readout keep the first
   maximum in the winning corridor.
4. Redo the same search after displacing the receiver reference by
   both signs of 25, 50, 100, 150, 200, 300, 400, 500, 700, 1000,
   1500, 2000, 3000, 4000 and 5000 ms. Require at least one covered
   control and a strict win over all valid displaced clocks. There
   are 72 directional nominations, 67 covered at zero displacement,
   61 valid, 58 winning. Of 1,998 covered displaced tests 64 are
   valid, including all directions in the denominator even if the
   original clock lacked coverage. These are dependent controls.
   The script also rotates just the source waveform templates on
   the three inserted starts. Rotations do not select the list.
5. The envelope challenge uses the same source centres and offsets
   on the selected direction. Find local maxima of the receiver's
   24-sample RMS with minimum spacing 60 samples. Within ±720 samples
   require ≥12 dB above the same noise and at least half the local
   maximum. Use a shared 31-sample lag corridor covering the first
   three and at least half the train. Reject if a valid shifted
   clock matches at least as many pulses. The rail check separately
   excludes a selected opening if any of the first three paired
   60-sample snippets reaches ≤−32760 or ≥32760 before filtering.

## What is counted

Group starts on opposite sheets within 12 ms after applying the
coarse shift. Each has at most one mate. Among covered nominations
prefer a clock winner, then a valid one, then the greater median
opening source RMS. Order by that nomination on the common clock.
There are 39 groups with coverage and 35 with a winner.

In the table `a` and `b` are worksheet row locators, zero if absent.
`source` and `row` select the direction. `support` counts pulses.
`valid` marks the main corridor gate, `confirm` the shifted-clock
win and `envelope` the extra challenge. `rail` counts affected
opening pairs. A or B in `side` means ≥6 dB advantage on the median
of three paired level differences, otherwise ?. `coreA` and `coreB`
are zero-based sample indices at the first core of the chosen match.
Rows failing the gate are diagnostics only.

After inspection we counted B19 row 12 with A15 row 14 and A16 row
8 with B21 row 2. Their starts are consistent with later pulses in
the other row. The second assignment is particularly uncertain.
A16 row 8 fails its own acoustic gate. The earlier train receives
both sheet locators in each case. With these choices 34 starts
remain. Without them the primary count changes from 3/46 to
5/45 and the all-spacing count changes from 3/60 to 6/59. A15 row 15 loses to +25 ms, B21 row 3 to +200 ms. The
additional B19 row 7 loss to +50 ms has a winning opposite view.

For each sheet retain only openings represented there. Count a link
between consecutive retained starts when their first core times on
that recorder differ by at least 6000 and fewer than 480000 samples.
Count it as changed once if the full list includes another start
strictly between them. The program checks increasing times on both
recorders for every retained list. The two views of a transition
are dependent. The data support no independent encounter estimate.
