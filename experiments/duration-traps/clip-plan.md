# Could either duration match be the requested sound?

31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

Local plan before decoding either candidate. Files were downloaded and SHA-256 and 44-byte metadata checked. These checks are exploratory because clips were chosen by duration and previous audits inspected these releases.

The DSWP/WhAM release a2e5d6dd02fc60343e1288c33314e14e8b7aa5be and its mirror have the same 1501 WAV LFS digests. Among the 1282 outside 1204–1422 we screened canonical PCM sizes at 44100 Hz mono or stereo, 48000 or 96000 stereo. T-748's rule demands length equal to coda duration +1 s to within two sample frames. We compared S19A lines 2163–2166, 2451–2453 and S01 dialogue lines 2486–2487. Only two file candidates. The other 219 have a separate audit.

- 1495.wav, 48000 Hz stereo 16-bit, 111436 frames, SHA-256 25520bbbbcbf96e922bb94a8370e7fd1d6fc2facc797ccd9c3be5d92893438aa. Length agrees to 0.4 sample with 15-click S01 2486. Among S01, S19A and DominicaCodas only that row passes. No inferred T-1011 or Zer0dot date. T-1011 warns most 48 kHz clips in the earlier numbered block do not contain the expected clicks.
- 246.wav, 44100 Hz mono 16-bit, 99821 frames, SHA-256 43d5bdbbecbc78fff8cfa397b63d16c151d25f921401acb2ae3dbda791ffd907. S19A 2166 (coda 7122, 15 clicks) competes with S19A 2035 (6981, 5) and T-1011 and Zer0dot's 2005 assignment DominicaCodas line 856 (855, 5).

**Detector.** Subtract the mean in each channel, retain 2–18 kHz by a real Fourier transform with linear gain ramps to zero at 1.5 and 20 kHz. Form RMS in an odd window with half-width rounded to 0.1 ms. Keep local maxima above both six times the median RMS and 5% of the largest RMS. Greedily retain the loudest and suppress others within 4 ms. Primary stereo series uses the greater RMS of the two channels at each sample. Inspect each channel separately. Sensitivity uses three times median and 2% of maximum.

**Score.** Cumulative sums of the first n−1 ICI values start at 0.5 s. Count hits within ±2 ms, optimizing continuous common translation within ±5 ms at unit speed. Free search may place the first click anywhere in the file if the entire series fits, trying multipliers 0.99 through 1.01 in steps of 0.0025. Maximize hits by sweeping interval endpoints. The marks must be separated by more than twice the tolerance. Also report ±1 and ±5 ms sensitivities, the exact nominal placement, the best reversal and 999 random gap permutations, preserving duration and endpoints. Use PCG64 seed 20261231 separately for each template. These are comparisons on selected clips.

Call a 15-click candidate promising only with ≥12 constrained primary hits, ≥10 per channel and a fitted score strictly above reversal and the 99th percentile (order statistic 990) of the fitted permutations. A free-only match reaching these margins could justify follow-up. For short templates require all five constrained hits to describe a fit. Only 24 orders exist, so no percentile gate. No result can identify a caller, recipient, path, or date by itself.

**Controls.** On the local sw061b S07 clips 1204–1213, check S19A lines 2–11 at 120 kHz with the primary constrained rule. Require ≥8 of 10 to recover ≥80% of their marks for a strong negative comparison. This checks detection elsewhere without guaranteeing 48 kHz sensitivity. Include synthetic 15-click broadband impulses at 48 kHz and a silent control. Report all results regardless of outcome.
