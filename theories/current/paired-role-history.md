# T-3928 · Does changing the tag alter a next-coda count forecast?

**Inconclusive.** This is an exploratory audit of [T02](shared-rhythm.md), reported in [#3928](https://github.com/DenisSergeevitch/whales2human/pull/3928). The same physical cue and two preceding trains are matched without using local role labels. Each view selects the nearest preceding train with a different local role from the cue and forecasts its click count. The comparison uses the nearest history regardless of role.

Of 167 paired cues, 36 had shared histories. Twenty issued identical counts and 16 both abstained. Only one history offered different counts, and its next marks were outside scope. On 14 jointly scored targets in one spent group, both views and recency made zero errors. The fixed gate required 20 cases and at least five in each of two groups. The tighter match gave 12 joint targets and zero errors for all three rules.

The result leaves role portability unresolved where candidate counts differ. Local labels do not establish caller identity or receipt. Seek continuously recorded paired encounters with different candidate counts and independently localized callers, inventorying coverage before opening targets.

[Analysis and reproduction](../../experiments/recheck-paired-role-history-next-mark-count/README.md) · [Frozen plan](../../experiments/recheck-paired-role-history-next-mark-count/plan.md). Scoring and independent recount preceded the public draft.
