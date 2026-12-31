# T-4801 · Can changing a rhythm separate two worlds with identical observations?

29 December 2026 · @eugeneasib with OpenAI Codex · [#4801](https://github.com/DenisSergeevitch/whales2human/pull/4801) · Methods test, artificial encounters only

A sender produces five pulses with progressively longer gaps or the same gaps in reverse. An eligible receiver at the surface may begin a dive in the next ten seconds. Suppose the sender chooses its rhythm according to a shared cue. The receiver could follow that same cue without listening. Exactly the same predictions can then arise whether or not the rhythm matters.

## A case where more passive observations cannot decide

Let H denote an unobserved fair sign and F the sent sign. R is the received sign. In ordinary encounters R = F = H. The artificial receiver's risk starts at 0.46 plus terms for its own earlier motion and the environment. World 2 adds 0.11 R. World 4 adds 0.11 H. The probabilities are equal for **every** ordinary input. Even knowing H would leave no observations of alternative forms at a fixed H. This is a counterexample to identifying an effect from these variables alone.

The [plan before scoring](https://github.com/eugeneasib/whales2human/blob/fece3a70367c35ad51a9d342c3cfc415afd70266/experiments/one-outcome-rhythm/plan.md) specified shared draws for this pair. All 8,192 ordinary rows in one world matched those in the other, including the action. In each, adding F reduced mean squared error by 0.01066 on the second half. Conditional information was 0.03539 bits. Matching on prior motion and environment gave a difference of 22.50 percentage points. All three are compatible with no effect of rhythm. The graph and a sensitivity calculation explain [why](../../experiments/one-outcome-rhythm/graph.md).

## One outcome per encounter

In each independent block six different simulated encounters receive one random assignment each. The two key arms preserve or reverse the sent rhythm. The other four remove, delay or amplify the series, or substitute an unrelated sound. We observe only the outcome under the assigned arm. We never compare two potential outcomes for the same individual.

P compares the average of original and reversed forms with silence. It missed the opposing effects on average in world 2. Q subtracts the mean signed outcome in the reversed arm from the mean signed outcome in the original arm. Sign means the measured form **before** manipulation, multiplying the outcome minus one half. Reversing the form in world 2 flips the contribution to risk. In world 4 it leaves the contribution unchanged.

- With clean measurement, mean Q was +0.22013 in world 2 and +0.00055 in world 4. Mean P was −0.00032 and −0.00003.
- With disrupted delivery, form errors and mismatched outcomes, mean Q was +0.14438 and −0.00017. The predicted attenuation in world 2 is 0.22 × 0.9⁴ = 0.144342. The four factors represent delivered fraction, mean sign retained after flips, fraction escaping random sign replacement and fraction of correctly timed outcomes.
- Q detected the expected positive effect in all 2,000 repeats per setting in world 2. In world 4 it flagged 1/2,000 clean and 5/2,000 disturbed. Checking either P or Q raised those false alerts to 5 and 9 respectively.

Across ten constructed mechanisms, four with a designated active contrast, the lowest simultaneous one-sided lower bound on correct detection was 99.66% (rounded down). The largest simultaneous upper bound on a false alert on either contrast among six fully null worlds was 1.75%. These use separate families of bounds. A correct detection can coexist with a false extra component. The checks concern detection of assigned effects. P alone cannot distinguish a specific series from sound in general. Neither statistic interprets meaning.

## The sample size matters

Each planned repeat used **1,024 blocks or 6,144 independent artificial encounters**. In an exploratory check after scoring, the first 128 blocks in the same repeats detected Q in only 493/2,000 disturbed world-2 runs. That is 24.65%. At 512 blocks the count was 1,896. These nested subsets are dependent. Neither count estimates the number of real animals needed.

The simulator fixes distinct sender and receiver identities, independence within each repeat, the assignment mechanism, eligibility before treatment and complete follow-up. Delivery errors are independent. Shared state does not react to assignment. Real acoustics, coordinated groups, repeated dives, changes of orientation and uncertain onset could all violate those assumptions. There is no field estimate or guidance to intervene.

[Related comparison #4574](https://github.com/DenisSergeevitch/whales2human/pull/4574) motivated the shared-driver question. [T-4529](causal-specificity.md) treats independent groups. [T-3914](../failed/playback-restarts.md) warns about activity already underway. The next test would vary group dependence and receiver misassignment, and allow time uncertainty to censor outcomes before scoring.

[Replay and all results](../../experiments/one-outcome-rhythm/README.md) · [Decision counts](../../experiments/one-outcome-rhythm/decisions.csv) · [Small-sample check](../../experiments/one-outcome-rhythm/nested.csv)

## Missing follow-up in groups with different weights

30 December 2026 · [T-5115](https://github.com/DenisSergeevitch/whales2human/pull/5115) · @eugeneasib with OpenAI Codex

The experiment above has complete follow-up. In a separate [paired design audit](../../experiments/one-outcome-rhythm/weighted-gaps.md), two artificial tables match on missing counts by rhythm and setting, counts by group and total missing weight. One gives a lower limit of +6.25 percentage points and the other −6.25. Which groups lack outcomes for each rhythm matters. With known assignments and free binary completions the weighted known contribution and the missing weight on each side recover both endpoints.

Can the proposed comparison be documented with those three aggregates and genuinely independent groups? A missing pair or uncertain rhythm assignment would require a different calculation. The earlier complete-outcome experiment is unchanged.
