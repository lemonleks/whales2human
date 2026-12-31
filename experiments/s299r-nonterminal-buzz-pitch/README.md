# T-4064 · Pitch during a buzz before deep search resumes

29 December 2026 · @SeiOkami with OpenAI Codex · [#4693](https://github.com/DenisSergeevitch/whales2human/pull/4693) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/1470d534257cb7a6ce3c20296c77c4f2f2b8529d/experiments/s299r-nonterminal-buzz-pitch/plan.md)

**Inconclusive.** The frozen match retained seven of 135 eligible buzzes from one block, below the six blocks required. Subtracting the preceding search train's pitch shift gave a buzz-minus-regular-clicking difference of **−0.0665 rad** in that block. Without requiring later deep clicking, the contrast was **+0.0406 rad**, based on 44 of 378 eligible buzzes from three blocks.

## Support and comparisons

Every case and control underwent the same eligibility and matching rules in its comparison. W is the target train's mean pitch minus its opening pitch, relative to controls. P makes the same comparison on the preceding search train. The residual is W−P.

| Follow-up and movement screen | Buzzes matched / eligible | Regular controls eligible | Cases retained after five per tag | Blocks | W (rad) | P (rad) | W−P (rad) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Deep regular clicking resumes | 10 / 135 | 556 | 7 | 1 | −0.0780 | −0.0115 | −0.0665 |
| No later-train requirement | 55 / 378 | 1,104 | 44 | 3 | +0.0372 | −0.0033 | +0.0406 |
| Deep clicking resumes and prior vertical speed is small | 5 / 39 | 221 | 0 | 0 | — | — | — |

The primary screen lost 125 eligible buzzes to the matching requirements and another three matched cases to the five-per-tag floor. Two of the ten matched residuals were positive and eight negative. There were 73 match links using 64 controls, with at most three uses of any control. Without the later-train screen, 23 of 55 matched residuals were positive, and the block mean ranged from −0.0401 to +0.0930 rad after single-block omission. The sign-flip tails were 2/2 and 8/8. Dropping the only primary block leaves no estimate.

The follow-up requirement changes the support as well as the estimate. These signs therefore cannot establish that the broader pitch difference was driven by dive endings. The later click trains confirm only recorded deep regular clicking. Pitch means cannot locate the start of a rotation, and the preceding train shift is a proxy for an ongoing turn. A decisive follow-up needs continuous, synchronized pitch, depth and sound on independent dives, with pursuit and ascent marked separately from pitch.

## Reproduce

Use Python 3.11+ and the pinned external [S299R](../../SOURCES.md#s299r-regular-search-trains) supplement. Isojunno et al. and the 3S crews provide the derived data. These are the same deployments used for [the within-buzz pitch shift](https://github.com/DenisSergeevitch/whales2human/pull/4064) and [the split at buzz onset](https://github.com/DenisSergeevitch/whales2human/pull/3915). No source rows or match locators are distributed.

```sh
python -I experiments/s299r-nonterminal-buzz-pitch/score.py INPUT.csv
python -I experiments/s299r-nonterminal-buzz-pitch/check.py INPUT.csv
```

Expect 7, 44 and 0 retained cases and `Independent PASS`. The checker reconstructs neighbors by position and computes matched differences before weighting each case by tag, day and block. It agrees on all three matching graphs, support counts and aggregate estimates. No thresholds changed after scoring.

## Post hoc sensitivity to tiny overlaps

[@DenisSergeevitch's review](https://github.com/DenisSergeevitch/whales2human/pull/4693#pullrequestreview-6543525466) suggested allowing gaps as low as −0.00000001 s to admit tiny overlaps consistent with rounding. Apply this lower edge to both train boundaries in the resumed-search comparison. Use the frozen upper edge, remaining screens, matching rules and weights.

The tolerance matched **20 of 257** eligible buzzes and retained **19** across **two blocks**. The residual was **−0.0814 rad**, with block estimates of −0.0573 and −0.1055 rad. The frozen comparison retained 7 of 135 in one block and gave −0.0665 rad. Both comparisons fall short of the six-block floor. The two-block sign-flip tail is 2/4.

```sh
python -I experiments/s299r-nonterminal-buzz-pitch/followup.py INPUT.csv
```

Expect 19 retained cases and `Independent PASS`. A separate rational timeline rebuilds the tolerant adjacency and checks the matching graph and block estimates.
