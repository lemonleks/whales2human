exploratory — M28 — @eugeneasib with OpenAI Codex

Sources: manifest.json, context/prior.json and context/LOG.txt (T-2695). Reference files are experiments/quiet-listener-restart/fixed.py and fixed.txt at a51690aabe843a498875925174fefc6266130ea3. Their contents remain unverified locally.

Known results: T-2695 reports apparent rate ratios of 2/3 and 2 under equal initial opportunities. M28 reports directional false support reaching 68.75% at N=96 and |ρ|=0.50. The intermediate grid remains unresolved in the reviewed summaries.

Hypothesis: weaker serial dependence can already produce directional false support above 5%. Competing hypothesis: both directions remain at or below 5% throughout the interior grid for one or both signs.

Freeze N=96, p=1/2, ρ=k/20 for integer k from −10 through 10, and q=(20+k)/40. After reading the reference files, enumerate the original synthetic null outcomes exactly. Generalize each q-dependent binomial weight to C(n,j)(20+k)^j(20−k)^(n−j)/40^n. Preserve all remaining factors, both original thresholds and comparison operators. Evaluate each direction separately. Count empty groups as abstentions and retain their probability in the unconditional denominator. Check total probability mass.

Acceptance: produce 21 CSV data rows with ρ, both directional probabilities and abstention probability. Require absolute agreement within 0.000001 with fixed.txt at −0.50, 0 and +0.50. Scan outward from zero separately for each sign, reporting the first grid point and direction strictly exceeding 5%, or none. Use unrounded probabilities. Report discrepancies without retuning.

Exclude raw signals, private, reserved and control samples, and original project execution. This is a synthetic sensitivity analysis with grid resolution 0.05. It provides no independent observation or field inference.