# Recovering links without file order

31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Post hoc on the same release.** Can the [millisecond calculation](milliseconds.md)
find the right clips if we hide their ordering? We had already seen the
earlier links, overlaps and the 2 March results. Hiding the map from this
algorithm tests reconstruction in the existing archive. It gives no
independent test of the rule on another day.

[relink.py](relink.py) considers all 3,933 original S19A rows against
all 1,501 S07 files. It ignores date, caller fields and file sequence.
For each rate use frames per millisecond equal to that rate divided by
1,000. Keep every row and clip whose predicted and observed lengths
agree. Within a REC, consider any two different rows and distinct
candidate clips of the same format. Test the predicted displacement
directly. Require at least 1 ms of overlap, 16 distinct first-channel
levels and identical samples throughout the overlap on every channel.
Keep all ties. One passing pair supports both links.

| Screen | Candidate links | Eligible pairs | Exact audio pairs | Supported links |
|---|---:|---:|---:|---:|
| Predicted length | 328 | 72 | 71 | 137 |
| Within two frames of rate × (Duration + 1) | 632 | 75 | 71 | 137 |

Only after matching did we compare with the [T-748 order](../../theories/current/caller-audio.md).
All 137 supported links agree with it. Each of those rows and files
has exactly one partner after the overlap check. The other 81 mapped
clips are isolated. Shifting one predicted placement by one frame
either way or reversing one clip gives zero in both searches. At
50 ms the same 70 pairs pass in both. See [all counts](relink.txt).

The new length calculation narrows the candidate list. **The wider
length screen recovers the same links** with the same displacements.
All supported links come from the original 120 kHz day. In the other
1,282 files, the strict screen gives 102 length candidates but only
one eligible pair, which fails. A different time origin, sample rate,
annotation or padding can exclude a real clip. An isolated length
match cannot authenticate a recording, including either target from
[T-5223](https://github.com/DenisSergeevitch/whales2human/pull/5223).

## Replay

Use the [same S19A and S07 releases](README.md#replay), this time with
all 1,501 original WAVs. Audio credit to Paradise et al. and the DSWP
field team, CC BY 4.0. S19A by Assayag, Gero, Paradise and Diamant.
No inputs redistributed. Verify the ordered digest from [T-83](../waveforms-report.md)
before searching. Run in this directory and pass further WAV directories
as extra arguments if needed.

```sh
python3 -IB test_relink.py
python3 -IB relink.py "$TABLE" "$WAV" | diff -u relink.txt -
```
