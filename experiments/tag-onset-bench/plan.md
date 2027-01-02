# Plan: which usual chance comparisons for onset tests on tag records give 5% when 5% is meant?

Written on 1 January 2027, before any program of this task existed and before any comparison was run. Owner @lari4, track T-5605, pull request #5605. The plan, the program and the page are written by Grok from a brief. Nobody has recounted them.

**A check of methods. Exploratory.** No whale is tested, no published result is rescored, and no finding about whales can change. The cues are laid over a tag from another encounter, so no listener can have heard them. Every one of these records was used by earlier pages. The real companions' buzzes were tested in [T-2061](../../theories/failed/towards-buzz.md), [T-2066](../../theories/failed/buzz-after-buzz.md) and [T-1655](../../theories/failed/buzz-next-move.md) on an overlapping source. That is why this is exploratory.

## Why

The open row of [T-2805](../../theories/current/chance-summary.md) asks for the usual comparisons of hunting records on tags, measured where nothing is there, as [T-4217](../../tools/onset-bench.md) did for one detector at one place. [T-4217](../../tools/onset-bench.md) names the same bench on tags as its own next step. [T-1674](../../tools/null-bench.md) measured exchanges of codas, not onsets on tags. [T-4582](../../tools/onset-state.md) added a shared state for the bottom-recorder tables, not for tags.

Closest work, which this does not redo:

- [T-1930](../../theories/current/strangers.md) pairs single-tag whales of another source across dates and scores dive synchrony (same minutes, starts, stops, depth). It does not score an onset at a sound.
- [T-3587](../../experiments/no-answer/README.md) reruns published programs with the partners' calls moved, on coda tables.
- The open row of T-1674 asks for a real two-tag design through the coda bench. This is not that design.

The fields of a research plan that name a caller, a recipient and a behaviour of a whale do not apply. The onsets used here are taken from a tag the listener never met.

## What was opened before this commit

Schemas and the counts below, plus the single-tag structure needed to fix the hunt rule, the window and the construction check. SHA-256 of the five extract files matched `experiments/dc-blackfish-audit/extract/README.md` before any row was read.

Opened: column names; one sample row of the audit file and one of the minute file; row, tag, label, year, start-date, span, buzz-count and overlap counts; the constant `GMTtime - sfromtot` per tag; the distinct `Session` strings and how many minute-file ids are single tags; hunt counts under the rule below; a histogram of gaps between a tag's own merged click intervals; the gaps between a tag's own buzz starts; how many seconds on each tag have a busy minute of clicking followed by a quiet minute. Those last three are single-tag structure, not a response.

Not opened: no listener was scored against a tag it overlapped in time, and no minute was scored before against after a sonar or playback exposure. No real outcome was printed.

## Records

The CC BY 4.0 extract of [S2648R](../../SOURCES.md) in `experiments/dc-blackfish-audit/extract/`. The program checks SHA-256 and stops on a mismatch.

| File | SHA-256 | What it is used for |
| --- | --- | --- |
| `s2648r_audit_rc_buzz.csv.gz` | `68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d` | Click trains and buzzes, all 44 tags |
| `s2648r_mtabs_c2b.csv.gz` | `e4277e3ffa4b596f8182f6c03256f9ea474e1e279bdf199ca0366647d6e74c77` | `Session` only, for the sensitivity cut |

`s2648r_dtab_c2b.csv.gz`, `s2648r_base_c2b.csv.gz` and `s2648r_audit_dw.csv.gz` are not read. Depth is not used. The minute file's `nBUZZ`, `depth_mean` and `dive` are not read.

Columns used from the audit file: `ind`, `sfromtot`, `GMTtime`, `duration`, `label`. `GMTtime` is seconds since 1970, UTC. `duration` is seconds. `label` is `RC` (a train of regular clicks) or `BUZZ`. On every tag, `GMTtime - sfromtot` is one constant (checked to 0.05 s). The time base is the extract's own `GMTtime`. The attachment-clock fault `norway-attachment` is not applied: this bench does not move a tag onto a published attachment time.

Words:

- A **tag** is one `ind`. There are 44.
- The **span** of a tag is from its earliest `GMTtime` to its latest `GMTtime + duration`. Spans sum to 701.53 hours. The shortest is 4.12 hours (`sw19_253a`), the longest 31.84 (`sw19_244a`).
- A **start date** is the UTC date of the earliest `GMTtime`. There are 33 start dates, in the seven years 2005, 2008, 2009, 2010, 2016, 2017 and 2019.
- An **integer second** is `floor(GMTtime + 0.5)`. The grid of a tag starts at `floor(t0 + 0.5)` where `t0` is its earliest `GMTtime`, and ends at `floor(t1 + 0.5)` where `t1` is its latest `GMTtime + duration`.
- A **buzz start** is the integer second of a `BUZZ` row.
- **Clicking** in integer second `s` is the fraction of `[s, s+1)` covered by `RC` intervals, merged where they overlap. A buzz is not clicking.

The program stops if it does not reproduce: 37,663 rows, 27,606 `RC`, 10,057 `BUZZ`, 44 tags, 41 tags with at least 50 buzzes, 33 start dates, 7 years, spans 701.53, 4.12 and 31.84 hours as printed to two decimals, 15 overlapping pairs, 31 encounters and 29 that qualify, 686 hunts, 10,038 buzzes inside a hunt and 19 outside.

## The unit

**An encounter** is a connected component. Two tags are linked if their spans overlap (`a.t0 < b.t1` and `b.t0 < a.t1`), or if their earliest `GMTtime` values differ by at most 12 hours. The link is transitive. On this extract the same partition is given by overlap or the same UTC start date. The 12-hour rule is the one the program uses, because it does not depend on a calendar.

That gives 31 encounters. Fifteen pairs overlap in time, and they all fall inside a component:

- `sw05_199a`, `sw05_199b`, `sw05_199c`
- `sw17_182a`, `sw17_182b`
- `sw17_186a`, `sw17_186b`
- `sw19_241a`, `sw19_241b`
- `sw19_244a`, `sw19_245a`
- `sw19_253a`, `sw19_253b` (and `sw19_253c` joins by the 12-hour rule, not by overlap)
- `sw19_254a`, `sw19_255b`, `sw19_255c`, `sw19_255d`
- `sw19_259a`, `sw19_259b`

`sw16_134a` and `sw16_134b` do not overlap; they join because their starts are 9.07 hours apart. `sw16_134b` and `sw16_135a` are 23 hours apart and do not overlap, so they stay apart. A study never pairs two tags from the same component, and so never pairs two tags whose spans overlap.

A tag **qualifies** with at least 50 buzzes. 41 do. The three that do not are `sw08_152a` (47), `sw16_131a` (43) and `sw16_134a` (23). An encounter **qualifies** if it has at least one qualifying tag. 29 do. `sw08_152a` and `sw16_131a` are encounters that drop out. `sw16_134a` stays in the encounter of `sw16_134b` but is never chosen as a listener or a stranger.

The **listener** of an encounter is the qualifying tag with the most buzzes. Ties break by `ind` ascending. One encounter, one listener, one vote. The other qualifying tags of that encounter are strangers only for other encounters, and they are never the listener.

| Encounter listener | Other tags in the encounter |
| --- | --- |
| `sw05_196a` | |
| `sw05_199c` | `sw05_199a`, `sw05_199b` |
| `sw09_141a` | |
| `sw09_142a` | |
| `sw09_153a` | |
| `sw09_160a` | |
| `sw10_147a` | |
| `sw10_149a` | |
| `sw10_150a` | |
| `sw16_126a` | |
| `sw16_130a` | |
| `sw16_134b` | `sw16_134a` |
| `sw16_135a` | |
| `sw16_136a` | |
| `sw17_179a` | |
| `sw17_180a` | |
| `sw17_182a` | `sw17_182b` |
| `sw17_184a` | |
| `sw17_186b` | `sw17_186a` |
| `sw17_188a` | |
| `sw17_191a` | |
| `sw19_241a` | `sw19_241b` |
| `sw19_243a` | |
| `sw19_244a` | `sw19_245a` |
| `sw19_248b` | |
| `sw19_250a` | |
| `sw19_253c` | `sw19_253a`, `sw19_253b` |
| `sw19_254a` | `sw19_255b`, `sw19_255c`, `sw19_255d` |
| `sw19_259b` | `sw19_259a` |

Statistics over "dates" use these 29 encounters. Cues are not independent trials. The largest encounter has the same vote as the smallest. Cue-weighted scores are reported only for the one comparison that pools cues (`Mp`).

## Exposure

`norway-baseline-sonar`: `Baseline` does not mean that there was no sonar. The extract has no `UPAS` or `SON` column, so those minutes cannot be found here. `Session` is present for 29 ids in the minute file. Four of them (`sw19_248ab`, `sw19_250ab`, `sw19_253abc`, `sw19_255ab`) are not tags in the audit file and are ignored. 25 audit tags have their own rows.

**Main rule: the whole span of every tag.** All 44 tags are treated the same way. This is the table.

**Sensitivity: cut where the extract can tell.** For an audit tag with its own minute rows, let `s*` be the smallest `sfromtot` whose `Session` is not `Baseline`. A cue is kept only when its whole window ends at or before `offset + s*`, with `offset = GMTtime - sfromtot`. Tags with no minute rows, and tags whose every minute is `Baseline`, keep the whole span. The cut does not remove sonar that the file still calls `Baseline`. Printed for the null, buzz starts, size 29, both worlds, every comparison. Not used for the plants.

## What a hunt is

Copied from [T-2061](../../experiments/towards-buzz/plan.md), without the depth clause, because depth exists for only some tags. Merge `RC` and `BUZZ` intervals that overlap. A new hunt starts when the next interval begins more than 480 s after the previous one ends. A run is a hunt when its end minus its start is at least 600 s. Hunts are numbered in time order from 0.

This gives 686 hunts, at least one on every tag. 10,038 buzz starts fall inside a hunt and 19 do not. **A cue is a buzz start inside a hunt.** The 19 are dropped in every world, so the worlds use the same events. The gap histogram was opened before this commit: the median gap between merged intervals is 6.7 s, and 10,038 of 10,057 buzzes sit inside the 480 s rule. The rule is the page's, not one fitted to a result.

## The score

The window is 120 s, the two minutes named for this bench. [T-2061](../../experiments/towards-buzz/plan.md) scores 60 s and reports 120 s as a sensitivity it does not decide on. The median gap between a tag's own successive buzz starts, opened before this commit, is 65.6 s, so a two-minute window can contain a buzz.

For a cue at integer second `c` on the listener, both windows have to lie on the grid: `c - 120` is at or after the grid start and `c + 120` is at or before the grid end. Otherwise the cue is dropped.

- **Before** is `[c - 120, c)`, the 120 seconds `c - 120` through `c - 1`.
- **After** is `(c, c + 120]`, the 120 seconds `c + 1` through `c + 120`.
- **Buzz score** of a cue: buzz starts in the after window, minus buzz starts in the before window.
- **Click score** of a cue: clicking seconds in the after window, minus clicking seconds in the before window.

The **encounter mean** is the mean of its cues, for one score. An encounter with no cue left abstains. The **study score** is the unweighted mean of the encounter means that remain. If none remain, the study has p = 1 and counts as not found. Abstentions are printed.

The main table is the buzz score. The click score is the same studies and the same comparisons, printed beside it. A verdict that differs is named on the page.

## Worlds where nothing is there

A study takes a listener encounter and a stranger tag from another encounter. The stranger's cues are laid onto the listener. No whale heard them.

**W0, strangers by the clock. Time of day, UTC.** A diel schedule is the weak shared state, and it is the same whatever the date. Time since the record began lines up the act of tagging, which is not a clock the whale has. UTC is the extract's clock; Norway's civil time is a fixed shift of it and is not applied.

Let `sod` be the stranger buzz's integer second modulo 86,400. Let `day0` be the UTC midnight at or before the listener's grid start. Candidates are `day0 + sod + 86400 * k` for every integer `k` that lands in the listener's valid grid. If several do (one record is 31.84 hours), keep the one closest to the midpoint of the grid, and the earlier one if the distances are equal. If none do, drop the cue.

**Sensitivity W0s:** time since the record began. The cue goes to listener grid start plus (stranger time minus stranger grid start). Drop it if the window does not fit. Printed for the null, buzz score, both sizes, every comparison. Not used for the plants.

**W1, strangers that dive together.** Real companions are deep, and buzz, in step. This world keeps that shared cycle and no response. It is the strong end, as the shared state is in [T-4582](../../tools/onset-state.md).

Write `H(tag, k) = (start, end)` for hunt `k` in raw `GMTtime`, `end > start`. A stranger buzz at time `t` in hunt `k` is kept only when the listener has a hunt `k`. It is not cycled onto an earlier hunt, and stranger hunts past the listener's last hunt are dropped. The relative position is `(t - start) / (end - start)`, using the stranger's hunt. The image is the listener's `start_k +` that fraction times the listener's hunt length. The cue second is `floor(image + 0.5)`, then dropped if the window does not fit. Buzzes outside hunts are already out.

No world between the two ends. Measuring how real companions' hunts overlap would be a synchrony figure, and it was not done.

## A second cue: the end of a hunt

The end of the stranger's hunt, as in [T-1229](../../theories/current/companion-stop.md). One cue per hunt, at the hunt's last raw time, mapped by the same two rules. Under W1 the fraction is 1, so the cue sits on the last second of the listener's hunt `k`.

By the hunt rule the next marked interval is more than 480 s later, so the after window of a listener's own hunt end holds no `RC` and no `BUZZ`. The before window holds the end of the last interval. For both scores the cue's delta is ≤ 0, and it is < 0 when that last interval meets the before window. This is the world in which a comparison that moves the cue off the boundary is expected to call the boundary a response. The main table remains buzz starts. Hunt ends are a second null table, both worlds, both sizes, every comparison. Plants are not run for hunt ends: the after window is already empty, so neither plant changes it.

## Studies

Two sizes, as [T-4217](../../experiments/onset-bench/plan.md) used redrawn weeks and fixed records.

- **Size 7.** 7 encounters drawn with replacement from the 29, in the order below. This is the size of the seven dates in [T-2061](../../theories/failed/towards-buzz.md). A repeat of an encounter is a second vote, with its own stranger.
- **Size 29.** The 29 encounters once each, in the order of the table above. Fixed listeners. Only the strangers and the chance sets change from study to study.

For each drawn encounter the stranger is one qualifying tag from outside the encounter, drawn uniformly. The draw list is sorted by `ind`.

**Null studies:** 2,000 per cell. **Planted studies:** 1,000 per cell. Seeds are written under "Order and seeds".

## The comparisons

Thirteen readings in the seven groups the brief names. Each gives a two-sided p. **Found** means p ≤ .05, and the rate at p ≤ .10 is printed too. A comparison is **too generous** if the lower 95% Wilson limit of its share at p ≤ .05 lies above 5%, **too strict** if the upper limit lies below 5%, and **holds** otherwise. The same words at p ≤ .10 use 10% instead of 5%.

Two ways to a p, and they are not the same. [T-4217](../../tools/onset-bench.md) counted a band of 200 sets as `2 * (sets on the nearer side) / 200`, which is 12 of 201 and 6% for a fair band. This plan does not repeat that. **Every band counts the observed score as one more set.**

- **Against zero** (group 1) is not a band of placements. The encounter means are the data.
- **A band** (every other group) draws `n = 200` chance scores. Let `k` be how many of them are at least as far from zero as the observed score is, in absolute value. Ties count as far, which raises p and counts against a finding. A chance set that has no cue left counts as far. `p = (k + 1) / 201`.

### 1. After minus before, read against zero

One encounter mean, as in the row "compare a gain or a correlation with zero" of [T-2805](../../theories/current/chance-summary.md) and the sign count of [T-1442](../../theories/current/hush-then-call.md).

- **Zb, bootstrap of encounters.** Draw the encounter means with replacement, 1,000 times, as many as there are encounters that have a cue. The lists of positions are fixed for each count `m`, from `random.Random(0)`, so the p depends only on the means. `p = min(1, 2 * min(draws ≤ 0, draws ≥ 0) / 1000)`. A draw of exactly 0 counts on both sides.
- **Zf, sign flips of encounters.** Each encounter mean keeps its absolute value and takes a sign. This is "all calls of a date flipped together" in [the stillness plan](../../experiments/stillness-plan.md), with the encounter in the role of the date. If `m ≤ 12`, all `2^m` sign patterns, and `p` is the share whose absolute sum is at least the observed absolute sum. The observed pattern is one of them. If `m > 12`, 999 patterns from `random.Random(1)`, fixed for that `m`, and `p = (1 + patterns at least as far) / 1000`.
- **Zs, sign test.** Drop encounter means that are exactly 0. Let `n` be the rest and `k` the number positive. `p = min(1, 2 * min(P(X ≤ k), P(X ≥ k)))` with `X` binomial(`n`, 1/2), the probabilities as exact ratios of `math.comb`. If `n = 0`, p = 1. A two-sided sign test on 7 encounters reaches .05 only for a 0-and-7 split (`2/128 = 0.015625`). On 6 it needs a 0-and-6 split (`2/64 = 0.03125`). On 5 it cannot reach .05. That is the fact in [T-1674](../../tools/null-bench.md).

### 2. The cue series turned round the listener's record

Origin: the rotation in [T-1174](../../experiments/heard-coda-surfacing-plan.md), which uses an offset of at least 60 s and `p = (1 + count) / (1 + 499)`, and the displaced copies in [T-1816](../../experiments/listener-plan/plan.md). [T-2805](../../theories/current/chance-summary.md) says that leaving shifts out is right only for long files, and that in short exchanges every shift belongs, the true one too.

One chance set gives each listener its own integer offset. The cues of that listener all move by that offset. A cue whose window then falls off the grid is dropped.

- **Ta, every shift.** The offset is uniform on `0, 1, ..., L - 1`, where `L` is the number of integer seconds on the grid. The true alignment is in that range. It is also counted by the `+ 1` of the band.
- **Tn, near shifts left out.** The same, but an offset is refused when the shorter distance around the circle to 0 is under 60 s, the constant of T-1174. A fresh offset is drawn until it is accepted. The observed score is still the extra set. The neighbourhood itself stays out, which is the variant the pages used.

### 3. The stranger's record slid, or its clock set wrong

- **S2, one step of at least 2 minutes, going round.** [T-2061](../../experiments/towards-buzz/plan.md): the counted moments are joined end to end and the buzzes move by one random step of at least two minutes. Here the circle is the listener's whole grid. Offsets whose shorter distance to 0 is under 120 s are refused.
- **S20, slid by 20 minutes or more.** [T-1655](../../theories/failed/buzz-next-move.md) and [T-1931](../../theories/failed/buzz-goes-down.md). The same circle, refused when the shorter distance to 0 is under 1,200 s. The shortest qualifying record is 4.12 hours, so such an offset exists on every listener.
- **Ck, clock wrong by 2 to 20 minutes.** [T-2066](../../theories/failed/buzz-after-buzz.md). Not a circle. The sign is fair, the magnitude is uniform on the integers 120 through 1,200, and the same error is added to every cue of that listener. Cues that leave the grid are dropped. This keeps the cues near their places. The long slides do not.

Simplification: T-2061 joins only the moments that the page counted, and T-1655 slides one night against another. Here the circle is the whole grid, because the score does not have a fitted forecast or a depth gate to join.

### 4. Turned inside each hunt or gap

[T-1606](../../theories/failed/silence-before-leaving.md) turns the codas round inside each rest. **In.** Segments are the hunts, in order, and the gaps before, between and after them, clipped to the grid. A cue belongs to the segment that contains it. A hunt-end cue belongs to its hunt. One chance set draws an offset for each segment, uniform on the segment's integer length, and every cue in that segment moves by that offset, modulo the length, so it stays in the segment. The window may use the record outside the segment. A cue whose window then leaves the grid is dropped.

### 5. Matched control moments

[T-429](../../theories/current/heard-call.md) matches depth and vertical direction. [T-1493](../../theories/current/woken.md) matches quiet moments of the same tag within five minutes. Depth is not in this bench. The match is the phase of the hunt, which is defined for all 44 tags.

The **third** of a segment is its first, middle or last third of equal length. A control second is in the same segment and the same third, at least 120 s from the cue, with its window on the grid. If the third has no such second, the whole segment is used with the same 120 s gap. If the segment has none either, the cue is dropped from this comparison on both sides.

Each chance set draws one control second uniformly from that set, independently for each cue. The listener's record is what it is. Only the time changes.

- **Me, encounters as units.** The study score is the mean of encounter means, at the cues and at the controls.
- **Mp, cues pooled.** The study score weights every cue of the study equally, at the cues and at the controls. This is the one cue-weighted reading.

### 6. The same point in the listener's other hunts

[T-4430](../../theories/current/norway-coda-dives.md), the proposal in [T-1229](../../theories/current/companion-stop.md), and the same-elapsed-second comparison in [the hunt-design note](../../experiments/hunt-design/README.md). **Oh.** A cue in hunt `k` at fraction `rel` has, as its controls, the same fraction of every other hunt of that listener, if the window fits. One chance set draws one such hunt uniformly. A cue with no other hunt is dropped from this comparison on both sides. The score is the mean of encounter means. Gaps are not used. A hunt-end cue has `rel = 1`, so its controls are the ends of the other hunts.

### 7. A fresh stranger, the reference

**Rf.** Each chance set draws a new stranger for each listener, uniformly from the qualifying tags outside the encounter, which may be the stranger the study drew. The cues are laid on by the same mapping as the observed score, W0 or W1 or W0s. The score is the mean of encounter means. The band has 200 such sets, and the observed score is the 201st.

**Why it should be fair.** The observed stranger is one draw from that same list. With nothing planted, the observed score and the chance scores are exchangeable, in W0 and in W1 and in W0s. A fair band that counts the observed score as one more set then gives p ≤ .05 in 10 of 201 studies, which is 5.0%, up to the ties. This is the role of moved bouts in T-4217: a check of the program, and no finding, until a response is planted.

**What it cannot exclude.** A pattern that every stranger shares. If every whale buzzes at the same hours, or at the same fraction of a hunt, every stranger looks like the observed one. The p stays large and a real response that rides on that pattern is invisible. It also cannot catch a bug that adds the same constant to every pair.

## Responses put in

On the listener's record, before any comparison reads it, in W0 and W1, buzz starts only, both sizes, 1,000 studies each. Chance sets read the planted record, as they would in a real study. Each cue is planted on its own with the given probability, independently, in the order of encounters and then of cue time.

The median gap between buzz starts is 65.6 s, so the after window often holds the next buzz and often does not. The shares are a partial response, not a reflex to every cue. One cue in five is the size [T-429](../../theories/current/heard-call.md) says a design of that page can miss. One cue in two is large, and still not every cue.

- **Silence, share 0.2 and share 0.5.** [T-2038](../../discoveries/slow-click-listeners.md) planted a silence. Here the listener makes no buzz for 120 s after the cue: every buzz start in `(c, c + 120]` is deleted from the record, so every comparison sees it gone. Clicking is left as it was.
- **The hunt ends early, share 0.2 and share 0.5.** If the cue falls inside a listener hunt, every buzz start and every clicking second from `c` to the end of that hunt is deleted. If the cue falls outside a hunt, that cue plants nothing, because there is no hunt to end. In W0 many cues fall outside a hunt. In W1 the mapping puts them inside one, unless the image was dropped.

The **honest** cut-off is the one in `tools/onset_bench.py`: the largest p among the null studies of the same cell at which at most 5% of them are found. The planted share at that cut-off is printed beside the share at p ≤ .05. If no such p exists, the honest share is missing.

## The check that has to fail

**Busy.** Cues are placed just after a busy minute of the listener's own clicking, with no stranger and no response. A second is eligible when the click score's before window holds at least 60 clicking seconds and the after window holds at most 10, and the window lies on the grid. Every tag has at least 254 such seconds (opened before this commit). Each listener gets 40 cue seconds, drawn without replacement from its eligible seconds. The click score is read against zero by **Zb** only. Both sizes, 2,000 studies, seeds of their own.

This has to come out **too generous**: the lower Wilson limit above 5%. The before window was built to be busier than the after window, so a mean against zero is not a mean of nothing. If the limit contains 5%, or lies below it, the bench cannot see a fault. The run stops. The threshold is not moved. The buzz score at those same seconds is printed and decides nothing.

## What is expected

Written before the run. "Holds" means the Wilson interval at p ≤ .05 contains 5%. A miss is reported. It is not repaired by changing a constant.

**Buzz starts, W0, both sizes.** The cue is a time of day. The listener's own rate is locally flat on a scale of two minutes, so after minus before is about 0 at the cue and at a moved cue.

| | Size 7 | Size 29 |
| --- | --- | --- |
| Zb, Zf | holds | holds |
| Zs | too strict | holds |
| Ta, Tn, S2, S20, Ck, In, Me, Mp, Oh, Rf | holds | holds |

Tn, S2 and S20 leave out a few minutes of a record that is many hours long. On a short coda exchange that omission is a large part of the file and the false alarms rise. Here it should not. A small excess on Zb, of the kind T-4217 found for a range of weeks, would still sit inside a wide interval at 2,000 studies or just outside it. Either one is reported as it prints. Rf has to hold: that is a stopping check.

**Buzz starts, W1.** The cue keeps the stranger's fraction of the hunt. Two possibilities, and the run is what separates them. They were not looked up in the records.

- If buzzes fill the hunt evenly, after minus before is about 0 inside the hunt. Every reading holds, at both sizes, except Zs at size 7, which is too strict wherever the mean is about 0.
- If buzzes prefer a fraction of the hunt, the mapping puts the cue there. Zb, Zf, Zs, Ta, Tn, S2, S20 and In then move the cue off that fraction or read the lean against zero, and they are too generous at both sizes. Ck moves it by only 2 to 20 minutes, so it is too generous if the preferred fraction is a narrow peak and holds if the peak is wider than that. Me and Mp keep the third of the hunt, so they are too generous if the peak is narrower than a third and hold if it fills the third. Oh keeps the fraction and holds. Rf holds, because a fresh stranger is mapped the same way.

**Hunt ends, W0.** The stranger's hunt end is not the listener's. Every reading holds, except Zs at size 7, which is too strict.

**Hunt ends, W1.** The cue sits on the listener's hunt end, where the after window is empty of marks and the before window is not. Zb, Zf, Zs, Ta, Tn, S2, S20, Ck, In, Me and Mp move the cue off that boundary or read the lean against zero. They are too generous at both sizes. Oh uses the ends of the other hunts, which have the same boundary, and holds. Rf holds.

**Plants, buzz starts.** Silence deletes buzzes and not clicks, so the click score should stay near its null rate. Ending the hunt deletes both, and only when the cue falls in a hunt, so it should show more in W1 than in W0. Share 0.5 should be found more often than share 0.2, and size 29 more often than size 7, by any reading that holds in that world. Zs at size 7 can miss a moderate plant because only a unanimous sign reaches .05. A reading that is too generous in the null can look sensitive at p ≤ .05 and less so at the honest cut-off. No number is promised for a plant. The first run is the result.

## What counts as failing

Decided now. A failed check is reported. No threshold is moved after the run.

The program stops, and the main table is not published, if any of these fails:

1. The counts under "Records" and "The unit" and "What a hunt is" do not match.
2. **Rf** on buzz starts in **W0**, at p ≤ .05, does not have 5% inside its Wilson limits, at size 7 or at size 29.
3. The busy check is not too generous at either size.

W1 is not a stopping check. If Rf misses 5% in W1, that is printed and not tuned. A rule found while coding is added at the end of this file, with the date, before the full run. A rule found afterwards is named on the page with the count under the other reading.

## What a false alarm above 5% would mean, and the rival

The comparison calls a structure that is not a response. For W0 the structure is a diel clock, or the edge of a record, or a test that is too narrow for 7 encounters. For W1 it is the shared hunt. The strongest rival is that W1 is tighter than real companions: hunt `k` is locked to hunt `k`, while two whales that are only deep at the same hour are looser. A high rate in W1 can then overstate the fault a real study would meet. A rate near 5% in W0 can understate it, because two real tags can still share weather, prey and an hour even when their dates differ. Moved strangers share none of those. [T-4217](../../tools/onset-bench.md) says the same of moved bouts.

## What this cannot show

- Whether any page's finding about whales is right. A comparison that is too generous does not make a result wrong, and one that holds does not make it right.
- A shared state tighter than W1, or looser than W0, including an hour, a noise or a prey field that both whales had on the same day.
- Sonar and playback. The main table keeps those minutes. The sensitivity cuts only at the first `Session` that is not `Baseline`, and `Baseline` can still hold sonar.
- Towed arrays, single click times, coda exchanges, and any score other than the two fixed here.
- That a window other than 120 s, or a hunt gap other than 480 s, would give the same rates.
- New encounters. Both sizes are drawn from these 29.

## Order and seeds

One study is a function of its seed. The number of processes does not change a p. Each worker uses one thread (`OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and `MKL_NUM_THREADS` set to 1).

`numpy.random.Generator(numpy.random.PCG64(seed))`. The study seed and the comparison index `b` (1 to 13 in the order Zb, Zf, Zs, Ta, Tn, S2, S20, Ck, In, Me, Mp, Oh, Rf) give the stream seed `(seed * 1000003 + b * 9176) mod 2^32`. The plant uses `b = 0`. Bootstrap position lists and sign-flip patterns are not taken from the study seed. They come from `random.Random(0)` and `random.Random(1)`, as above.

Encounter draw, then stranger draw, then the plant, then the comparisons in the order above. Each comparison has its own stream, so adding one does not move another.

| Cell | Seeds |
| --- | --- |
| Null, W0, size 7 | 0 to 1,999 |
| Null, W0, size 29 | 2,000 to 3,999 |
| Null, W1, size 7 | 4,000 to 5,999 |
| Null, W1, size 29 | 6,000 to 7,999 |
| Null, W0s, size 7 | 8,000 to 9,999 |
| Null, W0s, size 29 | 10,000 to 11,999 |
| Null, exposure cut, W0, size 29 | 12,000 to 13,999 |
| Null, exposure cut, W1, size 29 | 14,000 to 15,999 |
| Null, hunt ends, W0, size 7 | 16,000 to 17,999 |
| Null, hunt ends, W0, size 29 | 18,000 to 19,999 |
| Null, hunt ends, W1, size 7 | 20,000 to 21,999 |
| Null, hunt ends, W1, size 29 | 22,000 to 23,999 |
| Busy, size 7 | 24,000 to 25,999 |
| Busy, size 29 | 26,000 to 27,999 |
| Silence 0.2, then 0.5, then hunt-end 0.2, then 0.5 | 100,000 + 2,000 * c + 0 to 999, with `c` the cell index in that order, worlds W0 then W1, sizes 7 then 29 |

The click score uses the same seeds and the same cue times as the buzz score. It is not a new draw.

## How the program runs

`tools/tag_onset_bench.py` and `tools/test_tag_onset_bench.py`. Numpy is used, because a pure Python loop over these studies would take more than about 30 minutes on eight cores. The standard library does the counts, the hashes, the binomial coefficients and the Wilson limits.

```sh
python3 -I tools/test_tag_onset_bench.py
python3 -I tools/tag_onset_bench.py --quick
python3 -I tools/tag_onset_bench.py --checks
python3 -I tools/tag_onset_bench.py
```

`--quick` runs 40 null studies and 20 planted studies of each cell, with 40 chance sets instead of 200, and does not decide a stopping check. `--checks` runs the three stopping checks at full size and stops. The full command runs the checks first and, if they pass, the rest. The output is `experiments/tag-onset-bench/output.txt`. The page is `tools/tag-onset-bench.md`.

`false_alarm(test, world, size, studies, score, cue)` runs another person's comparison through the same studies. `test(study, rng)` returns one p. The study exposes the listener grids, the cue seconds and the encounter means.

## Notes after this plan

### 2027-01-01, while writing the program, before any full run

These rules were settled in the program. They do not change a threshold, a window, a world or a comparison.

1. The exposure cut keeps the integer seconds that start strictly before the cut, the last of them being `floor(cut - 1e-9)`. Circular shifts wrap on that shorter grid. Hunts keep their original numbers and their raw times. A mapped cue whose window does not fit the shorter grid is dropped. An audit tag with no minute rows, and a tag whose every minute is `Baseline`, keep the whole span. Minute-file ids that are not audit tags are ignored. 23 audit tags have a cut.

2. Clicking is the union of the `RC` intervals. The intervals are merged, painted onto the seconds, and capped at 1. A buzz is not clicking. A zero-length row adds no clicking. The hunt merge does keep a zero-length row: a point can sit in a gap and join two trains under the 480 s rule, and the 686 hunts were counted with those rows included.

3. Size 29 does not draw an encounter. The first numbers on stream 0 are the stranger indices. Size 7 draws seven encounter indices first, then one stranger per draw.

4. A repeated encounter in a size-7 study gets its own copy of the count arrays when a response is planted. The two votes do not share the deletions.

5. Me and Mp use one control draw, stream branch 10. Branch 11 is reserved and unused, so Oh stays on branch 12 and Rf on branch 13. The pooled reading uses those same controls. Both scores restart each comparison's stream, so the click score uses the same draws as the buzz score.

6. The thirds of a segment are cut at `length // 3` and `2 * (length // 3)` from its start. The last third holds the remainder.

7. For a hunt-end cue, Oh uses relative position 1. For a buzz it uses the cue second's fraction along the listener's hunt in raw time, clipped to [0, 1].

8. The busy check draws encounters as a study does, size 7 with replacement and size 29 fixed, then 40 eligible seconds without replacement, on stream 0. No stranger is drawn. Only Zb is computed. The buzz score at those seconds is printed and decides nothing.

9. Under the union in rule 2, the fewest busy-then-quiet seconds on a tag is 249. The 254 named above was counted before this program. 249 is not a stopping count. Every tag still has more than the 40 seconds the check draws. The stop remains the Wilson limit of Zb on the click score.

Numpy builds the score arrays and the chance sets. The counts, the hashes, the binomial test and the Wilson limits stay in the standard library. The table does not depend on the number of processes. Workers are forked from a parent that has already loaded the records.

### 2027-01-01, still before any table

The process pool could not start: creating its semaphore raised `PermissionError`. The studies then run on threads. Each study is still a function of its seed, and the fixed bootstrap lists and sign-flip lists are built once before the workers start. A run with `--jobs 1` does not use a pool. No rate had been read when this was added.

### 2027-01-02, after the full run

Added by the supervisor of the run, after the table had been read. Nothing above is changed, and no threshold, window, world or comparison of the plan is moved.

1. **A second count of the bands.** The plan counts a chance set as far when its score is at least as far from zero as the observed score. Where the chance sets are not centred on zero, that is not the question a control usually answers. `experiments/tag-onset-bench/rank.py` runs the twelve cells with nothing there again, on the same seeds and the same chance sets, and counts by the nearer side with the observed score as one more set: with `low` the sets at or below the observed score and `high` those at or above it, `p = min(1, 2 * (min(low, high) + 1) / 201)`. A tie, and a chance set with no cue left, count on both sides. This is `band_one` of `tools/onset_bench.py`. It is exploratory. The page prints both counts side by side. The planted cells and their honest cuts were not run under this count.

2. **A second program.** `experiments/tag-onset-bench/recount.py` recounts the census, and the bootstrap and the sign test for studies of all 29 encounters in W0 and W1, from this plan alone. Its random draws are its own.

3. **Corrections to the page, not to a rate.** The sentence on the exposure cut gave click-score rates under the words "buzz score". The page said depth and session marks exist for 29 tags: the minute file has 29 ids, 25 of them tags of the extract. A hunt was described as a train of regular clicks, where the rule above merges regular-click trains and buzzes.

4. **The placeholders.** When the pull request had its number, the placeholders for the owner, the track and the pull request in the first paragraph of this file were replaced by @lari4, T-5605 and #5605. The plan as first committed is `fdefbdeda7`.

5. **After a review of the pull request, 2 January.** A multi-agent review (revmux: three Claude reviewers and one Codex reviewer) found no fault in a rate. Its findings were in the helper `false_alarm` and in sentences of the page. `false_alarm` now refuses `share` without `how` and the reverse, a p that is not a number from 0 to 1, and a test that edits a shared record in place; its `score` argument now sets what `study.means()` returns. Ten tests were added, among them the rules that tell Tn, S2, S20, Ck, In and the matched third apart, and that an early hunt end stops at the end of its hunt. The full program and `rank.py` were run again afterwards and both outputs came out the same to the byte. On the page: the paragraph on the click score by the clock, the cue counts at hunt ends, the missing honest cuts, the reason given for long slides missing a plant, and the count of abstaining encounters.
