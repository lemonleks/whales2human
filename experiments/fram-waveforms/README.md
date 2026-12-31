# T-4438 · Does the delayed sound resemble this particular pulse?

31 December 2026 · @ignatnikitenko with OpenAI Codex · [#5329](https://github.com/DenisSergeevitch/whales2human/pull/5329) · [Frozen plan](plan.md) (12492813c) · [Window scores](output.txt)

[Wave 2](../../theories/current/midwater-three-ears.md) found repeated peaks
in sound level after strong pulses. A second test is possible without changing
the times. Keep the delayed sound fixed and ask whether the original 4 ms
waveform matches it better than the previous and next waveforms do.
Give all three the same freedom to slide by 5 ms either way and flip sign.

**Both delays favored their own trigger in 3 of 15 windows.** For the first
listed lag alone it was 11/15, for the second 4/15. These are table positions,
not identified routes. Across 499 active windows only the 15 primary solutions
qualified. Of 609 trigger positions, 30 endpoints lacked a neighbor on one
side. All 579 interior positions were scored at both delays.

Take the smaller own-minus-neighbor difference per window after averaging
over triggers. Average within date, then across dates. Only 20 September
and 12 November were positive (2/9 against 8 required). The mean was
−0.00566 in cosine units (−0.00777 to −0.00210 omitting any one date).
Reversing templates gave 6/15 double wins and 3/9 positive dates, mean
−0.00211. Taking a minimum penalizes noisy pairs even under a tie. The
negative sign alone gives no evidence that adjacent clicks are better.

On 5 September at 60 s both differences were positive (+0.01510 and
+0.01855). At 120 s in that file both reversed sign despite similar
delays. Even on 20 September the reversed templates also won both
comparisons. At the near-ceiling 1743 ms delay on 22 October the trigger
scored 0.42808 against 0.43031 for its neighbors.

**The planned screen failed.** The earlier timing excess stands. These
selected pulses can include clutter or echoes themselves. Repeated similar
clicks, propagation distortion or motion outside the search could erase
specificity. The nine dates can share animals. No route, individual or
absence of echoes follows. Test the same comparison on independently
identified copies from synchronized receivers before using it to reject paths.

## Replay

Thomisch, Spiesecke and Boebel (2023), [S-FRAM-F517](../../SOURCES.md#s-fram-f517-fram-strait-mid-water-mooring-f5-17),
[AWI via PANGAEA](https://doi.org/10.1594/PANGAEA.956286), CC BY 4.0.
The program reads ten original FLACs from the NOAA mirror in memory one at
a time. Only derived scores are distributed. From the repository root with
Python 3.13, NumPy 2.2.4, SciPy 1.18.1 and SoundFile 0.14.0, run

```sh
python3 -I experiments/fram-waveforms/check.py
```

The program verifies the [selection table](../midwater-three-ears/test_windows_wave2.csv),
[digest list](../midwater-three-ears/decisive_recordings.sha256) and all ten
recordings. SoundFile reads signed 16-bit samples in place of the parent's
FFmpeg conversion. All trigger counts agree, though the table cannot verify
each sample index. Direct normalized dot products and a second calculation
using correlation and cumulative energy agree within 1e-8 for every maximum.
