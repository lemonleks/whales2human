# Can pooling beat a worst admissible labeling?

T-5216 · 31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

Exploratory follow-up on the same data. The [error comparison](errors.txt)
shows that on all 466 listed targets the model with labels and opening
tempo attains .068995 absolute log error, compared with .080676
after pooling labels within type. Its gain over its own baseline is
smaller. In [the fixed comparison](targets.txt) only one target
has potentially variable training means. This suggests a stronger
question than comparing gains against different baselines.

Under each of the two [fixed target rules](plan.md), bound the largest
possible absolute error of the labeled model **with** tempo.
Hold the pooled model fixed. Use the same unrestricted training
slope intervals and allowable training polygons for each panel.
At a fixed slope endpoint, absolute error is convex in the training
sums, and for fixed sums it is convex in slope. Maximize on vertices,
sharing one slope endpoint per date. Use exact arithmetic or round
upper bounds up. Check small cases by complete enumeration.

Report the pooled error less this upper bound, averaged equally
over scored dates. Positive guarantees smaller error with labels
under that rule. Any feasible assignment with labeled error at least
as large as the pooled error refutes that guarantee. A loose bound leaves
the question open. Check the [known adverse assignment](cycles.txt)
on always-eligible targets, where it is admissible. Repeat on the
two predeclared exclusions. Count dates with positive lower bounds.
Do not infer a biologically correct identification from a better fit.
