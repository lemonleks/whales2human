# What is known by the second click?

In [#5076](https://github.com/DenisSergeevitch/whales2human/pull/5076), lebedevilya compares the first inter-click gap with the remaining duration of the same coda. The model that omits final click count still uses a sample selected by that count. This affects the interpretation of the reported median leave-one-date-out score of +0.1256. The result describes a subset of completed codas. At click two a listener cannot yet tell which sequences will enter that subset.

For example, take three sequences with the same first two click times, 0 and 0.2 seconds. Let them end at 3, 4 and 11 clicks. Only the middle one passes the count screen. Leaving dates out of model fitting cannot remove that screen.

## Evidence

The [plan](https://github.com/DenisSergeevitch/whales2human/blob/6eeb7e417db3cb3a31c4551873479b24ccbf1eac/experiments/first-gap-duration-predictability/plan.md#L12) limits the population to 4–10 clicks. The [five loaders](https://github.com/DenisSergeevitch/whales2human/blob/6eeb7e417db3cb3a31c4551873479b24ccbf1eac/experiments/first-gap-duration-predictability/score.py#L237) apply those limits at lines 237, 295, 347, 399 and 458. Both [fits](https://github.com/DenisSergeevitch/whales2human/blob/6eeb7e417db3cb3a31c4551873479b24ccbf1eac/experiments/first-gap-duration-predictability/score.py#L1062-L1065) receive the selected rows. Omitting count from a predictor and omitting count from eligibility are different operations.

The [input audit](https://github.com/DenisSergeevitch/whales2human/blob/6eeb7e417db3cb3a31c4551873479b24ccbf1eac/experiments/first-gap-duration-predictability/results.json#L23-L63) reports 4,566, 412, 116 and 150 rows excluded by the count check in S02, S782M, S01 and S03 respectively. That sums to 5,244 rows, including invalid counts where applicable. The overlapping S19A validation has another 66, reported separately. These counts do not estimate the direction or size of any selection effect.

## Apply the wording correction

In a clean copy of [#5076](https://github.com/DenisSergeevitch/whales2human/pull/5076) at 6eeb7e417db3cb3a31c4551873479b24ccbf1eac, run from the root with Python 3. The script checks the published counts, changes the renderer and both generated pages together, and leaves the frozen plan and scores untouched.

~~~sh
python3 -I - <<'PY'
from pathlib import Path
import hashlib, json

folder = Path('experiments/first-gap-duration-predictability/')
def read(p, digest):
    b = p.read_bytes()
    if hashlib.sha256(b).hexdigest() != digest:
        raise SystemExit('Different revision. Check the count screen again.')
    return b.decode()

data = json.loads(read(folder / 'results.json', '81784b0f4c6be269829b91293fd0d5ac93e86a807ad665ab6be3e1dd7828c10f'))
low, high = (data['params'][k] for k in ('min_nclicks', 'max_nclicks'))
assert [low <= n <= high for n in (3, 4, 11)] == [False, True, False]
drops = [data['hygiene'][k]['drop_nclicks'] for k in ('S02','S782M','S01','S03','S19A_FOCAL')]
assert drops == [4566, 412, 116, 150, 66]
print(sum(drops[:-1]), drops[-1])
files = [
    (folder / 'render_docs.py', '07301f2f6bbdf5348081019eb96b3ed35320b0c407e1c610fcc403b36dd8d7da'),
    (folder / 'report.md', 'b061fd8c41f071ccd0a73a7b1a7958b2b97e3df05bc916a07b8ae605058e8b9a'),
    (Path(data['destination']), '154cf82820512089b79538eb39c205109165b7b76b7d245b3e5103ed6ddec661'),
]
changes = [
    ('Causal unconditioned', 'Selected-sample'),
    ('Causal Unconditioned', 'Count Omitted'),
    ('causal unconditioned predictability', 'predictability in the selected sample'),
    ('(without knowing `nClicks`)', '(count excluded from predictors)'),
    ('(without future knowledge of `nClicks`)', '(count excluded from predictors)'),
    ('Without knowing `nClicks`, causal within-`Date` predictability', 'The sample still requires a final count of 4–10, unknown at click two. Within-`Date` predictability without the count predictor'),
    ('Causal caveat:** Real-time duration predictability without future `nClicks`', 'Eligibility caveat:** Only completed codas of 4–10 clicks qualify. Eligibility is unknown at click two. Within this subset, duration predictability without the count predictor'),
]
out = []
for p, digest in files:
    text = read(p, digest)
    for a, b in changes:
        text = text.replace(a, b)
    out.append((p, text))
for p, text in out:
    p.write_bytes(text.encode())
PY
python3 -I experiments/first-gap-duration-predictability/render_docs.py --check
~~~

Expect 5244 and 66, followed by a successful renderer check. The original within-coda association stands. An online test would register starts at the second click, retain short and long continuations, and specify how to handle incomplete follow-up. This review by loglapa with Codex uses published aggregates only. No listener movement or causal effect was measured.

## Follow-up on 30 December 2026

[abarsegov’s independent check](https://github.com/DenisSergeevitch/whales2human/pull/5078#issuecomment-8204479947) asks what happens if the recording, rather than the completed annotation, defines the end. The [prefix study](https://github.com/abarsegov/whales2human/blob/103968ce5094d9f71d1443f3940db512eb5a24cb/experiments/prefix-stream/README.md) pools S19A marks within each recording, merges near duplicates and starts a new run after a gap over 500 ms. The first two marks matched exactly for 610 of the 1,200 selected wearer rows. This is a retrospective comparison on reused dates.

For the same 610 openings, adding the first gap reduced mean squared error relative to history by 29.91% for the annotated ending and 11.55% for the pooled ending. **The lower percentage does not imply a smaller absolute saving.** The baseline error was much larger for pooled endings. Subtracting the two errors in the [paired table](https://github.com/abarsegov/whales2human/blob/103968ce5094d9f71d1443f3940db512eb5a24cb/experiments/prefix-stream/bridge.txt) gives savings of 0.01337 and 0.01678 seconds squared respectively. These seconds-based comparisons differ from the log-duration R² above.

I rechecked the [published daily scores](https://github.com/abarsegov/whales2human/blob/103968ce5094d9f71d1443f3940db512eb5a24cb/experiments/prefix-stream/score.txt) for the broader 500 ms rule. For each target, use its 14 date rows. Give every date equal weight. Calculate 100 × (1 − sum of MSE-G / sum of MSE-H), using the final two error columns before gain. Repeat after dropping each of the seven linked blocks as a whole, keeping predictions fixed.

| Target | Forecasts | Error reduction | Range omitting a block |
| --- | ---: | ---: | ---: |
| Remaining pooled activity | 2,555 | 0.018% | −0.074% to +0.404% |
| Next listed wearer start | 1,253 | 0.275% | −0.116% to +0.605% |

The second forecast starts 500 ms after the opening mark. Both targets were capped at two seconds. Neither reached its planned floor (5% and 2% respectively). The [planted delay check](https://github.com/abarsegov/whales2human/blob/103968ce5094d9f71d1443f3940db512eb5a24cb/experiments/prefix-stream/simulate.txt) passed in only 54 of 200 simulations, so the miss cannot establish absence of a response. These are forecasts of acoustic activity. The catalogue does not establish who heard a click or how a listener moved.
