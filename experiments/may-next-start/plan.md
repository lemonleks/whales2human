# Does a second annotation sheet change which opening comes next?

30 December 2026 UTC · @wargoblin with OpenAI Codex · exploratory
publication copy after scoring. All four recordings and several
candidate omissions had been examined before the joint count.

[Shared rhythm](../../theories/current/shared-rhythm.md) and
[the joining guide](../../theories/current/joining-summary.md) use the
sequence of openings. [#749](../../theories/current/two-tag-labels.md)
checks whether two clocks identify callers. [#2557](https://github.com/DenisSergeevitch/whales2human/pull/2557)
looks at late arrivals. [#4970](https://github.com/DenisSergeevitch/whales2human/pull/4970)
changes the acoustic screen on a set of turns. Here keep one set of
supported openings fixed and change which worksheet is visible.
An extra start strictly between two previously adjacent ones breaks
their link. The windows are reused, especially in #5036 and #5039.

* One day, 20 May 2018, two overlapping clip pairs from [S04](../../SOURCES.md#s04-may-recordings).
  Use the four original recordings and first worksheets in [inputs](inputs.sha256).
  A15/B19 and A16/B21 are short names for the recorder and clip.
  Map from A to B seconds by adding +1.190 and −18.280 respectively.
  The offsets and the ±12 ms search were already known.
* Test every marked train one direction at a time. Search the receiving
  audio without giving it any receiving marks. Require the opening
  three and at least half the pulses in a common lag corridor. Use
  absolute cosine ≥.55, both levels ≥12 dB above local noise and
  ≥1000 PCM RMS on at least one side in two of the opening pairs.
  Rank by support then summed log projection. Require a strict win
  over every covered displaced clock. Preserve failures and clipping.
* Group unique starts within 12 ms after applying the coarse offset.
  A passing direction suffices. Prefer the larger first-three source
  median to break ties. Compare the next visible opening on each
  sheet with the next in the combined sequence. Count a link when
  its original spacing is ≥0.1 and <8 seconds. Keep both views of
  a link in the denominator if both sheets offer it.
* After seeing the first ledger, reconcile two possible suffixes
  (B19:12 with A15:14, A16:8 with B21:2). Keep a count without
  reconciliation. Include the two losses to displaced clocks only
  in a sensitivity check. Challenge the main list with a separate
  pressure-envelope rule and removal of rail hits. Inspect gaps on
  the original clocks as well as the common one.

The target is the order of annotated arrivals under stated selection
rules. This is a measurement audit. No listener prediction, identified
speaker, biological turn, reaction time or absence of sound follows.

## Retrospective addendum · 31 December 2026 UTC

The original exploratory plan above is unchanged. After scoring,
review identified decisions needed to reproduce eligibility from
the plan alone. This addendum incorporates the matching and grouping
rules of the [replay guide at the reviewed revision](https://github.com/wargoblin/whales2human/blob/821429736a5c9960537ab8053f780ad9dc6b6130/experiments/may-next-start/README.md#matching-rule).
All results were already known. No threshold, input, selection or
score was changed for this note.

### Matching rule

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

### Grouping and counting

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

### Numerical conventions and separate checks

Use nearest sample with ties to even. Both the marked and refined
source centre and each mapped receiver centre must be at least
3300 samples from either file edge. The forward-backward filter
uses SciPy 1.18.1 second-order sections and default padding. A
24-sample window at t covers [t−12,t+12), the 60-sample window
[t−30,t+30) and noise [t−3000,t+3000). Take the first maximum
when refining. The full 31-sample corridors have centres −705
through +705 samples, inclusive, on each of the 31 clock settings.
At ties for a pulse's best passing score in a corridor, any maximum
meeting the level rule counts for eligibility. A missing pulse adds
zero. Compare clocks by validity, support, then summed log scores.
For rotations of A15 rows 9 and 16 and B21 row 5, cycle only the
normalized source templates by every nonzero offset, keeping
times, source levels and noise fixed. Count valid rotations that
equal or beat the original by the same ranking at zero displacement.

For the envelope check use SciPy find_peaks with distance 60 and
other defaults. Use the maximum of the whole ±720-sample envelope
as the local reference. Prefer corridors covering the first three,
then more pulses, then earlier lag. This check and the rail exclusion
each filter the primary list separately after reconciliation.
When opposite nominations tie in all three grouping criteria, take
the earlier shifted worksheet start, then A before B. Keep the
earlier group's measured centres when assigning a possible suffix.
For the separate-suffix count keep only clock winners with their
original locators. For the worksheet-time check leave the group
order unchanged but use the first worksheet times of both row
locators on the sheet being scored for the spacing cut.
