# Does a distribution of pulse intervals recover more photo IDs than a single peak?

@eugeneasib with OpenAI Codex · 25 December 2026 · exploratory HEAR study

Use the same selected Dominica dives as [T-2547](../../theories/failed/photo-names.md)
and [#2939](https://github.com/DenisSergeevitch/whales2human/pull/2939).
S120 and S1645B via experiments/photo-names/output.txt SHA-256
edee5098c567f9d4d506df1621d8e209a55917fe652222d803027cff1500a774,
lines 3–41, first five pipe fields, trimmed (sheet, photo ID, ISO
date, file, printed modal interval in ms). Prior results and metadata
known. A dive's photographed animal need not have made its clicks.
Use dates as printed, no clock correction. Some time alignments are
uncertain and the original file screen used the pulse data.

Unlike [#2589](https://github.com/DenisSergeevitch/whales2human/pull/2589)
measure the entire recorded phase distribution. S120 IPI_dataset.xlsx
SHA-256 8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e.
Match sheet and stripped column D, A year 2015 or 2016 and B starts
with 1. Use all numeric column F values from 2 through 6 ms inclusive.
Skip files with <20 retained, including for baselines. Per file compute
quantiles at .10,.25,.50,.75,.90 by linear interpolation at (n−1)p
using exact decimals from openpyxl. Separate methods are this profile,
shape alone (subtract its middle value), median alone and printed
mode. At file end, identify the photo label by least mean absolute
coordinate difference. For each other name or the target name on the
same sheet, exclude the query date entirely. Take coordinate medians
over files per name per day then medians over days. Unit is worksheet,
not assumed family. Skip if true name absent or fewer than two names.
Other dates may include later observations.

Score 1/k for true name among k tied nearest, else 0, compare with
uniform 1/number of names. Average files within date then dates equally.
Report by date, pooled, leaving out each sheet and deleting each date
globally with refit. Primary profile must beat both single values by
≥.10 over ≥8 dates, beat chance and retain positive gains over both
after each sheet deletion, otherwise fail or insufficient. Report
shape-only as a diagnostic. A spread effect could also reflect range,
posture or interference rather than a stable individual signature.

No listener, action, causal ordering or forecast horizon assigned. Previously studied encounters only. No reserved test set, independent replication or progress change. Base revision `da5ea16887bf82a157260ee8d5582ea6ca8b3151`.
