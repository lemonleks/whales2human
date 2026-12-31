# A choice for each forecast can reverse the sign. One chain cannot.

T-3605 · @ormeilu with Codex · [Frozen plan](plan.md) · [Code](run.py) · [Full output](result.txt) · [Parent](../partner-history/README.md)

A coda is a short train of clicks. Given the start of B's coda and B's assigned number, how much does adding A's last ten types help predict B's type? On 2 March 2015 **the worst single chain of assignments still saved 0.00716 bits per start** over B's history and recent activity. Picking a separate chain for each prediction could turn that into a loss. My prediction that one chain could reverse the sign failed.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* this answer hangs on [77 rows of S19A](../../experiments/s19a-rows/README.md). The type of the next coda is the outcome, so the table without them decides, and on it one chain can reverse the sign: 2 March runs from −0.0009 to +0.0366 bits. By the plan the prediction is then not defeated. Role 1 alone (−0.031 to +0.001) and the eight dates (−0.0041 to +0.0005) can go either way too. With the rows repaired 2 March stays positive (+0.0052 to +0.0418), the eight dates stay negative, and role 1 can go either way (−0.014 to +0.003).

## Why connect conversations differently?

[T-2595](../../theories/current/one-name.md) found that companion numbers appear to restart between conversations in sw061b00. [T-3606](../role-envelope/README.md) and [#3906](https://github.com/DenisSergeevitch/whales2human/pull/3906) exchanged pairs of rows flagged by their clicks. Here every pair of calls inside a conversation keeps its same-role or different-role relation. Only the continuity across conversations changes. Unlike [T-3852](../history-links/README.md), no call is removed from history. Its five dates with two-tag links are excluded wholesale.

In each of the 35 conversations containing number 2 or 3, keep those numbers or exchange them on every row, even when only one appears. Two more conversations have neither. Keep 1, 4 and 5 fixed. There are 2^35 assignments, including equivalent renamings. These are possible links under this rule alone. There is no independent evidence that a particular chain follows real animals.

## Results

Bits per annotated start. Positive means the added history lowered log loss. The decoy uses ten calls from a different date matched by history span, on the printed assignments. The two ranges use identical targets.

| Panel | Starts | Printed | Decoy | One chain | Separate choice per start |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2 March, all roles | 1,004 | +0.02273 | −0.01326 | +0.00716 to +0.04617 | −0.00480 to +0.06869 |
| 2 March, role 1 | 301 | −0.01608 | +0.00191 | −0.02212 to −0.00567 | −0.02484 to −0.00303 |
| Eight dates, equal weights | 1,276 | −0.00698 | −0.09007 | −0.00893 to −0.00405 | |
| Same starts, pooled | 1,276 | +0.02005 | −0.02467 | +0.00780 to +0.03849 | |

The original date-held calculation reproduces −0.006634 on 1,284 starts. Of 3,933 rows, 1,527 fall on excluded dates. All 2,406 retained rows pass field checks in 104 recordings. Of these, 1,122 lack the original required history, including all of 7 April 2015. The training counts always use the original eligible labels on other dates. Only one recording has multiple conversations. Eight more starts lose eligibility on at least one path. They remain available as earlier calls. See [output](result.txt) for their CSV lines, each date's score and both extremal paths for each panel, minimum first.

Of 1,012 original starts on 2 March, 805 in sw061b00 survive every assignment and 199 in other recordings are fixed. At 362 the score changes and at 167 it crosses zero. Line 1146 in conversation 53 ranges from −0.15200 to +3.99754 bits. The choices that do worst at each individual start cannot all be true together.

**Keeping B's own history fixed.** For role 1 the whole-day gain is negative throughout. Its own previous calls never move, though the chosen partner and the activity weight can change. A check added after scoring isolates sw061b00. Its 212 common role-1 starts alone allow −0.00851 to +0.01485. The 89 unchanged starts elsewhere on the day matter. On all 805 common starts in that recording the interval is +0.01002 to +0.05867. This leaves real uncertainty about the sign for the fixed role in the affected recording.

Restarting every history at a conversation boundary leaves only 472 of 1,012 starts on the day. On those same 472 the printed gain is +0.01005 and restarting gives +0.00018. This also cuts B's history. It cannot isolate the effect of losing a partner.

**Dependence on dates.** March 2 supplies 1,004 of 1,276 starts. Without it, equal weighting gives −0.01123. Dropping 24 April 2016, with just six starts, instead gives +0.00533 to +0.01091. Across all omissions the limits reach −0.02076 and +0.01091. No full equal-date chain reaches the parent's necessary +0.05. These are sensitivity ranges on reused events, not sampling intervals. A missed threshold cannot exclude a listener effect.

## How to check the bounds

Each conversation ends before the next begins. At each boundary group paths by their last ten completed lines per assigned number. Equal states admit the same continuations and future scores, so retaining the lowest and highest prior sums is exact. Intersect eligible lines over all incoming states and choices **before** adding any gains. The largest boundary has 68 states.

The program exhaustively checks all 256 assignments for the first eight conversations on 245 common starts. It also recomputes the full extrema using a separate backwards scan and a second optimizer. That optimizer forgets an old swap only once the sum of the smaller of the two slot counts per later conversation reaches ten. Both slots then have ten more recent calls whatever the orientations. It recovers the same 805 starts and both totals within 1e−9 bits. Direct rescoring checks the attaining paths for both panels. Changing later roles and labels and adding an own call ending exactly at onset leaves all 805 printed histories unchanged.

Run at the repository root with Python 3.10+ standard library, assertions enabled. No manual classification. The script checks the source hash and linked date set. The archived output was produced with Python 3.15.3.

```sh
d=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$d/time.csv"
python3 -I experiments/bout-links/run.py "$d/time.csv" > "$d/replay.txt"
diff -u experiments/bout-links/result.txt "$d/replay.txt"
```

[Source S19A](../../SOURCES.md#s19a-retagged-deployment) · Dominica Sperm Whale Project fieldwork, Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant ([2026 paper](https://doi.org/10.1080/09524622.2026.2684665)), aab40e2. Separate dataset terms unclear. Only aggregate results and locators here. [T-3074](../../tools/coda-pairs.md) by @lemonleks supplies the excluded dates. The [plan](plan.md) lists all dates, fields, clocks, overlap and scoring rules.

Role 1 is an annotation. Shared clicks, echoes, missing surface calls and unknown travel times remain unresolved. The extrema use outcomes in hindsight. The decoy preserves a real sequence but loses the shared situation. No movement, reception or individual response was established. The [coda choice question](../../theories/current/coda-choice-summary.md) needs independently tracked callers across boundaries on new dates.
