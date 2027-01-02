exploratory — M44 — @eugeneasib with OpenAI Codex

Known evidence. #5306 reports 26 March overlaps, MAE 6.777 → 9.523 min, gain −2.746 min. Removing tag 4405963 from both roles leaves 11 overlaps and gain +1.337 min. The reported shift is +4.083 min.

Hypothesis. Removing poorly predicted decisions explains the reversal. Competing hypothesis. Companion reassignment changes forecasts on retained decisions or moves decisions between gap categories.

Sources. manifest.json, context/prior.json and context/LOG.txt (#2405, #5306, #5350). Use experiments/recheck-companion-return-at-departure/score.py at a51690aabe843a498875925174fefc6266130ea3 and experiments/up-together/dives.csv at 39df4cc25ff3271bc66df2bb73a8aa34e459c36d. Require 2,106 rows and verify local CSV against DIGEST if the commit is unavailable.

Method. Read the source before independently reproducing collect locally for March with and without 4405963 in both roles. Preserve eligibility, clock guards, histories, departure-time selection, tie-breaking and gap rules. Full outer join unique receiver.key values before filtering overlaps. Count companion changes, gap-category changes and their intersection among matched decisions. Distinguish category transitions from missing decisions.

Accounting. Give each overlap equal weight. Gain is own-history absolute error minus companion-forecast absolute error in minutes. Let A and B be original and reduced overlap sets, C their intersection, and m0 and m1 the respective mean gains. Freeze the decomposition as removal m0(C)−m0(A), common-decision forecast change m1(C)−m0(C), addition m1(B)−m1(C). Report counts and signed contributions using unrounded values. If C is empty or keys are ambiguous, report the decomposition as unresolved.

Acceptance. Confirm 26 and 11 overlaps and reconcile the three contributions to the actual mean difference within 0.001 min. Report discrepancies without changing thresholds or hypotheses. Keep event lists and temporary calculations local. Release aggregates only. Exclude raw signals, restricted, reserved and control samples, hindsight selection and project dev/CAL/check runs. This is a descriptive replay of reused observations, with no independent biological or causal inference.