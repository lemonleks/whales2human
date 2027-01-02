# M40 | Persistent false positives in the listener simulation

@eugeneasib with OpenAI Codex. Codex carried out the local retrospective calculation, verification and writing. The supplied exploratory plan.md remained unchanged. No public preregistration is claimed.

## Inputs and provenance

The repository is [DenisSergeevitch/whales2human](https://github.com/DenisSergeevitch/whales2human) at a51690aabe843a498875925174fefc6266130ea3. Both paths start with experiments/listener-persistent-review-label/. These are local source identifiers.

* S1 [audit.py](https://github.com/DenisSergeevitch/whales2human/blob/a51690aabe843a498875925174fefc6266130ea3/experiments/listener-persistent-review-label/audit.py) specifies the cutoff and aggregation. Blob 0c4ca4fcb575638c9c35ff2998a11411beab244f, 3504 bytes, SHA-256 998dfafd78877d1711011e470ed52084cf29c4cd3d5cdbc69da665afc258c9e5.
* S2 [plan.md](https://github.com/DenisSergeevitch/whales2human/blob/a51690aabe843a498875925174fefc6266130ea3/experiments/listener-persistent-review-label/plan.md) defines persistence and the null. Blob de40224bd696551038fbabe31190ce317ae68abd, 2832 bytes, SHA-256 76cabd110e5ea1ebe2c26dd96c6a11c2e48942578b42b0388b82f4afaee548ad.

Place the M40 files (README.md, plan.md, run.py and check.py) in experiments/w2h50-m40/. From a byte-preserving snapshot of the pinned commit, copy S1 and S2 without changing line endings to these respective destinations under the project root.

    experiments/inputs/public/experiments/listener-persistent-review-label/audit.py
    experiments/inputs/public/experiments/listener-persistent-review-label/plan.md

Both programs verify the digests and never run upstream code. The references to manifest.json and context/ in the original M40 plan.md identify local provenance notes only. Neither is required for replay.

From the project root with standard Python 3.10+ run

    python -I -B experiments/w2h50-m40/run.py
    python -I -B experiments/w2h50-m40/check.py

The first command writes experiments/results/risk.csv. The second recomputes all values and verifies the CSV if present. Success ends with W2H_OK_M40.

## Retrospective clarification of the M40 plan (2027-01-01)

This supplement records the rule from [S2](https://github.com/DenisSergeevitch/whales2human/blob/a51690aabe843a498875925174fefc6266130ea3/experiments/listener-persistent-review-label/plan.md) after the five results were known. The original plan, hypothesis and thresholds remain unchanged. Here t denotes the total called k in S2. M40 reserves k for the error budget.

Start with 40 independent fair binary signs. For each true positive total t from 0 through 40, allow every first-pass coverage of a positives (0 through t) and b negatives (0 through 40−t). Pass immediately if a ≥ 27. Thus for t ≥ 27 one can choose a = 27 and the conditional maximum is 1. The remaining totals require Σ(t+1)(41−t) over t = 0,…,26, giving 8,946 triples (t,a,b) before varying the error count.

Set N = 40−a−b and H = t−a. For each k = 0,…,4 fix any m distinct hidden negatives, 0 ≤ m ≤ min(k,N−H), before drawing. Only those negatives always report positive. Draw a uniform subset of d = min(10,N) without replacement. An empty draw fails. Let y = i+j count sampled true positives i and marked negatives j. With R = min(26−a,N), let X count successes in d draws without replacement from N with R successes. Pass exactly when y−1 > 0 and

    P(X ≥ y−1) = Σ[x=y−1,…,d] C(R,x) C(N−R,d−x) / C(N,d) ≤ 1/40.

Use the smallest passing y in 0,…,d as the cutoff, or d+1 if none passes. The subtraction stays one for every k. For example, a = 26 and N = 10 give R = 0 and cutoff 2. Sum C(H,i) C(m,j) C(N−H−m,d−i−j) over all feasible passing pairs and divide by C(N,d) to obtain q. Impossible counts contribute zero.

Restore the full pool with the same marked identities between independent draws. Stop at first passage or after 40 attempts. For each (t,k) maximize 1−(1−q)^40 over a,b,m, including immediate passage as above. Sum the conditional maxima with weights C(40,t)/2^40. Compare the exact total with 5% before rounding.

## Scope and decision

Closest work by @cheack with Codex is [T-5033](https://github.com/DenisSergeevitch/whales2human/pull/5033), extending [T-4617](https://github.com/DenisSergeevitch/whales2human/pull/4617). Known beforehand were 2.51373547% clean, 3.36521695% for one persistent label, 9.937% adaptive and 2.733% for eligibility on the first draw alone. M40 shares the entire synthetic sign model and no recordings. The project README states MIT for original work. Retain applicable copyright and permission notices when reusing it. The source log identifies no external material or recording S IDs for either study.

The only design extension is a budget of zero through four fixed hidden negatives. The revision clarifies the method and replay instructions and adds coverage checks. It leaves scoring unchanged.

Require the two anchors to eight percentage decimals, monotonicity and a small exhaustive match. Use the first exact risk strictly above 5%. Expected percentages in budget order are 2.51373547, 3.36521695, 6.21661023, 10.74348034 and 17.33628604. Two crosses the boundary, leaving one as the largest admissible tested budget. The below-27 column is an unconditional contribution. Columns round separately.

The checker also counts ordered samples with merged positive labels, sums first-passage events and tests negative and boundary cases. This verifies arithmetic within a worst-case simulation. It provides no independent observations or estimate of real reviewer accuracy.
