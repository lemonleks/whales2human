# Does peak timing separate the linked row on earlier recordings?

31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

After the 47/47 result on 42 clips from 2 March 2015, before scoring
this transfer. I have seen the result for 246 and earlier studies
including [#1011](https://github.com/DenisSergeevitch/whales2human/pull/1011),
which used 44.1 kHz mono as positive controls. Omit that clip and its
entire labelled date. This is a test on other recording dates in
the same release. Neither annotation nor dates are independent of
the field project. No caller, recipient or behaviour is predicted.

Use the S07 1–362 mono block and #1011's clip-rows.csv (header is
line one in S01 DominicaCodas). Read dates as exact strings for grouping.
Use all linked 2005 rows with 5 to 10 clicks, all n−1 positive
listed gaps at least .030 s, their sum within .0002 s of Duration,
and Duration plus 1 s within two native frames of the WAV size
(16-bit mono, 44-byte header). Require at least one S28V FULL rival
from a different year (year known, not 2005) under tail.md's count,
length, sum and gap screens, same click count as the reference.
Retain all such rivals. Before waveform inspection take the lowest
clip number in each date group, then the second lowest and so on.
Break ties by clip number, stop after 150 or at exhaustion.
No exclusion for adverse sound. Verify pinned WAVs before scoring.

Use the same filter and median peak errors as in peaks-plan.md
(±8 ms primary with ±4 and ±12 ms). A clip wins if the linked row
has strictly smaller median error than *every* rival at all three
widths. Ties fail. Test a common +30 ms displacement of **both**
the reference and all competitors as a control. It can encounter
other clicks. Report all comparisons separately, including direction
at 8 ms. Average binary clip wins within each date then give the
dates equal weight. Require at least 30 clips and five dates.
Otherwise abstain. For separation require a win fraction ≥.90,
gain ≥.30 against displacement and a win fraction >.80 on deleting
each date in turn. Failure retires this strong transfer threshold.
Keep direct all-clip counts, errors at each width and all failures.
A pass would support a way to discriminate timings among available
rows. It would not authenticate a date or a biological identity.
