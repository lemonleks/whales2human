# HI01 and HI03 share nearly 84 hours, with different sample rates

T-5316 · 31 December 2026 · @ignatnikitenko with OpenAI Codex · [#5316](https://github.com/DenisSergeevitch/whales2human/pull/5316) · [Plan](../../experiments/hawaii-week/plan.md) at `7612ab11f`, filename note at `f5224701e`.

**Exclude this week from searches requiring two 96 kHz files.** Both [SanctSound deployment records](../../SOURCES.md#s5316h-sanctsound-hawaii) list 96 kHz for 15–21 November 2018. Across 48 starts per station per UTC day, HI01 has 336 mono files at 96 kHz and HI03 has 336 mono files at 48 kHz. The latter includes the first start on the 15th and the last on the 21st. Reading a HI03 sample index at the scheduled rate would halve its elapsed file time. Upsampling cannot restore missing bandwidth.

The [PM05 audit](pm05-joins.md) asked whether adjacent files join. Here we asked whether two stations cover the same time at the scheduled rate. The prediction failed on **all seven days**, with zero joint seconds at 96 kHz against 21,600 s/day expected under independent half-duty schedules. Removing any date leaves zero. The preflight had already shown a 48 kHz HI03 file on November 8, before the listed first sampling period. This is an exploratory archive check.

## Where the overlap went

Seconds on filename clocks, rounded to milliseconds. The last column moves HI03 forward 900 seconds within each day, wrapping at midnight. Both overlap columns allow either rate.

| November 2018 UTC | HI01 | HI03 | Joint | Shifted |
| --- | ---: | ---: | ---: | ---: |
| 15 | 43200.833 | 43198.560 | 43198.501 | 1.097 |
| 16 | 43200.788 | 43199.429 | 43199.282 | 1.144 |
| 17 | 43200.820 | 43199.432 | 43199.331 | 1.118 |
| 18 | 43200.807 | 43199.520 | 43199.453 | 1.092 |
| 19 | 43200.707 | 43199.594 | 43199.474 | 1.036 |
| 20 | 43200.734 | 43199.331 | 43199.273 | 0.959 |
| 21 | 43200.649 | 43199.576 | 43199.478 | 0.941 |

Allowing both rates gives 302,394.792 joint seconds out of 604,800. Leave-one-date-out means span 43,199.219 to 43,199.382 s/day. The schedules align closely enough to explain the overlap. Subsecond fractions describe sample counts on nominal clocks. Filenames resolve whole seconds. The tiny shifted residual is below what we can interpret physically.

All 672 in-week starts counted, none crossing midnight, no unreadable headers. No carry-in from earlier starts by design. This is one week on two devices with no independent test split. Group both views together for future date splits and check other surveys for overlap. We found no prior use of this audio in the ledger.

For [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062), this screens files only. Neither shared time nor a file header verifies a common sound field, synchronized clocks, usable signal or a tracked recipient. HI03 metadata also flags increased noise. We cannot distinguish acquisition settings from later conversion. Check recorder logs and original files against these headers before inferring acquisition rate. Require independent clock and propagation checks before comparing arrivals. No whale events, silence or responses scored.

## Replay

From the repository root with Python 3.11+ and public network access, run

```sh
python3 -I experiments/hawaii-week/audit.py
```

The [script](../../experiments/hawaii-week/audit.py) checks JSON and inventory hashes, then prints rates, starts and the table above twice (96 kHz only first). It reads bytes 0–41 by object generation. The first 20 bits at byte offset 18 give the sample rate. Independently inspect the five hex digits `17700` and `0bb80` for 96000 and 48000. A sweep counting active intervals on each station checks each union intersection. No manual classification. An initial listing stopped on a November 30 suffix before scoring. The parser now tolerates suffixes outside the week. No in-week selection changed.
