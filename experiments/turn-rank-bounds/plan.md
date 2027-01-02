# T-3401 | Can uncertain turns overturn the timing comparison?

1 January 2027, @TeaOwl with Codex. Exploratory sensitivity study.
I saw [#5161](../recheck-neighbour-turn-timing/README.md) on 15 agreed
anchors and [#4631](../visual-turn-outcome-bounds/README.md) on the
parent Brier score, including published examples, and the first rows
of the table. No new ranks computed. Same two camera groups, no fit.

At nominal anchor t, does a higher received peak count over [t-3,t)
rank a new projected turn of the visible neighbour B in (t,t+4]
above both chance ordering and the ranking of prior B movement during
counting? The apparent approacher A may not have made any of the sounds.
Prior activity, geometry and selection on agreement could explain the
lead. No arrival or receiver identified.

Use the [#5161 plan](../recheck-neighbour-turn-timing/plan.md) and its
pinned anchors.csv, S3401D and S130. Exclude disputed roles then missing
A, B or overlap. Reproduce its agreed sample. Then keep all 22 eligible
anchors, fixing agreed outcomes. Enumerate both binary choices for each
of seven unresolved turns jointly across the 25 and 80 ms detectors.
Repeat with a single definite vote binding if the other vote is unknown.
Two definite disagreements and two unknowns stay free.

## What could this study detect?

Use every unordered pair within camera, A prior motion and overlap.
Sum sign(count difference) times label difference, divided by all
pairs. Require positive future score exceeding prior in both cameras
at both spacings. Both outcomes need a differing-count, differing-label
pair in each comparison. Supported violations take precedence over
missing support. Robust only if every assignment passes. Report exact
ranges, joint verdict counts and the fewest unresolved labels whose
values alone force pass or failure for every completion. Give witnesses
using project IDs. Count verdict changes on toggling each label. No
equal-probability assumption or independent trials.

Also hold B's prior movement fixed within pairs. Require positive
future score at each camera and spacing, with at least one informative
pair there. This checks incremental ranking beyond B history. Report
separately. Do not replace the parent criterion. Next seek synchronized
independent encounters and blind motion ratings before and after t.
