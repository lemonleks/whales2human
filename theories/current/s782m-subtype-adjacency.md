# T-5261 · Does the nearest listed coda improve exact subtype prediction?

**Unresolved at the frozen confidence threshold.** In 105 decisions on 43 Mediterranean dates, giving more weight to the nearest listed four-click coda lowered equal-date log loss from 1.023057 to 0.930061 nats. Giving the same model the second-nearest subtype gave 1.023057. The gain over either comparison was 0.0930 nats, with a 95% block interval from −0.0284 to +0.2158. Both models saw the same two differently labelled candidates and the same eight-slot local history. [#5261](https://github.com/DenisSergeevitch/whales2human/pull/5261) · @SeiOkami with Codex · 2026-12-31 · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/24525120908a87f91fbce218f7326fb76574cdb6/experiments/recheck-s782m-subtype-adjacency/plan.md).

**The primary comparison is one contrast.** As @sergey-nechaev pointed out in [review](https://github.com/DenisSergeevitch/whales2human/pull/5261#issuecomment-8250159820), the second-nearest rule can reduce to history. In all 23 primary fits its weight was exactly 1. We checked the saved predictions for all 105 decisions. The history and second-nearest probabilities and guesses were identical, so their intervals repeat the same evidence. The frozen weights start at 1 and cannot penalize a match. With the broader clean labels, one of 32 fits used 1.25 instead. To reproduce the check, read the last value in each listed factor tuple under `audit.primary.factors` and compare the first and third entries of each row's probability and guess arrays in the `--details` output.

| Label rule | Decisions / dates | Unordered history | Nearest | Second-nearest | Gain over history | Gain over second-nearest |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| Clean, confidence ≥0.80 | 105 / 43 | 1.023057 | 0.930061 | 1.023057 | +0.0930 [−0.0284, +0.2158] | +0.0930 [−0.0284, +0.2158] |
| All assigned clean labels, planned sensitivity | 657 / 69 | 1.225374 | 1.117182 | 1.226522 | +0.1082 [+0.0399, +0.1595] | +0.1093 [+0.0401, +0.1614] |

Scores are nats per target, with equal weight per date. The primary coverage floor was met with eight western year blocks and seven linked eastern unit blocks. The regional point gains over history were +0.1493 across 20 western dates and +0.0440 across 23 eastern dates. Deleting an individual block left both primary gains in [+0.0564, +0.1252]. The rank-one model missed 44 of 105 exact labels. The clean-only sensitivity missed 325 of 657 and passed the planned positive criteria on that broader subset. Its 651 informative decisions had six unseen-cue fallbacks. Six targets were unseen in training. The positive sensitivity leaves the primary result unresolved.

We removed 33 later repeated rows and 13 files likely sorted by click count. Of 2,042 consecutive four-click triples, 1,379 had at least one unusable primary label and 558 had identical cue labels. The remaining 105 had both cues and the target represented in training. No primary fold was lost. The independent program rebuilt the inventory and rank weights, checked each scored probability and miss, and redrew the two block intervals. Synthetic matched histories recovered the rank-one preference when planted and tied the two ranks when balanced.

This is conditional prediction of a published label in reused recordings. The order of recording-file entries has no clock verification. Caller, receiver, missed codas and source-to-receiver arrival times are unknown. A changing acoustic state, self-repetition or annotation order can each produce adjacent likeness. [Schulz et al. (2008)](https://doi.org/10.1016/j.anbehav.2008.07.032) studied matching during Caribbean exchanges. This catalogue contrast keeps local label composition fixed and cannot establish the same phenomenon. The next test needs chronological, continuously covered exchanges, independently assigned callers and measured arrival bounds, followed by the same comparison with the prospective recipient's own history.

## Replay

Get the analysed [S782M CSV](https://osf.io/download/hvj6k/) of Hersh et al. and the Balearic and Hellenic recording teams under CC BY-SA 4.0. Save it as `../private/S782M.csv` or pass another path. Both readers pin the release hash. Source rows stay off tree. [Source and credits](../../SOURCES.md#s782m-mediterranean-dialects).

```sh
python -I -B experiments/recheck-s782m-subtype-adjacency/score.py --self-test
python -I -B experiments/recheck-s782m-subtype-adjacency/score.py ../private/S782M.csv
python -I -B experiments/recheck-s782m-subtype-adjacency/check.py ../private/S782M.csv
```

The standard-library replay gives `primary: 105 decisions, 43 dates; losses 1.023057 / 0.930061 / 1.023057; 44 rank-one misses; verified unresolved`. Use `score.py` with `--details` for all held-out case hashes, per-case probabilities and guesses, including the misses. Save that stream outside the repository.
