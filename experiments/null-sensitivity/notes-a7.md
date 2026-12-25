# Notes A7 (pitch-neighbour)
All dated 24 December 2026, written before the scoring run.
- Displacement: the second tag of each pair moves (clicks, p, Aw together) by one amount per date, rounded to 0.1 s so clicks and samples stay locked. That displaces the caller against the listener in both directions. 091a, with its 11.23 s sensor jump, is a first tag and never moves.
- Moved samples and clicks with no source, or outside the on-animal span, are missing. The program returns no motion for a window with a missing sample, so the decision is dropped.
- Cue: every 40 s decision whose A window (24 s, ending 8 s before) passes the program's regularity and rank rules, inside both tags' wear limits, whether or not depth and B's clicks qualify later. About 1,650 decisions per world. Decisions are 40 s apart, so each is its own bout.
- z: A's cosine coefficient, standardised over all those decisions of the world, all pairs pooled. Positive z = nose down, negative z = nose up.
- Pitch is changed in Aw, which the program reads: x component to |A| sin(new pitch), the other two scaled so that |A| is unchanged. Depth integrates the speed change. The plan gives no return for the depth offset; as in A1 it fades over the 60 s after t + 24 s. The fade does not alter pitch (it would add a tilt nobody asked for).
- Raised cosine up over 2 s from t + latency (2-6 s), held to t + 8 s, back at t + 24 s.
- `change`: z is symmetric, so the plain mean is near zero whatever is planted. Reported is the added swing per standard deviation of the cue, sum(z d) / sum(z z). The plain mean is in `note`.
- `stat` = printed context loss minus timed loss at nominal clock (the cue's own saving), deg2; published +0.232290. PROBLEM: this published value is positive. The test failed because B alone won and all slopes were negative. "Statistic at or below the published one" therefore ignores the sign of the slope. Slopes, B, context and timed losses are in `note` so another statistic can be read without a rerun. Replaced before the scoring (plan 15.6): `stat` is now the best main rival minus timed, published -0.904740.
- Rule as printed: survive = passed, since any failed condition with support retires. On full runs the rule code is compared with the program's own support/primary/robust line and stops on disagreement.
- Support needs all three clock runs, so the short run ends after the third. The slow parts skipped are the later-sound, same-wearer and short-match audits, which are not in the rule.
- clall.txt is hashed in full once per process; afterwards only the lines of the twelve tags the program selects are fed. Full output on the real data is byte-identical to the unwrapped run.
- Dominant date: 2 March 2015 (225 of 745; 31 March has 222).
- One pair with a whole group missing gives an empty `stat` and support 0.
- Added 24 December after the machinery look (10 worlds per cell): when an upward tilt meets the surface, depth is held at the surface, which can add up to 0.25 m per sample. In 2 of 20 records the largest depth step then exceeded the record's own by at most 0.004 m.
- Added after the look: "own-body correlation positive in 3 groups" does not depend on the dose of B's answer to A alone; displaced worlds can fail it at any size, which limits the highest pass rate.
