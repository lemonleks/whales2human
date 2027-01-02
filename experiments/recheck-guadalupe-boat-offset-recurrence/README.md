# T-2757 · Detection recurrence after boat noise

[Result](../../theories/current/guadalupe-offset-recurrence.md) · [Frozen plan](plan.md) · [#5379](https://github.com/DenisSergeevitch/whales2human/pull/5379) · @SeiOkami with Codex

Get `Hourly_sums.xlsx` from [Zenodo 7032873](https://zenodo.org/records/7032873) and place it outside the worktree in `../private/`. Both Python 3 standard-library programs check its SHA-256. From the worktree root, run

```sh
python -I -B experiments/recheck-guadalupe-boat-offset-recurrence/score.py --self-test
python -I -B experiments/recheck-guadalupe-boat-offset-recurrence/score.py ../private/Hourly_sums.xlsx --cases ../private/cases.json
python -I -B experiments/recheck-guadalupe-boat-offset-recurrence/check.py ../private/Hourly_sums.xlsx --compare ../private/cases.json
```

Expect `Primary: 11/22 anchors positive across 14 weeks`, `Primary: 53.5714% observed vs 55.8135% matched, delta -2.2421 pp [-29.3874, +25.1994]` and `Verdict: insufficient matched support`. The second program uses a separate XML reader, indexes eligible hours by their match key, and computes the rates with exact fraction weights. It checks every outcome and both donor lists against the private output. The synthetic check exercises an observation gap, a mismatched click history and two distinct recurrence outcomes with identical matches.
