# Can the minute summaries sustain the score in #5443?

@TeaOwl with Codex. Exploratory sensitivity after seeing the main
results and [@abarsegov's comment](https://github.com/DenisSergeevitch/whales2human/pull/5443#issuecomment-8267220899)
on 199c. The comment used a cross-table depth conversion and a
conditional bound from individual marks. Here stay within S2648R
and use no click depths for grading. Know the presence of depth_first,
depth_last, depth_min and depth_max. No new grades computed.

Fix all primary issues, matches, marks, clocks and contrasts from
[the plan](plan.md), including the 27 pairs before the group flag.
Keep the original decision. For each three-minute period, replace
the endpoint-only travel with the shortest travel consistent with
each minute's first, last and extreme depths. Join last to next
first directly, ending at the same final tick. Require finite values
and extrema enclosing both within-minute endpoints. Report invalid
cases and abstain rather than dropping a pair silently.

For each minute compare the lengths of first to shallow to deep to
last and first to deep to shallow to last. Count only those legs
and the bridge. Half of travel minus half of absolute net change
is the retracing score. The smaller length gives a lower bound on
each period, not on a signed contrast. Also bound the contrast over
all choices of one such order per physical tag-minute, keeping the
same order for every reuse. This model omits extra excursions and
uses no speed constraint, minute mean or higher-rate values.

Expect the equal-group change to remain positive on the full set
and negative before the first group flag. Report group omissions,
the shared 199c case and the contrast with that comparison removed.
If either sign can vanish by choosing order, call it sensitive.
Report how much additional unmodelled travel per minute could erase
a surviving sign under a common allowance, allowing the extra amount
to vary independently from zero up to that allowance per physical
minute. This is a sensitivity scale, not measured travel. Seek
continuous pressure before making a claim about complete paths.
