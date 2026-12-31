# What to record when checking a gap

[T-4005](README.md) · [Plan after the first results](adjacency-plan.md) · [Exact check](adjacency.py)

For a representative sample of edges between consecutive records, ask
whether the two starts were truly adjacent. A third, sufficiently
complete source could answer that question without identifying either
caller or counting the missed starts. Keep the answer **linked to
which observers saw the earlier start**. Even with dependent detections
at a start, those three conditional probabilities and the original
population mark law suffice under this study's assumptions. This is a
statement about probabilities, not the number of audited gaps needed.

## Losing the link can hide 25 percentage points

These are constructed examples. Take retained transition probabilities
A = 3/10 and B = 4/5 and the original conditional rows (1/2,1/4,1/4)
and (1/4,1/2,1/4). Both mechanisms generate the same probabilities of
all ordered mark strings, retain half the starts and have exactly
103/208 of recorded edges truly adjacent. Both respect the original
factor-four bound on within-state detection odds.

| Retention by state | Adjacency after left only | After right only | After both | True fraction changing state |
| --- | ---: | ---: | ---: | ---: |
| 4/7, 3/8 | 1933/3952 | 733/1456 | 103/208 | 84/143 = 58.74% |
| 103/233, 103/134 | 17819/35568 | 3193/6552 | 103/208 | 15611/46332 = 33.69% |

We found this example **after** seeing that pooled adjacency alone
could fail. It also matches pooled retention, a stronger requirement
than in the plan. We selected a wide gap from a rational search and
make no extremum claim. Crossing 50% here says nothing about the sign
of the second eigenvalue. The stationary state frequencies differ.
Both chains have negative second eigenvalues.

A second Codex agent independently derived the inverse and found
an even wider example. For A = 1/3 and B = 4/5 keep the same mark
rows. Take retentions (36/85, 15/17) or (194/323, 97/272).
Both give half coverage, pooled adjacency 291/595 and detection
odds within the same bounds. True switching is 30/91 versus
304/455, a difference of 22/65. The replay checks these from the
two proposed true chains directly.

## Derivation

Keep all the conditions on true starts, matching, order and rank
in [the main result](README.md#what-triples-identify). Draw audited
edges without selecting on their hidden lengths, adjacent status or
state. A random sample of clock times can overrepresent long edges.
Let h be the column of probabilities of adjacency given the preceding
retained state. Because marks are independent across visits conditional
on states, h = P r, where r is the column of retention probabilities.

The joint probability of preceding mark j and adjacency is

    w0 e0[j] h0 + w1 e1[j] h1.

Here w is the stationary distribution of Q. The two conditional mark
rows e0 and e1 are distinct probability vectors, hence independent
as vectors. Solve two independent equations for h and check the third.
The marginal probability of the preceding mark converts an audited
conditional probability to the joint probability above.

Use the [renewal formula](README.md#undoing-omissions) with R diagonal.

    P⁻¹ = I + R (Q⁻¹ − I)
    r = P⁻¹ h = h + R (Q⁻¹ − I) h
    r[i] = h[i] / (1 + h[i] − (Q⁻¹ h)[i]).

The denominator is positive in a valid model because h[i] and r[i]
are positive. Recover P as before. Check all probabilities, the
forward law and any extra coverage or odds restrictions. A state
swap preserves the result. Do not use this when the recorded chain
is singular, marks fail to separate the states, or misses have
memory. Verified clock delays alone cannot establish adjacency.

For the paired example one way to search is to set f = 1/r0,
g = 1/r1, T = B f + A g and k = 1−A−B. Pooled retention is (A+B)/T.
Substitution into w h gives pooled adjacency U as

    U = [k (B g + A f) + (A+B)²] / [(A+B)(k f g + T)].

Eliminate g. For a known solution f the other root is
T/B − (A−B)/(B U) − f. Discard invalid probabilities. The replay
checks both proposed mechanisms directly, without this search.

## Sensitivity

With the original symmetric A = B = 3/5, the two endpoints of the
half-coverage example give linked probabilities (1/2,1/2,1/2) and
(712/1683,824/1683,256/561), up to exchanging observers. Starting
from the former and keeping the ordered mark law fixed, an upward
error of one point in all three audit probabilities changes the
inferred true fraction from 75% to 74.27%. A downward error gives
75.77%. Changing just the first two by opposite amounts of one,
two and three points gives 73.10%, 67.24% and 56.94%. The last
three readings all give 50% pooled adjacency. Here the analyst
does not impose any separately known coverage. These are exact
perturbations, not sampling intervals or worst cases.

Run `python3 -I experiments/two-list-switches/adjacency.py` from the
repository root. It solves the two forward renewal equations per
destination, checks both examples and tests 5,832 cases with true
transition and retention entries on tenths from 0.1 to 0.9,
excluding singular chains. The mark rows stay fixed. Audit errors
depending on which observer missed a start deserve separate checks
on held-out recordings.
