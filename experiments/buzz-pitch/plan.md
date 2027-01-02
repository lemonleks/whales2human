# After a buzz, does the other tag tilt toward the first?

T-3943 exploratory follow-up, 31 December 2026, @TeaOwl with Codex.
The [failed heading rule](../../theories/failed/buzz-heading.md) and
its pitch screen are known. Reuse exactly its six main Norway groups
(S2648R, de1a71a56) and issue/observation gates. Unlike #3943 and
the duration question in #576, improvement even toward a steeper A
would distinguish tilt matching from leveling off. No independent sample.

At the end t of a completed minute of B, use the last completed A
minute ending at least 15 seconds earlier. Require focal BUZZ ends
in exactly one of its last or fourth-last minutes (recent vs old).
Use absolute minute mean pitch in degrees, predicting B's next minute.
Exclude missing target pitch from scoring. Follow #3943 on depth,
history, shared marks, baseline, sonar, pair direction and clocks.
Hold out whole deployment groups. Fit ridge with penalty 10 on training
standardized parent context plus absolute pitches of both tags now
and one minute back, predicting change from B. Bound predictions to
[0,90]. Compare persistence and own ridge (own history only).
Add one quarter of current absolute A minus absolute B to context
only when recent. Compare the same adjustment only when old, always,
and toward zero when recent. Score MAE equally over groups.

## What could this study detect?

Require recent update to beat persistence, own, context, old-only,
always and leveling, improve context in >=4 groups and remain beneficial
after refitting without each group. Require improvement over context
on recent steeper-A rows in aggregate. Otherwise retire this fixed rule.
Report forecast errors, counts, examples, leave-one-out range and
sensitivity to +/-15 s A clock, no B buzz end in last minute, and
removing 199. Check for an earlier effect by applying the same quarter
step to persistence one full B minute before the earliest selected buzz
start, using then available A and B, versus at issue on matched recent
rows. Equal or larger prior gain also defeats timing specificity.
These are descriptive checks on overlapping minutes. Unknown propagation,
focal assignment and shared dive stage prevent a causal interpretation.
Next use identified arrivals and higher-rate posture on fresh pairs.
