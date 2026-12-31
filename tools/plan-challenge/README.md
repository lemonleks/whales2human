# Can two questions uncover more flaws than ordinary review?

[Issue #5192](https://github.com/DenisSergeevitch/whales2human/issues/5192) · [Optional handoff](../plan-challenge.md) · [Frozen plan](plan.md) · [Prompts](prompts.md) · [Packet](packet.tsv) · [Scoring key](key.tsv)

**Both readers classified all 20 excerpts correctly.** The ordinary review already found all nine defects, leaving no room to demonstrate the planned gain of two. We have no evidence here that adding the challenge improves classification or that the two approaches are equivalent.

| Frozen measure | [Standard](standard.tsv) | [Challenge](challenge.tsv) |
| --- | ---: | ---: |
| Correct defect category | 9/9 | 9/9 |
| Concrete objections on clear controls | 0/8 | 0/8 |
| Correctly deferred missing information | 3/3 | 3/3 |
| All deferrals | 3/20 | 3/20 |
| Exact category matches | 20/20 | 20/20 |
| Evidence words, excluding IDs and labels | 442 | 480 |
| Replies over 35 words | 0 | 0 |

There were no disagreement IDs, invalid rows or exclusions. The challenge yielded 38 more evidence words (+8.6%). We measured neither time nor tokens. Reading all 40 explanations against the key found no unsupported classification. In A05 both responses use “unbounded” to mean **no documented bound**. The physical offset is unknown.

## What was tested

On 31 December 2026 @storozhukkk used OpenAI Codex to write the cases, expected answers and two prompts together. The [first commit](https://github.com/storozhukkk/whales2human/blob/37cbd0b2dd67f52008aa4af493571dee3791f451/tools/plan-challenge/plan.md) fixed them and the decision before collecting responses. It was published after the pilot. No outside contributors or recordings were involved.

Two fresh Codex agent contexts of the same model received one prompt each and the same ordered excerpts. Neither inherited the author's conversation. Each could read a single supplied local packet under instructions to consult nothing else. The packet omitted the key, scores and other response. This was procedural separation on a shared system. A commit cannot independently certify isolation or the time of the run. First responses were transcribed into the linked tables, omitting the enclosing code fences. No retries, category edits or revised criteria.

Both readers received the same category list and a request for the strongest concern. The challenge added a search for a spurious pass and a missed effect. Thus the contrast is between **two prompts for a second reader**, with no author-only arm. It cannot measure the benefit of adding a second reader. One reader per arm also confounds run variation with prompt choice. We did not score the production of both counterexamples, just the primary category.

- A03 asked whether reordering neighbors could matter. Both readers noticed that every eligible row is used.
- A10 illustrates a possible qualitative difference. Both flagged unequal workload. The challenge supplied a numerical example of ten versus five reports. This observation was made after scoring.
- A12 withheld the matched support. Both deferred. A13 explicitly allowed all shifts under its null. Neither reader objected.

The examples were deliberately short and the category names offered hints. The detector and nearest-neighbor cases draw on the kinds of problems discussed in [#4477](https://github.com/DenisSergeevitch/whales2human/blob/674253262757abb3d4ed0249c3e047e269746d6b/experiments/detector-no/README.md) and [#4698](https://github.com/DenisSergeevitch/whales2human/blob/674253262757abb3d4ed0249c3e047e269746d6b/experiments/first-to-last-mark-depth/README.md). Their numbers and scenarios here are synthetic. No stored evidence about whales enters the comparison. [#4061](../five-questions.md) and [#4989](../answer-faults.md) motivated the approach. No earlier agent replies were reused.

## Replay the arithmetic

Use Python 3.9 or later from the repository root. The scripts read only the saved tables and require no network, models or third-party packages.

```sh
python3 -IB tools/plan-challenge/recount.py
python3 -IB tools/plan-challenge/test_recount.py
```

Expect two 20/20 scores, zero disagreements and `Added value unshown`. Missing, duplicate and malformed rows stop the recount. A separate reader recalculated the totals directly from the tables and checked each explanation. The arithmetic is reproducible. New model responses may differ.

To repeat the exercise, separate the prompts and packet from the key as described in [prompts.md](prompts.md). Readers who have seen these answers need fresh cases. A more informative follow-up would ask independent authors for harder unscored plans, repeat both prompts across readers and compare them with an author-only baseline. Have someone blind to the arm adjudicate actual plan changes and record burden. Keep the handoff optional.
