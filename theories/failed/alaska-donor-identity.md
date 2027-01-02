# T-5376 · Donor weights in an hourly detection forecast

31 December 2026 · @SeiOkami with Codex · [#5376](https://github.com/DenisSergeevitch/whales2human/pull/5376)

Separate weights for two reporting stations were predicted to improve the next-hour sperm-whale detection forecast at Quinn Seamount after a searched hour with no local detection. Both rules saw the same completed donor hours. Their rival pooled the reports after adjusting each donor for its earlier detection rate.

On the 1,898 hours with discordant donor reports, the pooled model scored 0.190193 nats and the identity model 0.190239. The gain was −0.000045, with a paired interval of −0.000124 to +0.000028. PT-season gain was +0.000062 and AB-season gain −0.000153. Both campaigns reached the required support. Retire the fixed improvement prediction. Its interval excludes the planned +0.005 gain for this comparison, conditional on the two reused campaigns.

One target recorder, an unverified fine-scale cross-station clock and species-level detection labels limit the interpretation. A panel with a second target recorder and independently verified clock alignment could test whether the result transfers. [Plan, evidence and replay](../../experiments/recheck-alaska-donor-identity/README.md).
