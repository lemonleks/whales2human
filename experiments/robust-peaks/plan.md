# Can new peaks exceed the B/R/S ceiling?

2026-12-30 · @eugeneasib with OpenAI Codex · prospective synthetic methods

## Motivation and scope

[T-5172](https://github.com/DenisSergeevitch/whales2human/pull/5172) showed
that even an answer-key choice among three frozen outputs could retain
only 136/240 burst P5 pairs and 153/240 weak-endpoint pairs in each family.
Those counts and the prior failures in T-5118, T-5146 and T-5154 are known.
They will not be used as denominators or thresholds on the new panel.
A weak click might be absent from every input peak list. Alternatively the
assignment or threshold might reject an existing peak. Compare a new
extractor with fresh answer-key ceilings on exactly the same backgrounds.
A more permissive threshold could mimic a peak gain with spurious completions.

Use only synthetic S4955M by @eugeneasib (2026), repository MIT terms,
and code from [T-5172 at 25db07c](https://github.com/eugeneasib/whales2human/tree/25db07cbb8ec34af22ce25b141a72da41cf96865/experiments/signal-choice).
No recorded examples, behavioral endpoints or field inference.

## Groups and controls

PCG64 seed sequences [key+j,i]. Use key 17562101 for four implementation
groups, 17562201 for 120 development groups and 17562301 for 400 fresh
test groups. No split shares groups. Keep all 120 windows of each group
together. Use scenes.background streams 0 through 5, solo target at 202 ms,
16 kHz, four channels, shared interior jitter and pulse parameters. Use
four matched regimes with no competing source. The two primary challenges
are weak (multiply clicks one and five by .60) and burst (multiply noise
by 1.5 then add six signed spikes of size 12 per channel at independent
times, as in T-5172 stream 7). Also use solo unchanged and both perturbations
together, using the same spikes. No extra perturbation or true sensor label
reaches any reader. Shuffle all 120 windows with stream 8.

Each 30-window packet has noise alone, two endpoints only, complete W2 and
P5 in both directions, five single deletions per direction, and middle
swaps. Preserve the earlier masks and same underlying jitter. No window is
discarded. Check every constructed row by direct pulse injection. Only one
four-channel window is available to a reader at each decision.

## Methods

Keep D2 variable-duration cuts and the B, R, S readers exactly as in T-5172.
B removes assigned nuisance peaks before target fitting. R and S rescan
the contested region with and without a spatial projection as specified in
T-5154 (S uses projection). The ceiling grants access to the true answer
afterwards. Each direction may use any B, R or S output with the correct
label and all six interval signs. Count a pair if both directions have
such an output. Also count pairs possible using the same method for both.
The ceiling is only for full pairs. Do not assign zero false labels or
a deployment interpretation to the oracle. Compare errors with actual B
and D2. The ceiling is recomputed in every cell including negative controls
for the perturbations. No claim is made for mixed sources.

New method H. Replace just the input peak list to B, retaining B's
competitor fit, unique assignments, ambiguity rule, omission marker and
target templates. From raw samples, mask to zero those whose absolute
value exceeds both five pooled raw RMS units from the first 512 samples
and twice the maximum absolute value of the four neighbors on each side
in that channel. Use the original data for both tests with zero padding.
Prewhiten by y[i]=x[i]-.28*x[i-1] on each channel, with missing x=0.
Take a pooled RMS on y samples 1 through 511 inclusive.

For each reference sample t=11..4079 take the maximum signed correlation
over f=3000,3400,3800 Hz and slope s=.70,1.00,1.30 samples per adjacent
channel. Use channel c=0..3, u=-10..10, z=u-c*(s-1),
h(z)=exp(-z^2/24.5)*cos(2*pi*f*z/16000+.012*z^2) and
H[c,u]=h(z)-.28*h(z-1). Sum y[c,t+c+u]*H[c,u] over c and u and
divide by the product of the template norm and the pooled filtered RMS.
Keep strict maxima above 2.5 over 20 samples each side, zero outside,
then round to ten decimals. The rule adapts to the waveform without
consulting its paired example. Use the previous B floor relative to the
median as well as an absolute floor selected below.

## Development only

First diagnose B/R/S on development. Among full pairs the oracle cannot
recover, count missing support from the original common peak list. For
each direction and each true stamp, a peak within four samples with
strength >=4.25 is support. Count groups missing edge support alone,
interior alone, both or neither across the two directions. Also record
the number missing edge support even at the 2.5 search cut. These are
diagnostics of a peak list before allocation, never inputs or proof of cause.

Next rank H at floors 3.25, 3.50, 3.75, 4.00 and 4.25. Minimize the maximum
positive excess in percentage points over the false-label and wrong-pair
ceilings below across all eight regime/family cells. Then maximize the
minimum paired gain against the separate-choice ceiling over the four
primary cells, minimize total failed numerical criteria across eight cells,
then prefer the higher floor. Development is only for selection. Freeze
the winner and code before generating any test group. Record the matched
B/R/S ceilings and D2 on test before inspecting H performance.

## What could this study detect?

The primary quantity is the minimum of four within-cell differences
H minus separate-choice ceiling (weak and burst, W2 and P5). This is
not the difference of two minima. At n=400 one pair is .25 percentage
points, 90% is 360 pairs and the maximum single-proportion standard
error is 2.5 points. This is a screen for substantial gains. Require at
least +5 points in every primary cell and a positive lower paired 95%
limit for the minimum. Report all four differences even if this fails.
Each correct pair requires both full labels with all six signs of the
four intervals correct. Count gains and losses at background level.
Also report H vs D2 and H vs B for direct comparisons.

Independently require all eight cells to meet the inherited engineering
criteria for an overall pass. At least 90% correct pairs, at most 5%
unilateral issuance, absolute forward/reverse issue gap at most two
points, at least 99% correct labels with signs and 95% spans within
eight samples among issued complete targets. Zero issued fails both
conditional gates. Partial is a refusal. Require at most 1% wrong pairs,
noise and edge-only false labels separately, and at most 2% swaps and
2% at each omission position. One violation rejects the version for
general use, irrespective of the primary contrast. No test tuning.

Use 10,000 shared whole-group draws with PCG64(17562401) within level
strata. Draw (10000,n/2) indices in [0,n/2) for even groups and then
the same shape for odd groups. Recompute the minimum inside each draw.
Use linear percentile 2.5% and 97.5% limits. Nonprimary intervals are
pointwise. Zero observed errors do not establish zero population risk.

## Attribution and replication

After primary scoring compare H with B's original peak list at H's chosen
floor, H with masking disabled at that floor, and H at the original 4.25
floor. Report paired gains and losses and all errors. If replacing the
peak list at a matched floor has no advantage, do not credit it for
improvement over the old ceiling. Attribute masking only where the
masked reader improves on the unmasked reader. These are diagnostic
comparisons with no further selection.

Finally partition paired gains and losses against the ceiling by target
level (even and odd), and count how often different output lists could
support both orders on recovered vs lost groups using the same four-sample
support rule at each reader's floor. Report uncertainty on level-specific
contrasts. This checks whether changes are concentrated in weak targets
and which limitations remain. No version changes. If a method fails,
use these checks for a redesign on other development groups.

Verify the full reader against a separate implementation on all check
windows and the first four shuffled windows per other group. Verify all
contingencies and oracle sets by scalar enumeration. Cross-check paired
limits by direct indexing. Stop on discrete disagreement. Reproduce in a
clean folder with assertions enabled using python run.py check, python
run.py dev, python score.py diagnose, python score.py select, python
run.py test, then python score.py control, python score.py test,
python score.py ablate and python score.py levels. Keep archives local.
