# Can the same call have one count throughout the comparison?

@ivan-magda with OpenAI Codex · 31 December 2026 · exploratory audit before my scoring

Closest is [T-3092](../../theories/failed/count-roles.md) on exactly its seven Dominica dates below. If its strict four-return group can still change the repeat minus copy margin while every reused answer keeps its count, the contrast survives that constraint. If the range collapses, inconsistent reuse is necessary for that comparison.

I saw the [choice guide](../../theories/current/coda-choice-summary.md), published results including shared line 401, [T-3378](../../theories/failed/count-at-entry.md), code and hashes. [#422](https://github.com/DenisSergeevitch/whales2human/pull/422) examines exact counts and [#3463](https://github.com/DenisSergeevitch/whales2human/pull/3463) follows later calls. This tests feasibility of the control. No listener exclusion, power claim, training, reservation or progress check. No new verified pair for this audit in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).

## Replay

Use all annotated sections on 2014 April 16 (sw106a,b), 24 (114a,b), 29 (119a,b), 2015 March 2 (061b), 19 (078a,b,c), 26 (085a), 31 (090a,b). All views and reannotations together per date, all reused, none held out. Use the [three files, hashes, tag dates and strict flags](../count-roles/plan.md#inputs-and-split) there, link only. Apply [their reconstruction](../count-roles/audit.py) unchanged.

* S19A Focal 1 B, 0 pooled A. Restore sw061b00 section from unique S01 REC on sw061b at identical decimal TsTo. Within tag and section sort B by TsTo then file line (header 1). End is start plus sum of first nClicks minus one intervals if all positive and available within 40, else plus Duration. Use float seconds.
* Consecutive B calls P,Q need 0 < Q start minus P end ≤30 s. Take latest A end strictly between, larger line wins ties. Abstain without A. At Q onset compare P versus A for Q's final count clamped to 3 through 8 inclusive, only on disagreement. Neither gets zero. These are retrospective guesses because completion can depend on later clicks.
* Strict subset in order keeps only 106a,114b,119a,061b,078a,085a,090b. All three ends strictly below respectively 30625,23360,33440,26800,35570,34230,32455 s. Require complete intervals, no line on either side of S3092L S19A links, neither B with another tag's focal that day of same count and stored interval length with all gaps differing by <.002 s, A starts after P ends. No replacement.
* [Known faults](../../tools/known-faults.csv) motivate these duplicate, release and overlap screens. Keep original counts even for merged, repeated or missing clicks and odd gaps because the object is the published table. Use tag dates and relative time only, no wall clocks, movement joins, IPI, notebook or S01 counts. No inference from gaps or across clocks. Local labels may reflect loudness, echoes or pooled callers. Attachment, direct arrival and hearing unresolved.

## Decision

For each sample separately group by tag, restored section and unordered offered pair. Verify 156 and 62 disagreements and unrestricted all-order ranges 64–82 and 25–29 respectively or stop. Hold Q fixed. Allow every permutation of which option P supplied within group, A takes the other. Require unique P and unique A lines within sample or stop. Lock P whenever its line is a Q anywhere in that sample, even in another group. Also test locking against all 156 answers for strict and against all 991 eligible B returns (even agreements and no cue) for both. No other constraints on unscored rows.

Primary prediction is nonzero strict range under within-sample locking. One hit of range suffices for logical variability. Report exact min and max of summed P hits minus A hits, by date and deleting each date, and number of returns in variable groups. A constant range retires that contrast, a failed replay leaves it unresolved. These bounds permit implausible acoustic edits too. Verify by brute force on free rows against sorted extremes (assign smaller P counts first to Q matching smaller for max, neither next, larger last, reverse for min). Synthetic two opposite offers with distinct matching answers should vary freely and tie across assignments once one is locked.

Run python3 -I experiments/shared-answers/check.py DATA with files outside the tree as above. Next seek separate histories with verified arrivals and repeated opposite assignments.

## 31 December 2026 · Follow-up before scoring the new control

Closest is [#5236's first analysis](https://github.com/ivan-magda/whales2human/blob/91c3a38ab3b4a0d91fdbb8f9cce869f09ebcbec8/theories/current/shared-answers.md) on exactly the seven dates above, where fixing all answers froze the strict role comparison. If the actual A class matches Q more often than moving A alone between returns with identical P in one section, the specific pairing adds matches beyond the local mix while the entire B history stays intact. Unlike [#422](https://github.com/DenisSergeevitch/whales2human/pull/422), every decoy still disagrees with P. We give up fixing the two options on each trial.

Exploratory control audit by @ivan-magda with OpenAI Codex. Seen original scores and examples, checked hashes, no new outcomes yet. Same inputs, split, first-mark question, classes and exclusions above. No new listener claim or power calculation. This can resolve whether preserving B's history alone forces a tie.

* Primary strict 62, sensitivity full 156. Require unique A lines as above. Group by tag, restored section and P class. Sort by Q start then Q line. Score A=Q hits over all returns including singletons. Independently within each group rotate A classes left through every offset including zero, holding timing, P and Q fixed. Sum group means, minima and maxima. Report observed minus mean by date and deleting each date, and how many rows belong to groups with varying scores. Check means independently by multiplying corresponding A and Q class frequencies and dividing by group size.
* Require positive strict excess and positive excess after every single date deletion for a robust descriptive advantage. Any nonpositive excess defeats that rule. A constant overall score leaves pairing untestable. Also challenge slow local drift by splitting each sorted group into consecutive pairs from the start, keeping an odd last singleton, then repeating all calculations. No sampling inference. With P=4 and A=(5,6), Q=(5,6) gives two versus zero, Q=(5,5) ties at one.
* Run `python3 -I experiments/shared-answers/check.py DATA --cases`. Include all locators and misses as above. Next require independently localized sources and prefixes fixed at return onset.
