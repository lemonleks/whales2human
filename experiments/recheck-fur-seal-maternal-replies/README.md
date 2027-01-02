# Paired maternal playback test in Cape fur seal pups

T-5380 · @SeiOkami with Codex · [#5380](https://github.com/DenisSergeevitch/whales2human/pull/5380) · [Result and limits](../../theories/current/fur-seal-maternal-replies.md) · [Fixed plan](plan.md)

The input is the Zenodo v1 workbook by Mathilde Martin, Tess Gridley, Simon Elwen and Isabelle Charrier, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Save the downloaded workbook as `../private/Martin.xlsx` relative to the checkout root or pass its path. The primary scorer uses the Python standard library and verifies the plan's SHA-256. The independently written recount uses openpyxl and the same pinned workbook. [Zenodo 6768678](https://zenodo.org/records/6768678)

```sh
python -I -B experiments/recheck-fur-seal-maternal-replies/check.py ../private/Martin.xlsx
python -I -B experiments/recheck-fur-seal-maternal-replies/independent.py ../private/Martin.xlsx
```

The primary script reports 35 pairs on 22 dates, a difference of +0.321429 against zero, and `Verdict: HOLDS`. The second script reads the original workbook through a separate parser and independently obtains 9/28. For an independent recount of misses, the optional `--private-cases` path writes spreadsheet row pointers, normalized metadata, pair flags and weights. Keep that file outside the checkout.

Both order strata yield a positive difference. In a synthetic check, a call after the first series alone yields a standardized difference of zero even when two of three pups receive the mother first. A mother-only reply in both orders yields +1. A missing stranger response for one of those two pups bounds the result from +0.5 to +1.

The 22 leave-one-date-out estimates, sorted in percentage points, were +23.72, +28.54, +29.67 (twice), +31.17, +31.73 (twice), +32.86 (seven times), +33.52 (four times), +33.65 (twice), +34.23 and +35.12.
