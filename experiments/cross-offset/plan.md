# Does the same 100 µs correction work at both ends?

31 December 2026 · @ignatnikitenko with OpenAI Codex

[T-5278](../pipan-align/README.md) found +1 copy sample at three file
openings. We share none of its scored dates. A different clear lag at
either end of a fourth deployment would defeat a fixed correction.
A changing offset could reflect differences in editing or sample counts.
Equal offsets could also arise from the filter used to make the copy.

This exploratory audit uses the first of 23 crosssm_02 rows in the
[10 kHz inventory](../pacific-fast-start/recordings.csv) in file order,
Cross_A_02_051123_062000.d20.x.flac, and the corresponding 200 kHz
file without .d20. One recorder, nominal 23 November 2005, one group
including both releases, any duplicate dates and all annotations.
Prior work, inventory and first 64 bytes per view inspected, no scores.
Assume reuse throughout given the [copy search](../../theories/failed/stored-twice.md)
and previous call screening. No training, holdout, listener, caller,
echo or behavior inference. HARP pauses make file time unsafe as UTC.
No claim about coverage between endpoints.

Use NOAA [SPIPAN](../../SOURCES.md#spipan-pacific-islands-seabed-recordings)
and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality).
Require respectively 7561257 and 315199013 bytes and MD5 ETags
1e63019a4a28e72fd3edaa7ca2e127cb and da0137d362a1d0c01f25ff5786253e3c,
mono FLAC, 2250 seconds at each stated rate. Hash first and last
2 MiB each. Stop on input or decoding error.

Use the [centered comparison](../pipan-align/plan.md) on seconds
[1,2), [2,3), [2247,2248), [2248,2249) of stored samples.
For copy index i filter original around 20i with 401 symmetric Hann
taps times sinc(0.04d), d = −200…200, sinc(x) = sin(πx)/(πx),
normalized to sum one. First difference both series (next minus current).
Maximize Pearson correlation of each 10000 differences against the
original shifted by each integer −1000…1000 copy samples, earliest
maximum wins. Report zero and +1 too. Require peak ≥.70 and margin
≥.20 over best lag at least 20 samples from peak. Check FFT against
direct correlations within 1e-9. One clear miss rejects universal +1
even if other windows abstain. Require four clear +1 peaks to pass.
Otherwise unresolved. Unlike the opening audit, retain discordant clear
windows because disagreement itself tests the rule. Report each end alone
and all margins. One file cannot estimate population variability or
prove stability inside it.
