# Do 6-12 kHz peaks agree across two recorders more often?

2027-01-01 · @ivanbaluta · exploratory measurement test on `a51690aabe`

[#5475](https://github.com/DenisSergeevitch/whales2human/pull/5475) found an unresolved lead on selected Watkins excerpts. The closest HydroMoth check is [#2323](../id-hydroweak.md) on the same three deployments. [Earlier band comparisons](../id-weakbands.md) started from detected candidates. Here each recorder independently ranks the continuous signal twice. A lead for 6-12 kHz over broadband on **both dates** would favor suppressing low-frequency sound over simply reviewing loud passages.

## Can the reference be blind?

[Greta Jankauskaite and colleagues (2025)](../../SOURCES.md#s1575h-hydromoth) released full WAVs, clips and annotation tables. I inspected the archive inventory, table structure and prior studies. Each of the six relevant tables contains one long selection labelled clicks. Neither those rows nor the clips give per-impulse labels or certified quiet intervals. No independent full-file readers have supplied marks. Building labels from either output would favor that method. Before seeing any new peak lists, the target is therefore **repeatability between machines**, with no true-positive or false-alarm claims.

The recorders can share machinery noise and echoes. Neither is an independent encounter or a known caller. No recipient, prior behavior, future action or meaning is scored. This offline check uses the entire scoring block. The next decisive reference would be independent blind marks across full recordings from other dates.

## Two sets of paired minutes

Use [Zenodo 17282717 v1.0](https://doi.org/10.5281/zenodo.17282717), CC BY 4.0. Physeter_macrocephalus.zip is 656,208,638 bytes, archive MD5 `1b2e0905cb03698839fc424378768d37`. For range access verify its final 65,536 bytes (SHA-256 `7baa0f72f246cbf1a62d3f8fbe739b45e9167978c5a2d22aaa7012b8c7e66c8f`), exact member names, sizes and CRCs. Record the individual WAV SHA-256 pins before analysis. Recheck the [#2154 manifest](../id-hydrohold-manifest.csv) with LF SHA-256 `b99c331d14f4d22fcd04aab55e610bb071e1f0248ce08b911101b39fe2079646`.

- A is the odd device (48 kHz) and B the next even device (192 kHz). Require both 55 s mono PCM16 WAVs per stamp. On 12 May 2024 use 09/10 and 11/12. On 13 June use 15/16. No other days, replacements, training, or exclusions by signal quality. Stop on missing, mismatched, or degenerate inputs.
- Primary set of 18 paired minutes is every [S2154H](../../SOURCES.md#s2154h-hydromoth-later-windows) manifest pair with selected = 0, including the final minute of each deployment. Counts 4, 8 and 6. A separate descriptive check uses the nine [S2323H](../../SOURCES.md#s2323h-hydromoth-waveform-controls) pairs, the six with selected = 1 and the three [#2151 next minutes](../id-hydroblind-hashes.txt). Recheck those hashes and [#2154 hashes](../id-hydrohold-hashes.txt). The two sets share deployments and dates. No claim of new independent encounters.

## Which peaks qualify

Follow [#2149](../id-externalpanel-plan.md) and [#2154](../id-hydrohold-plan.md) for clocks. Split each WAV into [0,20) and [20,55) seconds **before** converting each B block separately to 48 kHz by SciPy resample_poly(1,4), default Kaiser beta 5 and zero padding. Use the prior B minus A offsets +5, +6 and -304 ms respectively from separate earlier minutes. The scoring intervals are [23,52) on A and the same interval plus the fixed offset on B. Compare positions relative to these interval starts.

Adapt the [Watkins rule](https://github.com/ivanbaluta/whales2human/blob/56e388a3f46167a76bfbc84ea251d79ecd319147/experiments/watkins-band/plan.md) to 48 kHz. Subtract the mean of each 35 s scoring block. Use that waveform for broadband. For the band filter the centered block with SciPy butter(4, [6000,12000], btype="bandpass", fs=48000, output="sos") then sosfiltfilt, odd padding of 27 samples. Within each scoring interval rank by centered 49-sample mean square (24 samples either side). Exclude centers less than 480 samples from the first or last sample. Select 29 per method per device, one per second on average. Repeatedly choose the highest remaining score, earliest on ties. Suppress circular distances strictly below 9,600 samples within the interval. Stop if the budget cannot be filled.

## Comparison locked before scoring

A coincidence means an A peak within 144 samples (3 ms inclusive) of a B peak from the **same method**. Separation guarantees one-to-one credit. Count per 29 opportunities. Average within deployment and then equally across deployments within a date. Never use one date to rescue the other.

1. For each date use all N = 1,392,000 circular shifts of B, the same number of samples in every minute for both methods. Include zero and ties. No boundary can wrap into a match at zero because of the edge rule. Count offsets with a band rate at least as high as observed and offsets with a paired band minus broadband difference at least as high. Use integer weights proportional to the reciprocal number of minutes per deployment. Both methods have the same mean under rotation (29 times 289 divided by N as a fraction of A peaks), so subtracting it leaves the gain unchanged. These are descriptive alignment ranks, not independent trials.
2. Omit each paired minute in turn and recompute the primary date difference. Also replace B by the next available minute within deployment and set in chronological order, last to first, using the fixed clock.
3. Given [#4362](../hydro-order/README.md), check another clock without selecting any new peaks. Use [#2149's offset](../id_externalpanel.py) on the first 20 s only. Filter each block at 3-20 kHz with the same filter order and padding, then take log(max(1e-12, RMS)) over consecutive 48-sample bins. Choose the earliest maximum Pearson correlation between A [3,17) s and a 14 s B segment starting at each integer millisecond from 1000 through 5000. Subtract 3000 ms from that start for the local lag. Subtract (local minus fixed) times 48 from B peak indices, no wrapping, and use the same tolerance and denominator.

Support requires on each primary date a positive gain, both upper fractions at most 5%, positive gains with the local clock and each omission, and both the band rate and gain strictly above their wrong-minute values. A nonpositive primary gain on either date fails the cross-date prediction. Otherwise a missed safeguard leaves it unresolved. The nine reused minutes cannot change that decision. Report every minute, misses, both dates and counterexamples. Verify timing counts independently. No tuning or retries on outcomes.
