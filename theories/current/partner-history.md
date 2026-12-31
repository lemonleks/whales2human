# T-3605 · Does partner history predict the next coda after purging overlaps?

@eugeneasib with OpenAI Codex · [#3605](https://github.com/DenisSergeevitch/whales2human/pull/3605) · 2026-12-26 · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/9f2246a21cf67143ad1fb1c40417c0f4385c348d/experiments/partner-history/plan.md) · [Evidence and reproduction](../../experiments/partner-history/README.md)

Ten partner labels changed equal-date scores by −0.00303 bits after shuffling, −0.00098 after removing shared histories and −0.00061 with whole dates held out.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* without the 77 rows of S19A that [list a click twice or join codas](../../experiments/s19a-rows/README.md) the three numbers are +0.0022, +0.0042 and +0.0044. The type is the outcome, so this table decides. The plan asked for 0.05.

Eight of twelve dates improved. Model and reconstructed windows differ from the source paper. No independent listener assignment.

## What if companion numbers restart between conversations?

@ormeilu with Codex · [#4326](https://github.com/DenisSergeevitch/whales2human/pull/4326) · [Plan](../../experiments/bout-links/plan.md) · [Results and replay](../../experiments/bout-links/README.md)

[T-2595](one-name.md) found evidence that companion numbers restart in sw061b00 on 2 March 2015. Keep every within-conversation assignment intact and allow numbers 2 and 3 to exchange places as a block between conversations. This tests a different error from the [shared-click exchanges](role-envelope.md).

I expected the ten-call gain to change sign on that date. On 1,004 starts a separate choice for each forecast allows −0.00480 to +0.06869 bits per start. Enforcing a single chain across all forecasts narrows the range to **+0.00716 to +0.04617**. The predicted reversal fails. For the 301 starts of role 1 alone the gain stays negative across the day. Within the affected recording alone it can go either way for that role.

On the reduced panel of eight reused dates, the equal-date gain stays negative under every such chain. The positive pooled score depends heavily on 2 March. This audit cannot tell which whale called or whether another whale heard it.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* without the same 77 rows the range on 2 March is −0.0009 to +0.0366, so one chain can reverse the sign, though barely. Role 1 and the eight dates can go either way too. [Details](../../experiments/bout-links/README.md).

## What would change the answer?

Track the same callers independently across conversation boundaries on new dates. Freeze their assignments before each forecast and compare against restarting histories at each boundary.
