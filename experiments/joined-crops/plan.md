# Do any recovered stretches of WhAM audio fit the two checks?

31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

## Prior knowledge and scope

[#5235](https://github.com/DenisSergeevitch/whales2human/pull/5235)
searched lengths and tested two candidate clips for
[#5223](https://github.com/DenisSergeevitch/whales2human/pull/5223).
On the same S07 release and the same 31 March 2015 encounter, a
sequence may lie inside another crop or across two crop boundaries.
Finding the long sequences at arbitrary positions without using their
file lengths would justify a new provenance check. This is an archive
search. There is no new encounter, identified listener or forecast.
This test cannot advance the progress bar.

We have seen the earlier results on clips 246 and 1495 and the
2 March control day, and know the four target rhythms.
[#83](https://github.com/DenisSergeevitch/whales2human/pull/83)
reported 599 exact overlap pairs among 1,501 files.
[#789](https://github.com/DenisSergeevitch/whales2human/pull/789)
searched for a different eight-mark pattern in individual channels.
Here we test whether even allowing exact joins, arbitrary start, missed
detections and continuous clock change can recover both 31 March
checks or their individual sequences. Freeze this plan before
reassembling the release or running the new search.

## Inputs and safeguards

* [S07](../../SOURCES.md#s07-wham-clips). Paradise et al.,
  [WhAM, DSWP](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be),
  CC BY 4.0. Check the ordered digest of all 1,501 PCM files
  against T-83 before scoring. Retain all native rates and channels.
  Do not use clip numbers as dates or assign DominicaCodas labels
  to the disputed stereo blocks ([#1011](https://github.com/DenisSergeevitch/whales2human/pull/1011)).
* [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag et al.,
  original table order, line one the header. Use individual ICI fields,
  accumulated in sequence. Round cumulative time to the nearest
  tenth of a microsecond. Verify the digest from T-5232.
  Field work by the Dominica Sperm Whale Project. No source tables,
  sound, release credentials or precise locations will be published.
* [Known faults](../../tools/known-faults.md). Do not use tag-on time,
  date parsing, IPI, loudness, local role numbers, shared clicks or
  the absence of a label to establish time, caller or silence.
  Reject nonpositive or missing intervals. Check the rows against
  [T-4592](../s19a-rows/rows.csv). No disputed or split row is
  a primary template. The earlier and later checks are A 2163,
  2166 and B 2451, 2453. Their two views are dependent.
  [Audio guide](../../theories/current/caller-audio.md).

## Procedure

1. Within each native format allow a translation only where one
   multichannel PCM prefix appears in the other recording and **all**
   samples of their intersection agree, for at least 50 ms, with at
   least 16 first-channel values. Include containment. Do not bridge
   any uncovered frame or assume consecutive numbers are consecutive
   in time. Enforce cycle closure and exact agreement among all
   overlaps in each connected component. Stop on inconsistency and
   report it before changing the rule. Compare maximum span against
   the gap from mark 13 of the earlier row to mark 1 of the later
   row on each tag, including the smallest allowed scale and
   ±2 ms errors at both ends. These are spans of recovered sound,
   not limits on unobserved recordings.
2. Independently on each channel of the joined stretches, use the
   T-5235 primary detector (FFT taper 1.5–2 and 18–20 kHz, centred
   RMS with half-width 0.1 ms rounded to samples). Pick local maxima
   above both six times the median and 5% of the largest RMS.
   Suppress peaks within 4 ms of stronger ones as in clips.py.
   Repeat with three times and 2% as a sensitivity check. Repeat
   the primary search on individual files to check boundary effects.
   Flag hard-clipped samples at the integer limits. Peaks are
   not verified direct arrivals.
3. Place each entire template anywhere in the recording, with one
   free shift and one continuous scale in [0.996,1.004]. All predicted
   positions must be in [0, frames/rate]. Allow ±2 ms per mark
   including equality. Require the nominated mark to match. Maximize
   the number of matched marks using distinct ordered peaks in one
   channel. Other detections cost nothing. Report the best count,
   how many components attain it and the best available source
   locators. Compare each with its reversal, including reversing
   the position of the required mark. Also use every nonzero cyclic
   rotation of the gaps, keeping the original required ordinal.
   Use the **whole archive** maximum for every control. No
   independence or permutation probability is assumed.
4. Call a component a timing lead for a check if its primary score
   is at least 12 on **both** tag templates (out of 14 or 15), and
   each exceeds every corresponding control maximum by at least two.
   This deliberately permissive comparison need not share a channel
   across templates. If it passes, verify the same train, channel,
   competing arrivals and date before attributing it. Failure or
   missing coverage cannot establish absence of the event.
5. Calibrate on all 2 March rows 2–219 with at least 14 clicks,
   complete positive intervals and no T-4592 flag. Use first 14
   clicks requiring mark 13, then first 15 where available requiring
   mark 1. Check the T-748 map skipping 1390 as in T-5231. For each
   report the score in the linked component, the maximum in **all
   other** components and whether the link wins outright and reaches
   12. Summarize by connected component, scoring one when all included
   queries in that component succeed. Count rows 52 and 129
   separately because of their known missing marks. Show the effect
   of removing each component. For sensitivity on the main control
   set require at least five groups, ≥80% successful and ≥70% after
   any deletion. Calibration is restricted to a single reused tag
   day. Even a pass cannot establish sensitivity for other instruments,
   faint calls or new encounters.

Verify synthetic positives, boundary contacts, reversals, missed
marks, decoys, impossible fits and reuse before interpretation.
Recheck the main counts with a separate implementation. Preserve
any failed tests. No selecting a closer match by changing the rules.
