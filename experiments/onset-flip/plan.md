# Plan: does flipping the sign of whole weeks keep a 5% level for H2 with a state and with 25 weeks?

Written on 30 December 2026, before any new study named here was run. Owner @lari4. The plan, the program and its tests were written by an agy agent (Gemini 4 Neon) in a sandbox without network and without git, from a brief by Claude Code (Fable 5.2), which read them, checked the arithmetic, ran the tests and made the commits. No person has read this plan. Pull request [#5183](https://github.com/DenisSergeevitch/whales2human/pull/5183), track T-5183; the number was added with the second commit, when the draft existed.

**A check of methods. Exploratory.** Every recording here was used in earlier pages, and all outputs of [T-5134](../../tools/onset-level.md) are known before this plan (see [Seen before](#seen-before)). No whale is tested, no published result is rescored, no new reading of the real tables is needed, and no discovery or check of the progress bar can change.

## Why

[T-5134](../../tools/onset-level.md) tested four ways of taking a p for H2 (the change of listening whales across a slow-click onset, read against a plane on the minute and the last 15 s before, fitted in each recording). The old p from the range of weeks (P, [T-5080](../../tools/onset-lean.md)) was too generous in every world on fresh studies. The plan's rule chose leaving out one week at a time with Student's t (J) by sight on worlds of about 55 weeks. Counted after the run, J was too generous in worlds of 25 weeks made of 2023 (5.92% of 8,000 studies in R, lower 99% Wilson limit 5.28%) and in R of 2022 with 2024 once old studies were added (5.63% of 12,000).

Flipping the sign of whole weeks (**F**) was not caught as too generous for H2 in T-5134 (5.04 to 5.25% of 8,000 fresh studies per world of 2022 with 2024; 4.60 and 4.62% of 8,000 in R and U of 2023). Five gaps kept T-5134 from showing that F sits at 5%:

1. **No plan of its own.** F was preferred only after the run, when J failed on 25 weeks.
2. **No state worlds with 25 weeks.** On the 2023 tables only R and U were run, with no shared state and no sight check under a state.
3. **A coarse rule for the level.** T-5134 judged 4,000 studies per world by a 99% Wilson lower limit above 5% (236 or more, 5.90%). A method whose true rate is 5.5% passes a world 85.9 times in 100 under that rule.
4. **Shared seeds across worlds.** In T-5134 a study with one seed had the same weeks and moved bouts in all eight worlds, so the eight worlds acted nearer to two checks than eight.
5. **Coarse sign sets.** With 999 sign sets a true p of .05 is read with a Monte Carlo standard deviation of .0069. In @raphaelorlev's recount on [#5134](https://github.com/DenisSergeevitch/whales2human/pull/5134#issuecomment-8221109621), 200,000 sets gave p = .201 and .177 where 999 sets gave .201 and .185.

This plan fills all five gaps for **H2 with F**.

**Why H2 and not H.** [T-5080](../../tools/onset-lean.md) showed that H fails against a state of the last 15 s (its sight moves by +7.5 and −6.5 points), and [T-5134](../../tools/onset-level.md) already caught F as too generous for H on fresh studies alone (Q−: 5.81% of 8,000, lower 99% limit 5.17%). H is therefore not judged here.

**Closest results.** [T-5134](../../tools/onset-level.md), [T-5080](../../tools/onset-lean.md), [T-5027](../../tools/onset-planted.md), [T-4582](../../tools/onset-state.md) and [T-4217](../../tools/onset-bench.md), all on the same hunting tables of [T-2038](../../discoveries/slow-click-listeners.md).

The fields of a research plan that concern whales (acoustic distinction, caller, recipient, behaviour, horizon) do not apply to the made-up worlds: in every world here the onset is moved to a recording where no listener heard it, and any planted silence is made up.

**What this can resolve.** Whether F on H2 holds its 5% level within half a percentage point across independent worlds of about 55 weeks and about 25 weeks, with and without a shared state of the minute or of the last 15 s, without giving up its sight of a made-up silence. It passes no check of the progress bar, whatever comes out.

## Records

The nine tables of [T-2038](../../discoveries/slow-click-listeners.md) by @abarsegov, unchanged, in [`experiments/slow-listeners/`](../slow-listeners/), made from AEON recordings of the Northeast Channel ([S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks)). Copied from [the plan of T-4217](../onset-bench/plan.md#records); the program stops on any other file.

| File | SHA-256 |
| --- | --- |
| 2022-bouts.csv | `878f60ef1afe452a83ef5816ed780e85558904712715928db47b3d4b824498c4` |
| 2022-listeners.csv | `01e179d55243d1827a63ee76e056ce7fdfdd1058361b3facabc45f975d35ddc4` |
| 2022-recordings.csv | `22ec33ad9579764df90b7f5d3177e659757175592b4c7417262e843241182fa0` |
| 2023-bouts.csv | `173ab1419467840f841c5035e98b006350da9f2a594736bb25e9c401c1a4456b` |
| 2023-listeners.csv | `43efac6587e6ae61284d1f19120b24bb905b542831c3fabddf20fc2ed9d9a919` |
| 2023-recordings.csv | `fdcc87b1291b2166dc0f486262f3da84774782bb155b7d290681914793d95c4d` |
| 2024-bouts.csv | `65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31` |
| 2024-listeners.csv | `9c61016fb902dd0abf1f399e08a63284492d5b171a97932cc2da00efd3ee6e40` |
| 2024-recordings.csv | `62cef8f0a606af10ee9e07f8a38aafa64662bd86eb1b370f0af50131019fa5e9` |

Two record sets, never mixed:

- **test** (2022 with 2024): 615 recordings with a bout in 63 weeks; 59 weeks hold a recording with a listener. A redrawn study draws 59 weeks with replacement and has about 55.5 weeks with a beginning that has a listener.
- **development** (2023): 275 recordings with a bout in 29 weeks; 26 weeks hold a recording with a listener. A redrawn study draws 26 weeks with replacement and has about 24.8 weeks with a beginning that has a listener.

Words, copied from [the plan of T-5027](../onset-planted-state/plan.md#records):

- A **recording** is one row of `recordings.csv` with its length in seconds. Every recording with a bout is 293 or 533 s long.
- A **bout** is one row of `bouts.csv`: `begin`, `end` and `gap` in seconds.
- A **listener** is one row of `listeners.csv` with `who` equal to `listener`. Character *k* of `clicks_in_5s`, read as a base-36 digit, is its number of clicks in **step** *k*, the seconds from 5*k* to 5*k* + 5. A step is **active** with two clicks or more.
- The **week** of a recording is the whole number of minutes from 1970 to the time in its name (UTC), divided by 10,080 and rounded down.
- A **beginning**: the bouts of a recording sorted by `(begin, end, gap)`. A bout counts if `begin` is strictly more than 90 s after the `begin` of the bout before it in that recording (counted or not) and 60 ≤ `begin` ≤ length − 60.
- A **case** is one listener of the recording at one beginning.

## H2, the comparison being judged

Copied from [the plan of T-5080](../onset-lean/plan.md#the-four-comparisons), computed by [`experiments/onset-lean/lean.py`](../onset-lean/lean.py) unchanged.

For a recording of a study with *n* listeners and a step *j*, with the records as they are when H2 reads them:

- *B*(*j*) is the number of active steps among steps *j* − 12 to *j* − 1, summed over all listeners of the recording (the minute before).
- *Q*(*j*) is the same among steps *j* − 3 to *j* − 1 (the 15 s before).
- *C*(*j*) is the number of active steps among steps *j* to *j* + 11, summed over all listeners, minus *B*(*j*) (the change that A reads).

The **seconds** of a recording are the whole seconds *u* = 60, 61, … up to length − 60, each mapped to step `round(u / 5)` (Python's round-half-to-even; whole seconds divided by 5 never tie). *N* is their count: 174 for a 293-s recording and 414 for a 533-s recording. The onset step of a beginning is *i* = `round(begin / 5)`.

Over the *N* seconds of the recording (each second counted once), let Σ*B*, Σ*Q*, Σ*C*, Σ*B*², Σ*Q*², Σ*BQ*, Σ*BC*, Σ*QC* be the exact integer sums, and:

- S<sub>BB</sub> = *N* Σ*B*² − (Σ*B*)², S<sub>BC</sub> = *N* Σ*BC* − Σ*B* Σ*C*,
- S<sub>QQ</sub> = *N* Σ*Q*² − (Σ*Q*)², S<sub>BQ</sub> = *N* Σ*BQ* − Σ*B* Σ*Q*, S<sub>QC</sub> = *N* Σ*QC* − Σ*Q* Σ*C*,
- D = S<sub>BB</sub> S<sub>QQ</sub> − S<sub>BQ</sub>².

At step *j*:

- If D > 0: b = (S<sub>BC</sub> S<sub>QQ</sub> − S<sub>QC</sub> S<sub>BQ</sub>) / D and q = (S<sub>QC</sub> S<sub>BB</sub> − S<sub>BC</sub> S<sub>BQ</sub>) / D, and the forecast is Σ*C* / *N* + b (*B*(*j*) − Σ*B* / *N*) + q (*Q*(*j*) − Σ*Q* / *N*).
- If D = 0 and S<sub>BB</sub> > 0: the forecast of H, Σ*C* / *N* + (S<sub>BC</sub> / S<sub>BB</sub>) (*B*(*j*) − Σ*B* / *N*).
- If D = 0 and S<sub>BB</sub> = 0: Σ*C* / *N*.

The **residual** of a beginning at onset step *i* is *C*(*i*) minus the forecast at *i*.

Residuals and cases are summed by week of the study. A week of the study is one draw of a week (so a week drawn twice counts as two weeks), ordered by draw index (on the tables as they are, ordered by calendar week). Only weeks with at least one beginning that has a listener count. With *W* such weeks, *n*<sub>w</sub> the sum of H2 residuals of week *w*, and *c*<sub>w</sub> its cases: T = Σ*n*<sub>w</sub>, K = Σ*c*<sub>w</sub>, and the score is T / (12 K) (printed in points of 100, i.e., 100 × T / (12 K)).

## The worlds

Sixteen worlds in total: the same eight world constructions on **test** (2022 with 2024, about 55 weeks) and on **development** (2023, about 25 weeks), all with weeks redrawn, made by [`tools/onset_bench.py`](../../tools/onset_bench.py) unchanged.

**Moved bouts, weeks redrawn** (copied from [the plan of T-4217](../onset-bench/plan.md#records-where-nothing-is-there) with its note 11). Take all recordings of the set that have a bout. Group them by season and by length (under 400 s or not). Sort each group by recording name, shuffle it into a ring, and give every recording all bouts of the next recording in its ring. Then take the sorted list of weeks that hold a recording with a listener (59 weeks on `test`, 26 on `development`) and draw as many weeks with replacement. A recording in a week drawn for the *m*-th time gets the bouts of the recording *m* places on in its ring; if *m* is a multiple of the ring size, it gets none.

**A new time for every beginning** (copied from [the plan of T-4582](../onset-shared-state/plan.md#part-2-a-state-of-the-minute-the-onset-is-put-where-the-listeners-were-busy-or-quiet) with its notes 4 and 5). After the bouts are moved, for every unit of the study with a listener, take the beginnings of the bouts it was given, in the order of `(begin, end, gap)`. Each gets a new whole second *u* from 60, 61, … up to length − 60, drawn with weight exp(β × *z*(`round(u / 5)`)), where for a recording with *n* listeners, *z*(*i*) is the share of active steps over all listeners in the window:

- `minute`: active steps among *i* − 12 to *i* − 1, divided by 12*n*.
- `quarter`: active steps among *i* − 3 to *i* − 1, divided by 3*n*.

The weights are summed in order from *u* = 60 upward, and *u* is the first second whose running sum is strictly above `random()` times the total (the last second if none is). Each beginning becomes `(float(u), u + end − begin, gap)`. Non-beginning bouts are dropped, and the rules of a beginning are applied again to the new bouts.

**Where the fitted state constants come from** (copied from [the plan of T-5027](../onset-planted-state/plan.md#the-worlds), using [`experiments/onset-shared-state/state.py`](../onset-shared-state/state.py) and [`experiments/onset-shared-state/extra.py`](../onset-shared-state/extra.py)). On the tables of each record set as they are, every bout in its own recording: for each beginning with onset step *i* = `round(begin / 5)`, let *x* be the active steps of all listeners in the window before *i* (12 steps for `minute`, 3 steps for `quarter`) and *c* the mean of that sum over all whole seconds *u* from 60 to length − 60. The excess is Σ(*x* − *c*) / (width × cases), with a 95% range given by the 26th and 975th of the 1,000 sorted week-bootstrap draws of T-4217 (`random.Random(0)`). For each end of that range, β solves Σ *m* × (Σ exp(β *z*) *x* / Σ exp(β *z*) − *c*) / (width × cases) = target, by bisecting [−8, +8] sixty times (where *m* is the number of beginnings in the recording). The fitted strengths are computed again at runtime and used with full floating-point precision; the program stops unless all eight match their three-digit values below.

- **test** (2022 with 2024, 54 weeks with a case): excess of the minute before −0.09 points (−0.94 to +0.82), fitted β = **−0.596** and **+0.511**; excess of the quarter before +0.17 points (−1.53 to +1.68), fitted β = **−0.396** and **+0.411** (already printed in T-4582, T-5027, T-5080 and T-5134).
- **development** (2023, 25 weeks with a case): excess of the minute before +0.42 points (−0.68 to +1.50), fitted β = **−0.508** and **+1.078** (already printed in T-4582 `output.txt`); excess of the quarter before −0.06 points (−1.85 to +1.08, already printed in T-4582 `output.txt`), fitted β = **−0.542** and **+0.304** (computed by the same `fitted_quarter` rule from pre-onset steps only, reading no outcome).

| World | Meaning | `test` (2022 with 2024, ~55 weeks) | `development` (2023, ~25 weeks) |
| --- | --- | --- | --- |
| `R` | Moved bouts at their own times | `state=None` | `state=None` |
| `U` | Every beginning at a second drawn evenly | `("minute", 0.0)` | `("minute", 0.0)` |
| `M-` | `minute`, low end of that set's 95% range | `("minute", -0.596)` | `("minute", -0.508)` |
| `M+` | `minute`, high end of that set's 95% range | `("minute", +0.511)` | `("minute", +1.078)` |
| `Q-` | `quarter`, low end of that set's 95% range | `("quarter", -0.396)` | `("quarter", -0.542)` |
| `Q+` | `quarter`, high end of that set's 95% range | `("quarter", +0.411)` | `("quarter", +0.304)` |
| `M-1` | `minute`, fixed strength −1 | `("minute", -1.0)` | `("minute", -1.0)` |
| `M+1` | `minute`, fixed strength +1 | `("minute", +1.0)` | `("minute", +1.0)` |

Note on `M+1` in 2023: on `test`, β = ±1 lies beyond what the 95% range allows; on `development`, +1.000 lies slightly inside the high end (+1.078) and is kept as a fixed-strength point for symmetry across the two record sets.

## The sight (planted silences)

So that a 5% level is not bought with blindness, two made-up silences are planted in all 16 worlds, by the exact rule of [T-4217](../onset-bench/plan.md#planted-responses) (with its note 7) and [T-5027](../onset-planted-state/plan.md#the-responses), after the onsets have their place and before H2 reads the records:

- **Silence at 5%:** for every unit and every beginning with onset floor step *f* = `floor(begin / 5)`, each listener in the order of the table draws one `random()`; if below 0.05, its click counts in steps *f* through `min(f + 12, n − 1)` (13 steps, 65 s) are set to 0.
- **Silence at 10%:** the same with threshold 0.10.

A later beginning of the same recording is planted on top of an earlier one. Two copies of a recording in a redrawn study are planted independently. An exchange of clicks between two listeners (30%) is not run here: [T-5080](../../tools/onset-lean.md) and [T-5134](../../tools/onset-level.md) already established that H2 is a mean over listeners and finds a click-preserving exchange only at its null rate.

**Order of random numbers in a study.** One `random.Random(seed)` per study: (1) shuffle each group ring in the order `(season, length >= 400)`; (2) draw the weeks with replacement; (3) if the world has a state (all worlds except `R`), draw one `random()` per beginning by unit (drawn week, then recording name) and by `(begin, end, gap)`; (4) if a silence is planted, draw one `random()` per listener per beginning in the same unit order. H2 and J take no random number.

## Flipping the sign of whole weeks (F), and what J and P are run for

**F, flipping the sign of whole weeks (the method judged here).** If nothing is there and the week residual sums *n*<sub>w</sub> are independent and symmetric around zero, randomly flipping the sign of each whole week produces sums with the same distribution as T = Σ*n*<sub>w</sub>.

- **Number of sign sets:** *B* = **19,999** (20,000 including the observed signs).
  - With 999 sets (T-5134), a true p of .05 has Monte Carlo standard deviation √(0.05 × 0.95 / 999) = **0.00690**, and p moves in steps of .001.
  - With 19,999 sets, p = (*k* + 1) / 20,000 moves in steps of .00005, a true p of .05 has Monte Carlo standard deviation √(0.05 × 0.95 / 19,999) = **0.00154** (4.5× smaller), and the cut-off p ≤ .05 falls on an exact integer count: *k* ≤ **999** (since 1,000 / 20,000 = 0.05000 and 1,001 / 20,000 = 0.05005).
- **How the signs are drawn, exactly.** For each distinct week count *W* ≥ 1, initialize one fresh `random.Random(0)`. Draw *B* = 19,999 sets of *W* signs in order: set after set, and within each set week after week in the order of the *W* weeks of the study, calling `rng.getrandbits(1)` once per week: sign is +1 if the bit is 1 and −1 if the bit is 0. The sign table depends on *W* alone (just as `ob.draws(W)` of T-4217 and `level.signs(W)` of T-5134 do; its first 999 rows are identical to T-5134).
- **Score, p and found.** If *W* = 0, p<sub>F</sub> = 1 and the study is not found. Otherwise, let *k* be the number of sets *r* ∈ {1, …, 19,999} for which |Σ<sub>w</sub> sign<sub>r,w</sub> × *n*<sub>w</sub>| ≥ |T| − 10⁻⁹. Algebraically Σ<sub>w</sub> sign<sub>r,w</sub> × *n*<sub>w</sub> = 2 × Σ<sub>sign<sub>r,w</sub>=+1</sub> *n*<sub>w</sub> − T, which agrees to machine precision (~10⁻¹⁴, five orders of magnitude below the 10⁻⁹ tie room). Then p<sub>F</sub> = (*k* + 1) / 20,000, and the study is **found** if p<sub>F</sub> ≤ .05 + 10⁻¹², equivalently *k* ≤ 999. For the found indicator alone, stopping the loop as soon as *k* reaches 1,000 is mathematically identical to scanning all 19,999 sets.

**J, leaving out one week at a time (reference and positive control only; decides nothing about F).** Copied from [the plan of T-5134](../onset-level/plan.md#four-ways-of-taking-the-p): θ = T / K, θ<sub>w</sub> = (T − *n*<sub>w</sub>) / (K − *c*<sub>w</sub>), *m* = (1 / *W*) Σθ<sub>w</sub>, *v* = ((*W* − 1) / *W*) Σ(θ<sub>w</sub> − *m*)². If *W* < 2 or *v* ≤ 0, p<sub>J</sub> = 1; otherwise *t* = θ / √*v* and p<sub>J</sub> is the two-sided p of Student's *t* with *W* − 1 degrees of freedom: I<sub>x</sub>((*W* − 1)/2, 1/2) at *x* = (*W* − 1) / (*W* − 1 + *t*²). Found at p<sub>J</sub> ≤ .05 + 10⁻¹². J costs ~0.01 ms per study and is run on every new study for two reasons: (1) as a positive control to verify that the sharper level rule catches J's known inflation on 25-week worlds and tests J on the 25-week state worlds and 55-week worlds; (2) to measure how much sight F gives up relative to J on the exact same studies. J does not enter any verdict on F.

**P, the old range of weeks of T-5080.** Run **only** in the stopping check (Check 3) against T-5134's kept counts. Not run on the new studies, because T-5134 already showed P is too generous in every world (6.19 to 6.64% on `test`, 7.36 to 8.28% on `development`).

## Seeds

### Seed ranges already used by earlier onset studies (excluded here)

Found by reading every plan, program, `extra.py`, `recount.py` and kept output under `experiments/onset-*` and `tools/onset_bench.py`:

| Seed range | Where used |
| --- | --- |
| `0` to `1,999` | T-4217 (`tools/onset_bench.py`), T-4582 (`state.py`, `extra.py`), T-5027 (`planted.py`, `extra.py`, `recount.py`), T-5080 (`lean.py`, `extra.py`, `recount.py`), T-5134 (`level.py`, `recount.py`) — null studies |
| `10,000` to `14,999` | T-4217 (`tools/onset_bench.py`, `extra.py`), T-5027 (`planted.py`, `extra.py`, `recount.py`), T-5080 (`lean.py`, `extra.py`, `recount.py`), T-5134 (`level.py`, `recount.py`) — planted studies |
| `20,000` to `39,999` | T-4217 (`experiments/onset-bench/extra.py apart`) — 20,000 null studies on 2023 |
| `424,242` (+ *n*) | T-4217 (`experiments/onset-bench/recount.py`, `BOOT_SEED`) — week-draw generator |
| `500,000` to `501,999` | T-4582 (`recount.py`, `extra.py seeds`), T-5027 (`recount.py`) — null studies |
| `600,000` to `604,999` | T-5027 (`recount.py`) — planted studies |
| `700,000` to `701,999` | T-5080 (`recount.py`), T-5134 (`recount.py --own-seeds`) — null studies |
| `800,000` to `804,999` | T-5080 (`recount.py`), T-5134 (`recount.py --own-seeds`, `extra.py equal`) — planted studies |
| `1,000,000` to `1,014,999` | T-5027 (`extra.py`), T-5080 (`extra.py`) — `seed + 1,000,000` for freshly drawn bands |
| `2,000,000` to `2,003,999` | T-5134 (`level.py`, `recount.py`, `extra.py`) — fresh null studies on 2022 with 2024 |
| `3,000,000` to `3,003,999` | T-5134 (`recount.py --own-seeds`, `extra.py equal`) — second program's fresh null studies on 2022 with 2024 |
| `4,000,000` to `4,003,999` | T-5134 (`recount.py --beside-2023`, `extra.py small`) — 2023 null studies, first set |
| `4,010,000` to `4,013,999` | T-5134 (`recount.py --beside-2023`, `extra.py small`) — 2023 null studies, second set |
| `4,100,000` to `4,104,999` | T-5134 (`recount.py --beside-2023`, `extra.py small`) — 2023 planted studies |
| `7,000,000` to `7,039,999` | T-4217 (`recount.py`, `extra.py larger`) — 2,000 and 40,000 null studies |
| `7,100,000` to `7,119,999` | T-4217 (`extra.py apart`) — 20,000 null studies on 2023 |
| `8,000,000` to `8,004,999` | T-4217 (`recount.py`, `SEED_BASE['silence']`) — silence planted studies |
| `9,000,000` to `9,004,999` | T-4217 (`recount.py`, `SEED_BASE['exchange']`) — exchange planted studies |
| `9,900,000` to `9,900,999` | Reserved and excluded here: `9,900,000` to `9,900,039` were timed before this plan to measure study cost, with no p or count read or printed |

Other single seeds in the onset folders: `0` (week draws in `onset_bench.py`, signs in `level.py`), `1` (`onset-bench/extra.py band`, `onset-shared-state/extra.py day`), `20,261,230` (internal self-tests in `onset-lean/recount.py` and `onset-level/recount.py`), and `42` and `1,224` in the unrelated `experiments/onset-order/`.

### Seed ranges for this plan (all fresh, disjoint across every world and every cell)

Every cell `(record set, world, response)` gets its own disjoint block starting at `10,000,000` (`100,000` apart by world, `1,000,000` apart by block). No seed overlaps any earlier study, no two worlds share a seed, and no null cell shares a seed with a planted cell. Total: 720,000 unique seeds (`10,000,000` to `15,704,999`).

| Block | Record set | Kind | Studies per world | World index *j* = 0…7 (`R`, `U`, `M-`, `M+`, `Q-`, `Q+`, `M-1`, `M+1`) |
| --- | --- | --- | ---: | --- |
| 10M | `test` | nothing there | 35,000 | `10,000,000 + 100,000 * j` to `+ 34,999` (`10,000,000..10,034,999` through `10,700,000..10,734,999`) |
| 11M | `development` | nothing there | 35,000 | `11,000,000 + 100,000 * j` to `+ 34,999` (`11,000,000..11,034,999` through `11,700,000..11,734,999`) |
| 12M | `test` | silence at 5% | 5,000 | `12,000,000 + 100,000 * j` to `+ 4,999` (`12,000,000..12,004,999` through `12,700,000..12,704,999`) |
| 13M | `development` | silence at 5% | 5,000 | `13,000,000 + 100,000 * j` to `+ 4,999` (`13,000,000..13,004,999` through `13,700,000..13,704,999`) |
| 14M | `test` | silence at 10% | 5,000 | `14,000,000 + 100,000 * j` to `+ 4,999` (`14,000,000..14,004,999` through `14,700,000..14,704,999`) |
| 15M | `development` | silence at 10% | 5,000 | `15,000,000 + 100,000 * j` to `+ 4,999` (`15,000,000..15,004,999` through `15,700,000..15,704,999`) |

## Number of studies per world, and the rules for level and sight

### Derivation of *N* = 35,000 null studies per world

Because 16 independent worlds are judged together, a 99% Wilson interval per world (one-sided upper tail 0.5%) would falsely call a true 5.0% method too generous in at least one of 16 worlds about 1 − (1 − 0.0052)¹⁶ = 8.0% of the time. We therefore use a **99.5% Wilson interval** (*z* = `2.8070337683438`, one-sided upper tail 0.25%), which keeps the false-failure probability across all 16 independent worlds near 4% (matching T-5134's intended ~4%).

We require the rule to catch a true rate of **5.5%** (half a percentage point above 5%) in any single world with a chance of **at least 90%**. By the normal approximation for separating *p*₀ = 0.050 from *p*₁ = 0.055 at one-sided *z*<sub>0.9975</sub> = 2.8070 and power 0.90 (*z*<sub>0.90</sub> = 1.2816):

> *N* ≈ [(2.8070 × √(0.05 × 0.95) + 1.2816 × √(0.055 × 0.945)) / 0.005]² = [(0.6118 + 0.2922) / 0.005]² = (180.79)² ≈ 32,685.

Rounding up cleanly gives ***N* = 35,000 studies per world**.

With *N* = 35,000 and *z* = `2.8070337683438`, the 99.5% Wilson limits turn at:

- **Too generous in a world:** *k* ≥ **1,865** of 35,000 (**5.329%**, 99.5% Wilson 5.002 to 5.676%; 1,864 gives 4.999 to 5.673%).
- **Too strict in a world:** *k* ≤ **1,635** of 35,000 (**4.671%**, 99.5% Wilson 4.365 to 4.998%; 1,636 gives 4.368 to 5.001%).

Exact binomial probabilities at *N* = 35,000:

| True rate | P(too generous, *k* ≥ 1,865) in 1 world | In ≥ 1 of 8 independent worlds | In ≥ 1 of 16 independent worlds | P(too strict, *k* ≤ 1,635) in 1 world |
| --- | ---: | ---: | ---: | ---: |
| 5.0% | 0.27% | 2.13% | 4.22% | 0.23% |
| 5.1% | 2.73% | 19.87% | 35.79% | — |
| 5.2% | 14.21% | 70.66% | 91.39% | — |
| 5.3% | 40.90% | 98.51% | 99.98% | — |
| 5.4% | 72.60% | > 99.99% | > 99.99% | — |
| **5.5%** | **92.25%** | **> 99.99%** | **> 99.99%** | — |
| 5.6% | 98.73% | > 99.99% | > 99.99% | — |
| 4.6% | — | — | — | 74.31% |
| **4.5%** | — | — | — | **94.00%** |

Compare with T-5134 (4,000 studies, 99% Wilson): there a true rate of 5.5% was caught in only 14.15% of runs (passing 85.85%). Here it is caught in **92.25%** of runs in a single world.

### Rules for level, sight and usability of H2 with F

- **Too generous in a world:** lower 99.5% Wilson limit > 5% (*k* ≥ 1,865 of 35,000).
- **Too strict in a world:** upper 99.5% Wilson limit < 5% (*k* ≤ 1,635 of 35,000). Reported for every world. Being too strict does not fail the level check (it never inflates false alarms), provided sight stays above the floors below.
- **F keeps its level on 2022 with 2024** if it is too generous in none of the 8 `test` worlds.
- **F keeps its level on 2023** if it is too generous in none of the 8 `development` worlds.
- **F keeps its level overall** if it is too generous in none of the 16 worlds.
- **Sight stability and non-blindness** (5,000 studies per world, 95% Wilson half-width ≤ 1.4 points):
  - **Holds its sight under a state:** in both record sets and for both silences (5% and 10%), the studies found by F in each of the four fitted ends (`M-`, `M+`, `Q-`, `Q+`) lie **fewer than 250 studies of 5,000 (5 percentage points)** from `U`, checked in whole numbers as `20 * abs(k_w - k_U) < n_sight` (16 cells total: 8 on `test`, 8 on `development`). Because worlds do not share seeds, the unpaired two-sample z-score `apart(k_w, k_U, n)` is printed beside it for reference.
  - **Not bought with blindness (minimum sight floors in `U`):** on `test`, F finds the silence at 5% in at least 35% of studies (≥ 1,750 of 5,000) and the silence at 10% in at least 85% (≥ 4,250 of 5,000); on `development`, at least 18% (≥ 900 of 5,000) and at least 55% (≥ 2,750 of 5,000).
- **H2 with F is usable on both sizes** if F keeps its level overall and satisfies both sight rules above.

## What is reported

1. **Design and stopping checks:** all 16 worlds with their fitted strengths, seed ranges, study counts, sign-set count (19,999), Wilson thresholds, and the outcomes of Checks 1, 2 and 3.
2. **Level (nothing there, 16 worlds × 35,000 studies):** for each record set and world: mean weeks *W*, seed range, F found count, share (%), 99.5% Wilson limits (%), flag (`generous` / `strict` / blank), and count (and share) with score below 0. Beside it for reference: J's found count, share (%), 99.5% Wilson limits (%), flag, below-0 count, and F-vs-J agreement on the same studies (both, F alone, J alone). Summary of generous and strict worlds per set and overall.
3. **Sight (silences at 5% and 10%, 16 worlds × 5,000 studies each):** for each record set, silence and world: seed range, F found count, share (%), 95% Wilson limits (%), difference from `U` in studies and points, unpaired z-score against `U`, and `*` if 5 points or more from `U`. Beside it for reference: J's found count, share (%) and difference `F − J`.
4. **Verdicts:** level verdicts (2022 with 2024, 2023, overall), sight verdicts (fitted-end stability and U floors), usability of H2 with F, and the verdict (`came out` / `DID NOT COME OUT`) of each of the five expectations.
5. **Reference reading of the real tables with 19,999 sign sets** (full run only; already known, decides nothing).

## What counts as failing (stopping checks)

The program stops before making any new study, and publishes no table, if any of these fails. All are arithmetic.

1. **Check 1 (Tables as they are):** SHA-256 of all nine CSV files and the published counts of T-2038, T-3274 and T-2748 on both sets (`ob.published()`).
2. **Check 2 (Student's *t* and fitted strengths):** `level.check_t()` passes (Student's *t* within 10⁻⁶ at four known places, hand-worked J weeks within 10⁻⁹), and the eight fitted state strengths match their three-digit values: `test` `M-` −0.596, `M+` +0.511, `Q-` −0.396, `Q+` +0.411; `development` `M-` −0.508, `M+` +1.078, `Q-` −0.542, `Q+` +0.304.
3. **Check 3 (Reproducing kept counts of T-5134):** With 999 sign sets, the program must reproduce 15 kept study counts from [`experiments/onset-level/output.txt`](../onset-level/output.txt) and [`experiments/onset-level/extra.txt`](../onset-level/extra.txt) (both verified against those files and recomputed by this program's own worker) and the real-table H2 reading of T-5134:
   - `test R`, null, seeds `2,000,000..2,003,999` (4,000 studies): H2 P = **282**, J = **223**, F (999) = **222** (`output.txt`).
   - `test M-`, null, seeds `2,000,000..2,003,999` (4,000 studies): H2 P = **239**, J = **202**, F (999) = **194** (`output.txt`).
   - `test U`, silence at 5%, seeds `10,000..14,999` (5,000 studies): H2 P = **2,183**, J = **2,060**, F (999) = **1,994** (`output.txt`).
   - `development R`, null, seeds `4,000,000..4,003,999` (4,000 studies): H2 P = **343**, J = **254**, F (999) = **197** (`extra.txt`).
   - `development U`, null, seeds `4,000,000..4,003,999` (4,000 studies): H2 P = **290**, J = **202**, F (999) = **176** (`extra.txt`).
   - Real tables, H2 all recordings (`extra.txt`, `other`): `test` −0.66 points, P = .156, J = .227, F (999) = .201; `development` −0.85 points, P = .124, J = .126, F (999) = .185.

Check 3 is skipped under `--quick` (which is for a fast trial only and prints no final verdict on the plan).

## What is expected, and what would count against it

1. **Level on 2022 with 2024 (~55 weeks).** F keeps its level in all eight `test` worlds (fewer than 1,865 of 35,000 in each) and is too strict in none (more than 1,635 in each). *Against it:* 1,865 or more in any world, or 1,635 or fewer in any world. Note: in `test R` the known −0.08-point lean pushes the rate upward (T-5134 saw 5.11% of 8,000 fresh and 5.35% of 12,000 with old seeds); if that lean puts the true rate near 5.4–5.5%, this check will likely catch `R`, and catching `R` counts against Expectation 1 because `R` is the world nearest the tables as they are.
2. **Level on 2023 (~25 weeks).** F is too generous in none of the eight `development` worlds (fewer than 1,865 of 35,000 in each), and no world falls below 4.3% (more than 1,505 of 35,000). Because T-5134 saw 4.60% in R and 4.62% in U (of 8,000), being called too strict (≤ 1,635, ≤ 4.67%) in one or more 2023 worlds is plausible and does not count against keeping the level, whereas falling below 4.3% would show marked strictness. *Against it:* 1,865 or more in any world, or 1,505 or fewer in any world.
3. **Side of what is found.** In `test R`, strictly more than half of the studies found by F have score < 0 (the −0.08-point lean of moved bouts at their own times). In `test U`, `development R` and `development U`, the share below 0 lies in 45 to 55% of the studies found by F. *Against it:* `test R` at or below half, or any of the three symmetric worlds outside 45 to 55%.
4. **Positive control: J is caught by the sharper rule.** On the same 35,000 studies per world, J is caught as too generous (≥ 1,865 of 35,000) in at least one world of `test` (where T-5134 saw 5.19 to 5.42% on 8,000 fresh studies) and in at least four worlds of `development`, including `development R` (where T-5134 saw 5.92%). *Against it:* J caught in 0 `test` worlds, fewer than 4 `development` worlds, or not caught in `development R`.
5. **Sight of H2 with F on both record sets.** In `U`: silence at 5% found in 37 to 43% of 5,000 studies on `test` and 19 to 26% on `development`; silence at 10% in 86 to 92% on `test` and 57 to 65% on `development`. And all 16 fitted-end cells (`M-`, `M+`, `Q-`, `Q+` × 2 silences × 2 sets) lie fewer than 250 studies of 5,000 from `U`. *Against it:* any `U` share outside its band, or any of the 16 fitted-end cells 250 studies or more from `U`.

## No new reading of the real tables

No new reading of the real tables is needed. The reading of H2 by F on the tables of T-2038 is already known from [T-5134](../../tools/onset-level.md#the-reading-of-the-tables-as-they-are) and @raphaelorlev's recount on [#5134](https://github.com/DenisSergeevitch/whales2human/pull/5134#issuecomment-8221109621):

- **2022 with 2024:** −0.66 points (1,047 cases, 449 beginnings, 54 weeks), p = .201 with 999 sign sets and p = .201 with 200,000 sign sets.
- **2023:** −0.85 points (559 cases, 210 beginnings, 25 weeks), p = .185 with 999 sign sets and p = .177 with 200,000 sign sets.

Nothing in this plan gates or alters that reading. At the end of a full run, `flip.py` prints those two scores with their 19,999-set p for reference only; it decides nothing.

## Strongest rival explanations of a pass, and what this cannot show

- **Worlds tailor-made for H2 and F.** The 16 worlds redraw weeks independently with replacement from the same 59 and 26 weeks of one site (AEON Northeast Channel, one detector, 5-s steps, 293- and 533-s recordings) and place onsets by an exponential tilt on *B* and *Q* — the exact two quantities on which H2 fits a plane. Redrawing weeks independently creates week-level independence by construction. A pass here does **not** guarantee 5% under: correlation across weeks (e.g., seasonal drift or shared group attendance), a state driven by covariates not visible in the listeners' own clicks, a strongly nonlinear state, or fewer than 25 weeks (such as the 16-week 5-minute subset of 2023) or heavily imbalanced week weights.
- **Small inflation below half a point.** Even at *N* = 35,000, a true rate of 5.2% passes a single world 86% of the time (though it is caught in at least one of 16 independent worlds 91% of the time if uniform across worlds). "Keeps its level" means "no inflation of 0.5 points or more caught", not "proved to sit at exactly 5.00%".
- **Selection on known records (exploratory).** F was chosen for this plan after seeing T-5134's outputs. Although every study seed here is fresh, the underlying recordings are the exact same recordings that T-5134 drew from. Independent archives or populations are not tested here.
- **One fixed sign table per *W*.** Reusing `random.Random(0)` for each *W* makes every study's p a deterministic function of its week sums, with Monte Carlo SD .00154 at p = .05. It does not draw fresh signs per study.
- **In-recording fit and made-up silences.** H2 is still fitted on the whole recording (the minute after each onset included), taking away about a quarter of a 65-s silence. Sight is measured only for a uniform 65-s silence, not shorter, later, rising or state-dependent responses.

## Seen before

- Every page, plan, program, second count and kept output of T-2038, T-4217, T-4582, T-5027, T-5080 and T-5134, including:
  - F (999 sets) on H2 in all eight `test` worlds: 4,000 fresh studies in `level.py`, 4,000 fresh in `recount.py`, and 4,000 old studies (5.04 to 5.25% of 8,000 fresh; 4.99 to 5.35% of 12,000; 5.13% pooled across 64,000 fresh studies).
  - F (999 sets) on H2 in `development` R and U: 8,000 null studies each (4.60% and 4.62%), and 5,000 planted studies each for 5% and 10% silence (22.5 and 22.7%; 63.3 and 61.1%).
  - Sight of H2 with F (999 sets) on `test` in all eight worlds (39.6 to 40.8% in U and the four ends for 5% silence; 89.2 to 89.8% for 10% silence).
  - The real-table reading of H2 by F with 999 sets (.201 and .185) and with 200,000 sets (.201 and .177).
  - The pre-onset minute and quarter excesses of both `test` and `development` (`experiments/onset-shared-state/output.txt`), and the fitted `quarter` strengths of `development` (−0.542 and +0.304) computed from those pre-onset steps for this plan without reading any score or outcome.
- **New in this plan (never run):**
  - Every study in the seed blocks `10,000,000` to `15,704,999`, with disjoint seeds across all 16 worlds and all 48 cells.
  - All six state worlds of 2023 (`M-`, `M+`, `Q-`, `Q+`, `M-1`, `M+1`), both with nothing there (35,000 studies each) and with both silences (5,000 studies each).
  - F with 19,999 sign sets on any made-up study.
  - The 35,000-study 99.5%-Wilson level rule on every world.

## Estimated running time

Measured before the run on 40 studies per regime using excluded seeds `9,900,000` to `9,900,039` (with no p or count printed or read), with `FLIPS = 19,999`, exact early stopping for `p <= .05`, `bytes` sign masks with `itertools.compress`, and J computed beside F (single core, Homebrew Python 3.15):

| Regime | Measured ms / study (1 core) | Studies in full run | Estimated CPU-seconds |
| --- | ---: | ---: | ---: |
| `test` `R`, null | 2.25 | 35,000 | 79 |
| `test` state worlds (7 worlds), null | 5.61 | 245,000 | 1,375 |
| `development` `R`, null | 1.33 | 35,000 | 47 |
| `development` state worlds (7 worlds), null | 1.97 | 245,000 | 483 |
| `test`, silence at 5% (8 worlds) | 14.03 | 40,000 | 561 |
| `test`, silence at 10% (8 worlds) | 24.73 | 40,000 | 989 |
| `development`, silence at 5% (8 worlds) | 6.86 | 40,000 | 274 |
| `development`, silence at 10% (8 worlds) | 12.81 | 40,000 | 512 |
| Check 3 (21,000 studies at 999 sign sets) | ~4.3 | 21,000 | ~90 |
| **Total** | | **741,000** | **~4,410 CPU-s (~73.5 CPU-min)** |

On 8 cores that is **~9.2 minutes** of pure compute, or **~12 to 18 minutes** allowing for multiprocessing overhead and Python 3.13/3.15 differences — well within one hour. Sign-table construction per worker takes ~0.5 s total once per process (~35 MB RAM per worker with `bytes` masks).

## Repeat it

Standard library only. All commands from the repository root:

```sh
python3 -I -B experiments/onset-flip/test_flip.py                 # offline tests on made-up numbers only
python3 -I -B experiments/onset-flip/flip.py --design             # print worlds, seeds, counts and rules; nothing computed
python3 -I -B experiments/onset-flip/flip.py --quick --jobs 8     # trial run (1% of null studies, 2% of sight; Check 3 and reference reading skipped)
python3 -I -B experiments/onset-flip/flip.py --jobs 8             # full run (~12 to 18 minutes on eight cores)
```

## Notes before the run

1. *30 December 2026, by the supervising agent, before the first run.* The brief allowed the timing of `level.one` on a handful of studies and nothing else on the tables. The writing agent did more: on seeds 9,900,000 to 9,900,039 it also timed making a study, planting a silence, H2, F and J, and it fitted the two `quarter` strengths of 2023 from the steps before the beginnings. The stored record of its run shows what those commands printed: milliseconds a study, and the excesses and strengths that stand in this plan. No p and no count of studies found was printed. The range 9,900,000 to 9,900,999 is excluded above.
2. *The same.* The supervising agent checked by its own arithmetic the limits 1,865 and 1,635 of 35,000 and the chances 0.27%, 14.21% and 92.25% in the table of chances, ran the 19 tests and `flip.py --design` with Python 3.13, and changed no rule and no constant of this plan. The link to the recount with 200,000 sign sets is the one that stands on the page of T-5134.
