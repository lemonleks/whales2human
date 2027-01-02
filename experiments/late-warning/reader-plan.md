# Can another reader check the same instant?

1 January 2027 · Exposed diagnostic for T-3250. The [first plan](plan.md) and its verdict stand. I have seen the Gulf 89 vs 98 advance and 188 vs 52 final-click margins and the other primary output, the parent descriptions, program and older aggregate comparisons. I have not aligned the new matches to the other reader or counted its remaining clicks.

Keep all full-match pairs, anchor clicks, group weights and sea separation from the first calculation. Ask whether the **second** reader also ends at these instants, allowing for uncertainty in linking the clicks. This reader gets the same first nine clicks from [the parent](../own-clicks/second.py). It has a different continuation rule but is no independent witness. Test the stored rows only. No raw sound or new exposure claims.

Use others-1.csv and others-2.csv from the same commit, in the same folder and under the same credit and terms. Require a unique (file, start) join, no unmatched keys and the same first eight printed gaps. Stop on failure. SHA-256

```text
2262ffea53743e91d2f2679f44dc907d6ad8bf7095e7abbd5f4cba57bd43746d  others-1.csv
68fa6fe6783bfa88357105e28e980c95870a367abb2fe6f11377883d5dec932c  others-2.csv
```

For reader one's anchor at click k ≥12 and each candidate click j ≥10 in second_gaps_ms, measure both elapsed times from shared click 9. Let d be their absolute difference in ms. Each printed interval can be off by 0.05 ms. Allow u = 0.05 × (k−9 + j−9) ms for accumulated rounding. Borrow the 1.6 ms coincidence scale in [count.py](../own-clicks/count.py). A candidate is possible if d ≤ 1.6 + u, definite if d + u ≤ 1.6. Accept only one possible candidate that is also definite. Otherwise leave this side unresolved. A missing anchor is never a final click. No new peer selection, no requiring that the second reader itself would trigger.

For each side give counts of 0, 1–2 and 3+ clicks after the accepted anchor, plus unresolved. For the two binary outcomes 1–2 and 0–2 compute the original equal-group contrast using reader two. Bound it on the **full denominator** by setting every unresolved wide outcome to zero and every unresolved peer outcome to one, then the opposite. Show the same bounds if every unique possible candidate is accepted, as a rounding sensitivity. These are identification bounds under arbitrary binary outcomes at unresolved anchors, not sampling intervals. Recompute the limits independently using a second implementation.

Report whether the whole range is below +0.10 for advance and above zero for the conventional endpoint. A straddling range cannot decide. No adjustment of the original decision. Append the diagnostic to both original replay commands.
