# What the numerical bounds cover

[T-5276 article](../../theories/failed/buzz-window.md) · [Reproduction](README.md#reproduction) · [Scores and checks](RESULTS.md)

These are bounds on scores of specified fitted predictors on seven reused groups. We never assign probabilities to time-window choices, alignments or missing labels. The estimates are conditional on the observed onsets, recording clocks and masks. The statements below use exact real arithmetic. Computation on the files uses double precision with explicit residual checks and margins. No interval-arithmetic or Lean verification is claimed.

## Common nonnegative strength

For a fixed roster and fitted logits let $y_i$ be the binary outcome, $x_i$ the binary repeat, $z_i$ the contextual logit and $h_i$ the repeat-probability logit. Write $b_i=x_i-\sigma(h_i)$, $p_i=\sigma(z_i)$, $\sigma(z)=(1+e^{-z})^{-1}$. The evaluation weights $\pi_i=1/(k n_g)$ are inverse group sizes divided by the number of groups. Training uses the ordinary sum over training rows. Let

$$
L(y,z)=\log(1+e^z)-yz,\qquad C=\sum_i\pi_iL(y_i,z_i),\qquad
G(v)=C-\sum_i\pi_i L(y_i,z_i+v b_i).
$$

The fixed forecast uses $v=\log 1.5$. Its score is $100G(v)/C$ percent. Logistic loss is in nats. The secondary Brier comparison uses the **absolute** difference in weighted squared probability errors. Different proper scores can prefer different forecasts. See [Gneiting and Raftery](https://doi.org/10.1198/016214506000001437).

The first derivative is $\sum_i\pi_i b_i(y_i-\sigma(z_i+vb_i))$. The second derivative is $-\sum_i\pi_i b_i^2 p_i(v)(1-p_i(v))\le0$, where $p_i(v)=\sigma(z_i+vb_i)$. Consequently

* $G'(0)\le0$ implies $G(v)\le0$ for every $v\ge0$. Here $G(0)=0$ and all the decisive sign checks are strict.
* Otherwise bracket the derivative zero by doubling and bisect, or maintain a bracket around safeguarded Newton steps. With bracket width $D$, the gain at a point $w$ in it plus $D|G'(w)|$ bounds the optimum. The supporting-line argument follows standard [convex optimization](https://web.stanford.edu/~boyd/cvxbook/). [engine.hpp](engine.hpp) checks the remainder in the unnormalized sum, below $10^{-11}$, before reporting the numerical maximum. [rawcheck.py](rawcheck.py) instead bisects the derivative after a separate fit.
* To maximize the smallest percent saving across evaluation panels with a single coefficient, use the slope of any panel attaining the minimum at the trial coefficient as a supporting supergradient. The lower envelope of concave functions is concave. Its optimum lies between zero and the largest individual maximizing coefficient. When an individual optimum is zero at zero, the shared upper is zero and that is attainable. Otherwise [cross.cpp](cross.cpp) bisects on a supporting slope. The minimum of the individually optimized savings is also an upper bound even if the slopes can differ. This comparison uses the same age across panels.
* In the omission calculation, predictions are held fixed unless explicitly labelled as a refit. The statistic $\max_d\min_g\max_{v\ge0}100G_{-g,d}(v)/C_{-g,d}$ allows a different optimal weight after every omitted group. Failing 1% here also rules out one common age and weight with at least 1% after every deletion. This is stronger than the published gate.

## Extending the reverse comparison between grid points

This extension applies only to the model fitted on all four 2019 pairs and evaluated on the three earlier encounters with the original motion-lag column. Event starts, durations and input times have already been rounded as in the plan. The variable age $d$ is common to all directions. It may take any real value from 30 s inclusive to 90 s exclusive. Event times do **not** vary adversarially.

For an event whose age at issue is $s$, membership in the last minute is $d<s\le d+60$ in seconds. On every left-closed millisecond cell all five sound flags, RC counts, outcomes, donor order and gates are fixed. There is one exception in coverage. When the start of a five-minute sound history coincides with a native boundary, an extra earlier minute can become necessary immediately after that point. [continuous.cpp](continuous.cpp) tests such left endpoints separately before selecting among donors. Five cells required separate checks. No plotted interpolation enters the bound.

Between events only two raw columns move. RC recency either stays constant or falls at one second per second. Covered RC time in the sliding interval has slope between −1 and 1, given by coverage at the two ends. Both are affine in a cell. Work in seconds relative to its centre and write $H=0.0005$ for the radius (or zero for an isolated endpoint). For a raw moving column $f_j$, let $a_j$ be its slope vector and $s_j$ its population SD in training. The change in SD is at most $H$, by centring and the triangle inequality. All moving columns have $s_j-H>10^{-5}$ in the checked calculation. For training-standardized slopes-only matrix $X$, write $D=X'-X$. Each changed entry satisfies

$$
 |D_{ij}|\le \rho_j(2+|X_{ij}|),\qquad
 \|D_{\cdot j}\|_2\le2\sqrt n\,\rho_j\quad\text{in training},\qquad
 \rho_j=H/(s_j-H).
$$

The first inequality also holds on test rows using the training means and SDs. The second follows by centring the slope vector, whose norm before centring is at most $\sqrt n$.

### Refitting is included

For either binary response, let $w$ be the slopes fitted at the centre, $\alpha$ its intercept, and $\lambda=10$ the derivative coefficient of the ridge penalty. A fitted intercept is unpenalized. At fixed $w$ bracket an exact intercept $\alpha_0$ by $\alpha\pm\tau$, $\tau=10^{-8}$, checking opposite residual sums with margins above $10^{-9}$. Let $r$ be the vector of probability minus label at $\alpha$ and $r_0$ at $\alpha_0$. Then $\sum r_0=0$ and $\|r-r_0\|_\infty\le\tau/4$. Write $p$ for the number of slopes and $g=X^Tr+\lambda w$. At fixed old probabilities and the new design, the slope residual has upper bound

$$
 R=\|g\|+\sqrt p\,n\tau/4+
 \left\|\left(\rho_j\left[|a_j^Tr|+|X_{\cdot j}^Tr|+n\tau/2\right]\right)_{j\ {\rm moving}}\right\|_2 .
$$

Here the scalar $\rho_j$ inside the last parentheses denotes the **SD factor** defined above. The residual vector is $r$. The last term uses $\sum r_0=0$ to cancel the moving mean and the bound on the SD change.

Compare old exact-intercept probabilities to the fully refitted ones. By the secant formula their difference is a diagonal matrix $V$, with entries in $(0,1/4]$, times the change in logits. Both sets of probabilities sum to the same number of positives in training. Eliminating the intercept therefore centres the new predictors and the perturbation $Dw$ by the same $V$-weighted mean. Put $Z=V^{1/2}(X'-\overline{X'}_V)$. The new slope change solves the system with matrix $\lambda I+Z^TZ$. Its right side consists of the old residual at the new design and the direct shift $-Z^TV^{1/2}Dw$, with the residual taken with opposite sign. The two inverse operator norms obey $1/\lambda$ and $\max_{s\ge0}s/(\lambda+s^2)=1/(2\sqrt\lambda)$. Thus

$$
 \|\Delta w\|\le R/\lambda+
 \frac{2\sqrt n\sum_{\rm moving}\rho_j|w_j|}{4\sqrt\lambda}=B.
$$

For row $i$, put $t_{ij}=\rho_j(2+|X_{ij}|)$ on moving columns and zero elsewhere. Its non-intercept change is bounded by
$P_i=(\|X_i\|_2+\sum_j t_{ij})B+\sum_j t_{ij}|w_j|$.
The change of the unpenalized intercept is bounded by the **largest** training $P_i$ plus $\tau$ because its fitted intercept correction is a weighted average. The test-weighted mean absolute logit change is at most $\tau+\max_{\rm train}P_i+\sum_{\rm test}\pi_iP_i$. Denote the two resulting bounds by $E_z,E_h$.

### A uniform weight cap

The change in $G'(1)$ is at most $E_z/4+5E_h/16$, using $|b_i|\le1$ and the $1/4$-Lipschitz logistic function. Even with this allowance the largest checked derivative upper estimate was −0.00404. It suffices to consider $0\le v\le1$. For these weights the derivative of each loss difference with respect to $z$ has absolute value at most $1/4$ and with respect to $h$ at most $1/4$. The base loss has derivative bounded by one. Hence the upper estimate for any fractional placement in the cell is

$$
 100\frac{\max_{v\ge0}G_{\rm centre}(v)+(E_z+E_h)/4+10^{-8}}
 {C_{\rm centre}-E_z-10^{-8}}.
$$

The denominator is checked positive. The highest computed upper estimate was **0.879546405%**, near 61.900 s. The discrete optimum there was **0.84132119%**. The implementation checks residuals, adds numerical allowances, and separately checks 213 interior queries and five left endpoints by the original archive reader and SVD refits. Floating-point flags and elementary functions have not been formally enclosed. The mathematical argument is conditional. The reported bound comes from a numerical evaluation.

## Coarsened onset times at fixed forecasts

For the frozen-score diagnostic only, keep the original roster and fitted $z,h$. Let the new endpoint fall $\phi$ after the last completed source minute. Each native positive minute can have a mark in its early part, late part or both. If the count is one, both parts cannot be occupied. For each adjacent pair of minutes the new cue is the logical OR of the first minute’s late piece and the second minute’s early piece. One minute participates in two adjacent windows and must use one placement. For each possible state of the latest minute retain the best (or worst) sum of past scores ending in that state. Append the next state and its edge score. Induction over the chain proves this attains the extrema in the stated discrete model. Exhaustive enumeration agrees on all 113 runs. The assignment is a mathematical sensitivity set and need not be physically plausible. Neither context fits nor target selection is recomputed in this diagnostic. [Code](placements.py)
