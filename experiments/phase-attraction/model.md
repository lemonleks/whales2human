# Two different movements, the same pitch trace

Suppose a local up-and-down movement is a wave with a steady
drift removed. A sound could bring the wave part of the way to
a preferred phase, advancing some cycles and delaying others.
What could distinguish such a change from a reduction in amplitude
plus a separate movement tied to the sound?

## A specific attraction law

As in the [plan](plan.md), take the real part of a complex coefficient
times exp(iωt). For initial coefficient z=A exp(iθ), preferred phase
φ, strength d between 0 and 1 exclusive at the upper end, write

~~~text
x = φ−θ,   c = cos x,   F = √(1−d² sin²x),   ρ = 1/(1+d)

w = ρ z exp[i arcsin(d sin x)] = ρ z (F + i d sin x).
~~~

With initial phases equally represented around the circle, look
for a term proportional to exp(2iθ). The F term has no such
component. Replacing θ with θ+π preserves F and reverses z.
The rest is

~~~text
ρ A d [exp(iφ) − exp(2iθ−iφ)] / 2.
~~~

Thus the coefficient of the second harmonic is exactly
−ρ A d exp(−iφ)/2. This is variation **across initial phases**.
Each individual wave can still have frequency ω. Scaling by
1+A gives the term bX in the plan, |b|=d/(2+2d) < 1/4.
A phase-independent attenuation and common wave alone have
no such component under uniform phases. Real phases and other
predictors can be associated. A regression coefficient on the
field data need not equal this Fourier coefficient.

## An exact alternative

Hold A, ω fixed. Add a single shared wave of coefficient C and
let the original oscillation keep its timing. Set

~~~text
C = ρ A d exp(iφ),       G = ρ A (F−d c).

G exp(iθ) + C = ρ z [F−d c + d exp(ix)] = w.
~~~

This holds at each time, even if d grows from zero. Use the same
drift in both descriptions. We can therefore match the whole curve,
including the transition. At A=2°, d=.5 the common wave is 2/3°
and the original wave need only shrink to between 2/3° and 2°.
That shrinkage depends on where the original movement was in its
cycle when the sound arrived.

- At d>0 the derivative of F−d c with respect to c is
  d²c/F−d < 0 since F²−d²c²=1−d² > 0.
  The range of G over all phases is exactly
  [A(1−d)/(1+d), A], with spread 2ρ A d.
- G never grows during an increasing d. Its derivative divided
  by A is −(1+d sin²x+cF)/(F(1+d)²), which is nonpositive.
- If the **complex coefficients** at two initial phases differing
  by a nonmultiple of π are known exactly, C is unique among
  explanations of this form. The difference of any two candidate
  C must be parallel to both initial waves. Consequently the
  amplitudes are determined too. The full spread above requires
  phase coverage reaching the extrema. We make no uniqueness
  claim from sparse real samples with arbitrary changing envelopes.

An independently calibrated upper bound on the shared movement
below ρ A d, or a bound on gain variation narrower than the
required range at covered phases, could exclude this alternative
in the coefficient model. Independent measurements of the original
cycle would help. An additional reading of the same summed angle
can preserve the ambiguity.

[Replay](README.md#replay) checks 256 starting phases, four preferred
phases and 70 samples from zero through 6.9 s. For the planned ramp
the largest real discrepancy was below 1e−14°. The harmonic and
amplitude bounds agreed as well. Another Codex agent derived the
identity from the plan independently and checked it numerically.
Neither construction asserts that a whale uses that movement law.
