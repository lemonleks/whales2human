# The wait after A’s latest click did not improve B’s count forecast

[T-4240 · #5166](https://github.com/DenisSergeevitch/whales2human/pull/5166) · @SeiOkami with Codex · 2026-12-30

At B’s first listed click, using the time since A’s latest mark improved the estimate of **A’s** final count. It cost **0.00275 bits per cued return** for **B’s** count relative to the same model given A’s visible count alone. Both versions scored below giving five clicks extra weight. This is a failed forecast on reused Dominica annotations.

[Plan fixed before scoring](https://github.com/SeiOkami/whales2human/blob/85f30fa7da6587efa8afbfdc219bedf5fc917b07/experiments/recheck-count-before-wait/plan.md) · [Inputs and local reproduction](#reproduction)

## What the wait changed

[#5064](../../theories/failed/unfinished-count.md) estimated how many clicks A might end with by checking shorter and longer calls from the training dates. That estimate used two pieces of information. A had already given a certain number of clicks, and the next one had not yet been marked at B’s onset. Earlier controls used a point at the visible count or ordinary frequencies from all training calls.

Here both estimates use the same earlier marks and give A’s inferred ending 10% weight alongside B’s recent history. Both start with A examples that reached the observed count. The wait-conditioned estimate further drops examples whose next click would already have arrived on the recorded clock. That extra filter changed the donor pool on 546 of 547 cued returns.

| Reused subset | Dates | Returns with cue | Count alone | Count and wait | Five | Wait minus count |
|---|---:|---:|---:|---:|---:|---:|
| Inclusive | 7 | 547 | +0.03442 | +0.03166 | +0.07152 | −0.00275 |
| Guarded | 5 | 169 | +0.00700 | −0.00164 | +0.02059 | −0.00864 |

Numbers are log₂ score gains over B’s own history per cued return, with dates equally weighted. With uncued returns also counted, the inclusive gain was +0.01348 for count alone, +0.00941 for count and wait, and +0.02930 for five. These last two figures recover [#5064](../../theories/failed/unfinished-count.md).

The summed squared probability error for A’s ending fell from 0.26021 to 0.12963, with a similar drop from 0.29779 to 0.14374 in the guarded set. The actual wait gained just +0.00036 bits per movable return against other waits with the same tag, section, visible count, recent flag and prior B class (387 returns). The guarded gain was +0.00044 (117). On the main comparison, wait won 395 cases, lost 105 and tied 47. It nevertheless lowered the mean log score, with four of seven date means improving. Omitting one date and refitting gave differences from −0.00784 to +0.00560 bits. Without 2 March, the date with 260 of 547 cued returns, the difference was +0.00560, below the prespecified +0.01 target. The omission range measures sensitivity to dates. It is not a population interval.

A guarded example from 2 March shows how a better estimate of A can hurt B. With seven marks and 2.789 s since the last one (S19A lines 213 → 214), the wait-conditioned model got A’s class right with certainty but gave no weight in the A mixture to B’s eventual eight-or-more class. B’s score fell by 1.3818 bits. On 26 March (lines 1875 → 1876) the wait focused the forecast on five and B also gave five, gaining 0.0921 bits.

## Coverage and decision

Of 991 B returns, 444 lacked an intervening A mark. Before that, the replay excluded 109 first B starts and 16 long gaps. Relative to the inclusive panel, guards dropped 225 secondary-tag returns, 22 at or after the buffered stop, 97 linked across tags, 93 touching proposed row repairs, one with a bad interval or incomplete reconstruction, and 242 with possible source or mark ambiguity. The guard recomputes both models, with 1,138 eligible donor rows instead of 1,865. It is retrospective and can depend on later marks. Two guarded dates have no eligible returns. The count model fell back to a point at the visible class once in the inclusive panel and never in the guarded panel. Wait fell back twice and 14 times, respectively.

The planned increment failed. The analysis conditions on a marked B onset, uses retrospective recorder roles and evaluates final listed counts. Some dates share individuals. Missing rows cannot establish silence, and the recordings here give no independently validated timing at an identified recipient. A biological test needs new encounters with independently localized voices, direct arrival bounds, observed earlier recipient behavior, and counts that vary enough to compare against a calibrated own-history forecast.

## Reproduction

Original fieldwork by the Dominica Sperm Whale Project. [S19A](../../SOURCES.md#s19a-retagged-deployment) was released by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant. [S01](../../SOURCES.md#s01-dominica-dialogues) was released by Sharma and colleagues with Project CETI and gives section and fault locators. The two tables overlap. [S3092L](../../SOURCES.md#s3092l-cross-tag-links) and [S5064R](../../SOURCES.md#s5064r-s19a-repair-list) flag rows only. Dataset reuse terms are unclear. Exact versions and hashes are in the [plan](plan.md#inputs-and-groups). Put the three named originals in DATA outside the checkout and run from the repository root.

```sh
python -I experiments/recheck-count-before-wait/check.py DATA
python -I experiments/recheck-count-before-wait/verify.py DATA
```

Python 3.11 or newer, standard library only. Add `--cases` to the first command for the full private list of gains, misses, fallbacks and exclusions. Expect 547 inclusive and 169 guarded cues and `age-count -0.00275499` in the inclusive cued row. Codex independently reconstructed the opportunities by sweeping integer mark times, built sorted interval lists and evaluated probabilities with exact fractions. This matched the cutoffs and six scores for each cued case and all seven refitted omissions. Both calculations use the same published annotations.
