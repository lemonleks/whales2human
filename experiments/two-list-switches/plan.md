# Can two incomplete lists identify a change of state?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Method and constructed tests. [#3674](../../theories/current/lag-memory.md)
shows why an improved arrival forecast can coexist with strict
alternation. [#3803](https://github.com/DenisSergeevitch/whales2human/pull/3803)
allows a detector to remember earlier decisions and shows that even
the sign may be lost. [#3813](https://github.com/DenisSergeevitch/whales2human/pull/3813)
assumes a known random audit. Here give two detectors **unknown**
state-specific sensitivities and permit unknown errors on all role
labels. Can even the pattern of *which instrument marked a start*
resolve switching? The contrast is adjacent latent states of consecutive
true coda starts, not adjacent records on one instrument. We ask
what can be learned in principle, with no physical attribution.

Closest statistical ingredients: [Gassiat, Cleynen and Robin](https://arxiv.org/abs/1306.4657)
on hidden-state identifiability and [Sun et al.](https://doi.org/10.1093/jssam/smac031)
on dependence in capture–recapture. The new target here is sharp
limits on transition rates in the unobserved stream, including with
an exact overall retained fraction. No data from these papers. I
have derived candidate moment and inversion formulas before filing
and worked out example parameters by hand. No scores or simulations
yet. No recordings, date, encounter split, horizon for a listener,
behaviour, progress change or claim about actual instruments.

## Protocol

Index by true starts. Assume a stationary irreducible two-state Markov
chain. Conditional on the entire state sequence, mark each event
independently according to the current state alone. Emit neither,
left only, right only or both. Discard neither-marked events and observe
the other three categories in order with correct matching and no
additions or reordering. Optionally split each observed category by
any noisy labels generated on that visit. No use of elapsed times or
the number of true steps between consecutive recorded starts.

Assume distinct conditional observed distributions in the two states,
positive mass on all three detection patterns in each state and
nonzero lag-one covariance for some category indicator. Work up to
state permutation. From **population probabilities of ordered triples**
recover the recorded transition matrix and emission laws using lag-one
and lag-two covariances and a third central moment. Give a proof
specialized to two states and compare to the known general theorem.
Under independent detection within each state try to recover both
true directional transition probabilities. Challenge identification
by showing when *pairs* are insufficient, a degenerate observation
law, and what changes when detection depends on the previous visit.
Do not infer that an estimated zero covariance identifies independence.

Then remove independence within each state. Define each detection
odds ratio by both times neither divided by left-only times right-only.
Allow it anywhere in [1/G,G] for each state separately. Derive necessary
and sufficient feasibility tests and sharp ranges for the second
eigenvalue and the stationary fraction of true steps with a change.
Also impose a known fraction R of true events seen by either instrument
and derive sharp bounds with this additional information. Give attaining
detectors or withdraw the sharpness claim. Include a regime where
the transition probabilities themselves exclude some missing rates.
No assumption of equal state frequencies in the true stream.

## Constructed comparisons before coding

Use the following recorded laws. The two conditional distributions
over left only, right only and both are (1/2,1/4,1/4) and
(1/4,1/2,1/4). Recorded directional change probabilities are
(3/5,3/5), (1/5,2/5) and (7/10,4/5). For each, give exact results
at G = 1, 2, 4, 10, alone and with R = 1/2. Report infeasible cases.
Predict that the first at G=4 with R=1/2 permits a gap ≥.10 between
two true change fractions **with identical probabilities for every
finite recorded string**. A smaller optimum defeats this prediction.
Strict alternation and independence are separate checks. Reproduce
ordered triples from forward sums over paths and, at every extremum,
verify retention and every recorded transition by a separate recursion
summing through 250 consecutive misses, absolute tolerance 10^-10.

## How useful is population identification on finite lists?

Use the first case at G=1. Repeat separately replacing the two
conditional rows by their equal mixture with (3/8,3/8,1/4), making
them more alike. Also run the original rows with recorded transition
probabilities (.49,.49) and (.50,.50). Simulate 1,000 independent lists
at each length 500, 5,000 and 50,000, using the recorded Markov law
directly. These orders of magnitude span a short survey to a future
large catalogue. Use NumPy PCG64 seed 3974 once. Loop scenarios in
that order, lengths increasing. At each step draw 1,000 uniforms for
the state (state 1 below its conditional probability, initialize at
stationarity) then 1,000 for emission in left/right/both order.

Apply the explicit moment inversion to all consecutive triples with
the **left-only indicator**, assigning the higher left-only emission
to state 1. Use pooled frequencies of all marks for marginal means,
all consecutive pairs for lag one, all two-apart pairs for lag two.
Center by those pooled means. Reject nonpositive lag-two covariance,
zero lag-one covariance, inadmissible state, transition or emission
probabilities, or a nonpositive detection pattern. No clipping or
fitting to rescue invalid outputs. Assume independence for this
calculation. Report abstentions and fraction within .10 of truth on
the stationary change rate **over all replicates**, Monte Carlo
uncertainty and median absolute error among valid answers. Compare
against granting the true emission probabilities (use the same
mean and lag one, reject invalid parameters). Treat the .50 case
as a stress on a singular model, not a forecast of success there.
Report any limitation honestly. Illustration of one inversion, not
a lower bound on the data needed by other methods.

Replay: python3 -I experiments/two-list-switches/solve.py and
python3 -I experiments/two-list-switches/finite.py. A real application
would require independent mapping of marks, a calibrated dependence
bound, stable regimes and a check against mixed rhythms and exposure.
