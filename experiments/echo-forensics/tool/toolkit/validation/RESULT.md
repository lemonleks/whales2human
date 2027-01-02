# Echo 0.6 validation

**Use calibration only after a local holdout check.** Both prospective gates passed, but calibration made 17 campaigns worse. The pulse test passed on simulated signals and returned no estimates on the new field recordings. Neither result establishes whale length or position accuracy. This is an exploratory tool submission for independent review. The local plan was imported into Git after scoring. See the [source ledger](../../../../../SOURCES.md#s4997-echo-validation) for provenance and terms.

[Plan](PLAN.md) and [digest](PLAN.sha256) record the thresholds used before examining fresh outcomes. There is no external timestamp. The position experiment below was added after the timing results. [Paired comparison](SAVEWHALES.md) remains unscored.

## 1. Direct-path timing

The [MYGI and TOS2 archive](https://doi.org/10.5281/zenodo.3993912) and [SAGA sample](https://github.com/s-watanabe-jhod/garpos/tree/062b30c6267c73d65759f7c845ba7df30e405ffb/sample) contain active, two-way acoustic surveys in Japan. We used initial geometry and the supplied travel times. We rotated the antenna offset into local east, north and up at transmission and reception separately. The clock split held back all ties at the first quartile. Of 305,002 rows, 0 flagged and 0 invalid, 76,228 fit the models and 228,774 tested them. No postfit residuals were used.

Each entry below is the median across campaigns of the median absolute timing error on later transmissions, in ms. Each fit uses only the early part of that campaign. Wins count campaigns where the fitted profile beats the unchanged profile.

| Site | Later shots | 1500 m/s | Fitted constant | Supplied profile | Fitted profile | Wins |
|---|---:|---:|---:|---:|---:|---:|
| MYGI | 113,140 | 38.810 | 0.350 | 0.573 | 0.338 | 22/33 |
| TOS2 | 110,613 | 15.879 | 0.287 | 0.499 | 0.314 | 25/31 |
| SAGA | 5,021 | 19.170 | 0.313 | 0.688 | 0.304 | 2/2 |
| All | 228,774 | 25.559 | 0.339 | 0.543 | 0.330 | 49/66 |

Median campaign 90th percentiles in the same order were 31.572, 0.742, 1.030 and 0.758 ms. A fitted constant was competitive, especially at TOS2. SAGA has only two campaigns. [Campaign rows](campaigns.csv) include both scale factors and both error statistics.

The estimator multiplies every speed by the median of predicted divided by observed time. This preserves ray geometry. The direct solver uses midpoint layers at most 10 m thick and a Snell parameter search. A common multiplier cannot correct profile shape, currents or time variation. Clock errors and uncertain initial coordinates can masquerade as a speed correction. Source profiles may draw on observations spanning the campaign. This tests later shots given the supplied profile, without establishing real-time availability. Repeated shots share paths and campaigns share sites.

## 2. Within-click spacing

[Simulations](simulated.csv) used 24 noisy clicks per group. Of 200 groups with copies, 187 passed and were within 0.15 ms, and 13 received no estimate. One of 200 no-copy controls passed. The synthetic copies share a waveform, a much simpler case than real multipath. The two measurements use the same waveform and can share biases.

The comparison uses unadjusted speed as the baseline. The independent [review of #4997](https://github.com/DenisSergeevitch/whales2human/pull/4997) also tried a common factor from the other 65 campaigns after seeing the result. It reported 0.306 ms versus 0.330 ms for the campaign’s own fit, winning 40/66 comparisons (sign test p = 0.11). The observed improvement over fixed speed therefore does not establish a need for local calibration. This exploratory comparison can use later campaigns and is unsuitable as a prospective test.

[Field rows](field.csv) come from two five-minute files in the [HYDRO repository](https://github.com/Adam-Blf/sperm-whale-click-detection/tree/94102486b02ee1109b490d6717c28f5197ae17f9). Across 20 blocks, 12 failed envelope agreement, two failed odd/even agreement and six had too few clicks. These are automated peak groups. Caller purity, spacing truth, provenance relative to earlier collections and independence between channels are unknown. Zero accepted blocks cannot establish a false positive rate. Diagnostic peaks on rejected rows must not be reported as estimates.

#### Reproducing the field decisions at 48 kHz

1. In [pulses.py](pulses.py), filter channel one over the whole file with SciPy `butter(4, [3000, 20000], fs=48000, btype="bandpass", output="sos")` and `sosfiltfilt` defaults. Find peaks of absolute amplitude at least 12 times its file median and 1,440 samples apart. Within each half-open 30 s block keep the 60 strongest. Reject any whose ±50 ms controls lie within 20 ms inclusive of **any** file peak. Do not refill. Sort by time.
2. [ipi.rs](../../src/ipi.rs) uses raw 768-sample rectangles starting 144 samples before each detection and each control. Drop incomplete triplets or overlapping controls. Zero-pad to 2,048, take FFT bins 0–1,023 and inverse-transform the natural log of power floored at 1e−30. Use the magnitude of this 1,024-point inverse. For sample lags 96 through 479 average bins floor(lag/2) and ceil(lag/2). Sum these magnitudes over usable clicks, also separately for alternating clicks and each control. No level normalization of cepstra.
3. For the envelope only, [signal.rs](../../src/signal.rs) runs high-pass 3 kHz then low-pass 20 kHz at each Q (0.541196 then 1.306563), forward then backward without padding. Normalize analytic magnitude to its maximum in samples 72 through 216 and measure lags relative to that maximum. Use the upper median at each lag. Take the last maximum in each curve. Require 12 usable clicks, envelope and both alternating peaks within 0.15 ms of the overall peak, and both control peaks outside that tolerance. The independent reviewer found decisions sensitive to implementation. These abstentions describe this exact pipeline.

[Development replay](development.csv) kept 12 of 26 Bahamas groups. Nine also had a prior estimate, seven within 0.15 ms. A5 gave 3.33 ms against 4.56 ms previously. One group failed the shifted control. All 89 S07 calls fell below the 12-click requirement, with at most ten per call. No calls were pooled. Prior estimates are comparisons only. A blinded set with independently measured periods and genuine clutter is needed before interpreting size.

## 3. Exploratory Japan position check

Each station was excluded from its own speed fit. We used early observations at other stations, then selected 15 evenly spaced later shots at the target and formed five disjoint triples spanning the three thirds. A known-depth solver starts with circle differences at the vessel midpoints and minimizes round-trip distance residuals using both vessel positions. The profile variants update effective path speeds from the ray model, starting at the fitted constant solution. The target horizontal coordinates serve as reference. Station membership, depth and initial survey geometry are supplied.

Of 1,435 triples, 86 failed the constant comparison (geometry condition number over 100 or fit failure), and nine more failed the joint profile iteration limit of six updates to 0.1 mm coordinate tolerance. [All rows](regional.csv) include blank failures. For 1,340 complete comparisons, horizontal distance from the initial coordinates in metres was as follows.

| Model | Median | 90th percentile |
|---|---:|---:|
| Fixed 1500 m/s | 47.913 | 96.056 |
| Fitted constant | 0.841 | 2.621 |
| Supplied profile | 1.126 | 2.687 |
| Fitted profile | 0.821 | 2.573 |

At MYGI the profile 90th percentile rose from 2.94 to 3.27 m. Initial station coordinates have uncertainty. These are correlated repeat surveys of stationary targets. The solver uses known travel times and depths. It does not exercise passive click association or Echo's three-receiver place command. Our [Norway comparison](../../../../echo-toolbox/check_place.py) still needs an independent whale track in another region.

## Reproduce

Run from experiments/echo-forensics/tool in a disposable checkout. Scripts overwrite their own derived CSVs. Use git diff to compare regenerated tables, allowing for CSV line endings. The recount uses standard Python. Full replay used Python 3.13.18, NumPy 2.6.0, SciPy 1.18.1 and SoundFile 0.14.0. Inputs are obtained separately under their source terms. Use the linked commits, extract initcfg and obsdata from GNSS-A_data_200820.tar.gz (archive MD5 313c55000383eaa35f3bfc9d4357ca6e, SHA-256 `24c4895b37be73dc29bd89ddb5294ec01dd2865ffcdbafe0d0074822c24c391c` reported by the independent recount on [#4997](https://github.com/DenisSergeevitch/whales2human/pull/4997)), and keep the two WAVs in the HYDRO checkout. The script checks both audio hashes.

```sh
cargo build --release --locked
python3 toolkit/validation/verify.py
python3 toolkit/validation/surveys.py /path/to/garpos/sample /path/to/GNSS-A_data_200820
python3 toolkit/validation/regional.py /path/to/garpos/sample /path/to/GNSS-A_data_200820
python3 toolkit/validation/pulses.py /path/to/sperm-whale-click-detection
python3 toolkit/validation/verify.py
```

Omit the pulse argument for simulations alone. The optional development.py requires local AUTEC cache, prior group tables and linked S07 library files. The original audio and private worksheets are excluded. A recount checks consistency of the tables. A fresh replay tests the implementation. Small floating-point differences are possible across platforms.
