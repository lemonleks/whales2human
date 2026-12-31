# Post hoc source check for the far-field excerpt

31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

The direct comparison is known. For [S2586F](../../SOURCES.md#s2586f-far-example)
the same source search led from 84/90 candidate marks to an exact
match of all 2,880,001 samples in one channel of CETI22-027. This
check follows the discovery, separately from the 23 May diagnostic.
The source was selected for a close timing fit. Repeating its detector
numbers is descriptive and cannot test sensitivity on a fresh sample.

Reproduce candidate ranking against all 33 S62R first sheets using
the T-2584 energy picker on every native sample of the original
excerpt, allowing translation only and 5 ms tolerance. Maximize
distinct matches. Compare each with reversal of the detection times,
reflecting around the endpoints of the actual file. Our local rule
required at least 20 matches and at least 10 more than the best
reversal in any file. Check the selected parent WAV by complete PCM16
equality at all frame-aligned starts on each channel, keeping the
channels separate. Reverse or toggle one bit of the central sample of
the query for two controls. Read date and track names in the header.
Only the matched file is needed for this direct test. A unique match
in that file makes no claim about other recordings.

Use only the PCM offset to place the worksheet marks, first checking
counts if moved a sample each way. Count complete and partial rows.
As in the near check run T-2584 on exactly the first 30 s and compare
the energy and slope peaks to the marked times within the excerpt.
Use ±2 and ±5 ms with one-to-one assignments and the two fixed 50 ms
shifts. Compare groups from both pickers and from all pooled sheet
marks, gaps 150, 250 and 400 ms and the T-2584 edge and size rules.
Count each complete annotated group at most once with both endpoints
within ±5 ms. These numbers do not validate the assignment of
overlapping clicks, channel independence or the instrument clock.
