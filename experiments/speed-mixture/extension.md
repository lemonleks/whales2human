# After seeing the zero optimum at a quarter

The right slopes were positive on all three dates, but four
calls carry one third of the weight. Check each single burst
deletion, retaining the same flags and recomputing burst and
date weights. Also free the total correction. Use one coefficient
h in [0,1] for B on every call. After shortening only, allow
any k in [0,h] to move from B to A, so their coefficients become
h-k and k. Compare the best possible in-sample errors with and
without k using absolute-error linear programs. Train each rule
on two dates and score the third. Keep burst weights within each
date. If there are multiple optimal solutions, report the solver
choice and do not promote a fitted result. Are any nominal
zero-weight conclusions specific to h = 1/4? This is post hoc
and tests no new recordings.
