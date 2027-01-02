# What one FLAC alone can certify

[certify.py](certify.py) requires a SHA-checked native file, its zero-based peak frame and two proposed lists of channel delays. No angular calibration, second recorder, fitting within a time history, detector, other input tables or scientific computing routines enter the decision. Choosing those lists used earlier data. Accepting them as physically correct directions is unnecessary to check the residual comparison.

## Exact problem

Use 192 consecutive frames from t−96 through t+95 on four channels, as signed PCM24 integers. Use a symmetric Tukey taper of fraction 1/2. For sample j at edge distance d = min(j,191−j), the weight is one for 4d ≥ 191 and (1−cos(4πd/191))/2 otherwise. The positive DFT bins 24 to 86 span 2000 to 7166⅔ Hz at 16 kHz. Let Yᵢₖ denote these 4 × 63 complex measurements, E their total squared modulus, and ωₖ=2πk/192. A single front is any matrix

    Pᵢₖ = bₖ gᵢ exp(−i ωₖ τᵢ)

with arbitrary complex bₖ, arbitrary complex frequency-independent gᵢ, and independent unbounded real delays τᵢ. Normalize Σ|gᵢ|²=1 without loss. At fixed g and τ the best fitted energy equals the sum over bins of squared projections onto the corresponding unit vector. On expansion this cannot exceed vᵀGv, where vᵢ=|gᵢ|, the diagonal of G majorizes the channel energies, and

    Gᵢⱼ ≥ sup_u |Σₖ conj(Yᵢₖ) Yⱼₖ exp(i ωₖ u)|.

The matrix entries are nonnegative, and treating the pair delays separately relaxes their joint consistency. Thus the normalized residual of every single front is ≥ 1−λmax(G)/E. If w is any strictly positive vector and Gw ≤ U w componentwise, λmax(G) ≤ U by the row-sum bound for the similar matrix diag(w)⁻¹G diag(w). The certificate chooses w by a few positive integer iterations. The final inequality is exact for any such choice and requires no convergence test.

For the comparison two-front model, take the two explicit delay vectors in [events.tsv](tables/events.tsv), in thousandths of a sample. Each front has unit gain at every microphone and its own arbitrary complex spectrum. The proposed delays come from the frozen directions and nominal arms at 1500 m/s rounded to 0.001 sample. For each bin the verifier selects two rational amplitudes using approximate normal equations and explicitly evaluates their residual with error bounds. Any amplitudes are valid for this existence claim. The ratio upper bound uses a lower bound for E. A strict improvement follows whenever the upper bound is less than the one-front lower bound. All three-channel subsets are verified again with their own denominators and refitted amplitudes, retaining the same delay vectors.

## Integer checks

All calculations after decoding are Python integer or rational operations. The trusted input is libsndfile's signed integer PCM output, checked for expected size, format and alignment. The constants are P=10³⁶, Q=10²⁴.

1. Bound π by Machin's identity 16 atan(1/5)−4 atan(1/239), summing 36 alternating terms and enclosing the remainder by the next term. This certifies the stored floor of Pπ and π < 22/7. Reduce turns to [−1/2,1/2] and floor the scaled phase. Absolute angle error is ≤2/P. The computed magnitude of this angle is <4. Expand the complex exponential through order 48. Each floor introduces <1/P error. Its subsequent amplification in the sum is below exp(4)<55 by the factorial denominators. The Taylor remainder is at most 4⁴⁹/49!<10⁻³² by the integral remainder on the real axis. Converting both components down to scale Q gives complex error <4 in those units.
2. The integer taper at scale Q has error <3. Multiplication by the approximate complex root gives error <10Q per unit input at scale Q². Therefore each DFT entry is enclosed by an integer complex centre and radius eᵢ=10Q Σⱼ|xᵢⱼ|. Each cross product has error at most eᵢ(|Ỹⱼ|+eⱼ)+eⱼ|Ỹᵢ| using the integer centres. Integer square roots rounded upwards bound the moduli. Sum these errors for each channel pair, using both directions of error on the diagonal. Their lower diagonal sum is a positive lower bound for E on the same scale Q⁴.
3. For each off-diagonal entry first treat the integer product centres zₖ as exact. Shift the carrier to bin 55, which preserves the polynomial's modulus. Sample the full 192-frame period at step h=1/16. The continuous maximum is at most the largest grid modulus plus

       h² Σₖ |zₖ| (2π(k−55)/192)² / 8.

   This is the linear interpolation error bound for the complex polynomial, obtained by integrating the second derivative against the interpolation kernel. Interpolated magnitude is at most the larger endpoint magnitude. Include both the complex-root grid error and the product-centre uncertainties above. The triangle bound Σ|zₖ| on the grid polynomial is also valid. Take the smaller upper bound before adding product uncertainties. This covers **all** real delays, including fractional delays with maxima between grid points.
4. For the two-wave fit, coefficient integers r,s are in units Q, so the two predicted products are in units Q². Add eᵢ + 4(|r|+|s|) to the modulus of each residual before squaring. This covers the DFT and both steering errors. Round the reported one-front lower and two-front upper bounds outwards to millionths of squared energy. The final column is the worst lower bound on improvement among the four possible triples, rounded down separately.

## Limits

This concerns the specified finite tapered spectra. A common time window generally does not commute with a physical delay. Even a source with one launch may have multiple paths, frequency-dependent directivity, unequal microphone filters or an incident waveform continuing outside the aperture. No arbitrary bandlimited waveform over an infinite time series is ruled out by a finite sample argument. A multi-channel filter with unconstrained gains at each bin fits any one observation. The three-channel comparisons show that discarding one arbitrary channel still leaves a residual advantage. They do not prove that the remaining channels have a common ideal response, that the two reconstructed spectra are unique, or that different animals produced them.
