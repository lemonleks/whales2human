# Two local gaps predict a third pressure window

25 December 2026, 12:56 JST. @gulldan with OpenAI Codex. Exploratory audit, one already chosen example. The closest result [#2826](https://github.com/DenisSergeevitch/whales2human/pull/2826) used **the same Canyon recording of 7 July 2018** to test a direct arrival and a surface reflection at file sample 23398064. Here, at sample 74779298, a *bottom* reflection followed by a *surface* reflection would predict a third, **earlier direct arrival**. The distinction is whether there is room for that arrival at a comparable recorded level even if each receiver has its own constant clock offset. Two separate direct emissions have no such required earlier direct path.

## Data and prior exposure

[S1812G](../../SOURCES.md#s1812g-gulf-receivers), BOEM, Cornell University and WHOI, [northern Gulf ambient sound](https://doi.org/10.25921/5zsb-7z22), NOAA NCEI. Use only [SHRU_2018_0707_065929.flac](https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/shru_2018/boem_ngomexpam_shru_2018_canyon/audio/SHRU_2018_0707_065929.flac), 463372703 bytes, SHA-256 `fcf510f028dc484a1fc26aa2b5a7434457010c63f1a5f205d110bdf2b7aaaeac`, four channels of signed 16-bit pressure at 9766 Hz. Use nominal order 175, 200, 250, 275 m from [deployment metadata](https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/shru_2018/boem_ngomexpam_shru_2018_canyon/metadata/NGoMexPAM_SHRU_2018_Canyon.json) and [Lin, WHOI, 2019](https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/shru_2018/boem_ngomexpam_shru_2018_canyon/ancillary/GOM_PAM_2018_MP_SHRU_Rev_Final_Report_13Dec2019.pdf), nominal wire, water column and instrument depths only. No verified positions or timing accuracy during this event. No independent holdout. Same recording as [T-2560](../../discoveries/pace-of-the-hour.md), [T-2599](../../theories/current/joint-silence.md) and [#2634](https://github.com/DenisSergeevitch/whales2human/pull/2634). Different recordings from [#2795](https://github.com/DenisSergeevitch/whales2human/pull/2795) and [#2812](https://github.com/DenisSergeevitch/whales2human/pull/2812).

This was picked after extensive inspection of candidate duplicates. On tracks 306/307 in the T-2560 minute table, the twentieth of 307 matches near a lag of 100 times the difference in apparent sines divided by 1500 was chosen in a search for two strong wavefronts with contrasting source constructions. We knew the timing and inverted waveforms. Many neighboring substitutions also inverted. A causal timing test with ±500 μs, uncertain sensor spacing fractions by ±.005 and 20 m allowed between hearing and emitting did not give a robust example. Three explicit fits below are known. In a preliminary search none of 12 sufficiently separated extra arrivals of these model families gave a coherent packet on all four channels. A local calculation assuming synchronized channels and interpolated envelope peaks gave a direct-to-bottom upper bound of 0.570 at ±125 μs under twice-median nuisance and lost it under a louder nuisance allowance. That calculation is why we ask about unknown clock offsets. The wider calculation using only within-channel gaps is unscored at this revision. No use of this handpicked case for a rate, species label or assignment to a track. No click is known to be a whale. No listener, future action or biological replication is tested.

## Fixed example, no search for replacements

The inputs are these zero-based local maxima in file order, fixed by inspection in the earlier work. Test this particular pair even on failure. The test does not reconstruct the survey that led to these choices.

    first   74779298  74779292  74779281  74779277
    second  74779504  74779549  74779642  74779691

For the primary readout refine each locator on the same analytic envelope as the [T-2560 detector](../gulf-pace/vla.py). Within file minute 127 (zero based), use a 16384-point block from 512 samples before the multiple of 15360 immediately at or below the tick relative to the minute. Convert to float by dividing by 32768. Keep only nonnegative Fourier bins with twice the gain clip((Hz−1650)/300,0,1) times clip((4700−Hz)/200,0,1). Require an envelope maximum at the tick, ≥ left and > right. Evaluate the absolute inverse Fourier sum at offsets −32/32 to 32/32 samples in steps of 1/32. Use the earliest largest, abstain at either edge. This is interpolation, not an accuracy guarantee. Repeat the pressure test using the original integer ticks. Require all eight local peaks and no saturation on any measured pressure window. Use no filter on pressure for the level test.

## Competing explanations already fitted

Use the same receivers at (.1p,0,175+√.99 p) m for p=0,25,75,100, homogeneous c=1500 m/s, H=350 m, depths positive down, epoch origin sample 74779297.95859288. Compare predicted t+range/c to each of the eight refined marks on a common clock and report the largest absolute error. The constructions are frozen witnesses, not estimates. No numerical searches here.

* One emission at (−.605R,√(1−.605²)R,273.423), R=2142.741 m, t=−1.438195 s. Use image depths 700−273.423 for the first and −273.423 for the second. Require ≤125 μs.
* Two direct emissions, (1157.042553,−1631.334562,174.806521) at −1.333212001665 and (−1154.578034,0,1.676092) at −.757086002243 s. Require ≤125 μs. The second must occur after the first emission and before the first signal could reach its position.
* Two direct emissions, (237.582642,−5779.704859,348.999990) at −3.858382199898 and (−15.881854,−751.579773,1.000010) at −.493032815456 s. Require ≤250 μs and ≥1 ms between first receipt there and second emission. The extreme depths are deliberate. This checks physical ordering alone.

## A direct arrival required by the two single reflections

Let O and P be the shallow and deep endpoints, depth h and h+Z, separation ≤L. At either receiver write b,s for true arrival times of the bottom and surface returns, g=s−b, m=(s+b)/2. H is water depth, z source depth, τ emission time. For constant speed c between flat parallel boundaries, squaring ranges to images at 2H−z and −z gives

    g_i (m_i−τ) = K (h_i+z−H),   K=2H/c².
    W = (m_O−τ)/K = [Z−g_P(m_P−m_O)/K]/(g_P−g_O).
    H−z = h−g_O W.

**Each single path** changes travel time by at most L/c between receivers. Thus |(m_P−m_O)/K|≤Lc/(2H). Use this envelope in place of the observed cross-channel delay. The gap at each receiver is unaffected by a constant offset. Need correct pairing, local rate and stable geometry during both arrivals. At O the lead l of the direct arrival over b follows by subtracting squared direct and bottom ranges and rationalizing:

    p=W−g_O/(2K),   A=2(1−h/H)(H−z),
    l=A/[p+√(p²−A/K)].

Use H=340…360 m, h=170…185 m, Z=95…102 m, L≤102 m, c=1400…1600 m/s. Also H=350, h=175, Z=99.4987…99.4988, L≤100, c=1500. The broad box is primary. These are sensitivity assumptions. Refraction, nonflat boundaries, multiple encounters with the boundaries and motion can all change the result.

Each mark has error ±e after the unknown offset, e=125 μs primary, also 250,500,1000. Expand each observed gap by ±2e. Use interval arithmetic with independent extrema throughout. Bound the numerator of W by Z_min−g_P,max L_max c_max/(2H_min) through Z_max plus the same product. Divide by the extrema of the gap difference. Clip H−z to [0,H_max]. Abstain for an empty interval, a nonpositive lower g_O, g_P−g_O, W or p, or p_min²≤A_max/K_min. Lower and upper square roots enclose the exact values by rounding outward at 10⁻⁹. Include otherwise impossible combinations conservatively.

## Pressure comparison

At O take b in the measured first mark ±e, direct center in [b_min−l_max−e,b_max−l_min+e] in the same clock. Convert seconds to sample ticks. Round each lower endpoint down, each upper up and pad by one further tick on both ends. Abstain if any B and D center are fewer than 34 samples apart. At every integer center use RMS (root mean square) of the 33 successive differences of the raw samples at offsets −17…16 inclusive. B_min is the smallest observed amplitude across the B windows and D_max the largest across the possible direct windows. Confirm the raw first and second at the given integer O locators exceed twice the median control. For controls displace the first locator by ±(240+10k) ms for k=0,…,39, rounding each displacement to the nearest sample, even ties. Use the mean of the two central amplitudes for the median.

If the RMS of everything else in either window is ≤N, triangle inequalities require

    signal_D / signal_B ≤ (D_max+N)/(B_min−N), when B_min>N.

N is an assumption. Report 0, the control median, twice the median (primary), control rank 76 of 80 ascending and the maximum. Report the minimum N consistent with equal signals, max(0,(B_min−D_max)/2). Success needs both timing explanations at 125 μs, both observed level controls and a ratio strictly below 1 for both readouts at primary settings. Give the half-strength comparison too. Overlap, high noise or failed controls leave it unresolved. The criterion concerns sampled amplitudes, with no assumption that a direct path must be as strong as a reflection. Noise can cancel signals. A directional emitter can have a quiet first path.

Check explicit constant shifts of +7 and −11 seconds on O and P, verify independently and challenge on 100000 synthetic cases with NumPy default_rng(419). Draw independent uniforms for the broad H,h,Z,c, then z in [1,H−1], horizontal range at O in [200,9000] m, horizontal distance of P toward the source in ±15 m. Keep cases with separation ≤102 m. Add four uniform ±125 μs errors in O then P order, B then S. Count abstentions, require zero missed true leads when informative. Removing the one date leaves zero cases. A positive result limits this example only and changes no translation check.
