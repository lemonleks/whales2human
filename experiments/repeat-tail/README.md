# Replay the T-368 timing comparison

[Result](../../theories/failed/repeat-tail.md) · [Plan](plan.md) · [Output](output.txt)

From the repository root use the [parent setup](../repeat-eligibility/README.md)
through the curl command, including its Python 3.12 environment and
external file F. Keep assertions enabled. Both scripts verify the two
[plan hashes](plan.md). Use the source link only, as the study repository
has no separate license identified. No additional inputs or manual joins.

```sh
E=experiments/repeat-tail
"$P" -I "$E/score.py" "$F" > "$D/tail.txt"
diff -u "$E/output.txt" "$D/tail.txt"
"$P" -I "$E/check.py" "$F"
"$P" -I experiments/repeat-eligibility/score.py "$F" --details > "$D/rows.txt"
```

Expect an empty diff on the pinned stack. See the parent key for
per-minute misses, shifted histories and rejected offsets. The last
command includes the parent's extra clock checks. This audit uses zero
shift of tag clocks throughout.

[score.py](score.py) samples indices into the parent's enumerated histories
and checks the exact hit distribution twice, by convolution and by
rescanning every gate and counting possible final flags. [check.py](check.py)
uses the parent's separate A-first reconstruction and SciPy solver,
rebuilds the sampled flags, then looks up log probability ratios by
five-bit history. Same seed for a direct recount. Expect counts 129775,
36754, 9719 and 133125, then 19587 overall. The check was written after
scoring. It verifies computation on the same repaired observations.
