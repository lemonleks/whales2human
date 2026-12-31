import Std

/-!
Conditional margin calculation. Arithmetic is valid over any linearly ordered field.
The raw track screen, fits, incidence matrices and per-file input bounds are checked in Python.
All coordinates are scaled by the square root of their within-file weight.
-/
open Std Lean.Grind Lean.Grind.OrderedRing

namespace Depth

attribute [local instance] Semiring.natCast Ring.intCast

variable {R : Type} [Field R]

def saving (h p y : R) : R := (y - h)^2 - (y - p)^2

/-- A common offset in the two targets cancels in the timing contrast. -/
theorem timeShift (h p x y k : R) :
    saving h p (y+k) - saving h p (x+k) = 2*(p-h)*(y-x) := by
  unfold saving
  grind

/-- Excluding self in otherwise identical sets reverses the scaled depth difference. -/
theorem leaveOut (n a b x y total : R) (ha : n*a = total+y) (hb : n*b = total+x) :
    n*(a-b) = y-x := by
  grind

def margin (q h p y : R) : R := saving h p y - q*(y-h)^2

/-- Use the same assignment in both losses when testing a relative threshold q. -/
theorem swap (q h p k r x y : R) :
    margin q h p x + margin q k r y - (margin q h p y + margin q k r x) =
      2*((p-(1-q)*h) - (r-(1-q)*k))*(x-y) := by
  unfold margin saving
  grind

/-- Sum a function over a list. -/
def total {α : Type} (f : α → R) : List α → R
  | [] => 0
  | x :: xs => f x + total f xs

variable [LE R] [LT R] [LawfulOrderLT R] [IsLinearOrder R] [OrderedRing R]

/-- The difference between the bound and the margin is a square. -/
theorem coordinate (u w : R) :
    1048000*(u*w) - 17161*u^2 ≤ 16000000*w^2 := by
  have h : 0 ≤ (131*u-4000*w)^2 := sq_nonneg
  grind

def dot (p : R × R) := p.1 * p.2
def first (p : R × R) := p.1^2
def second (p : R × R) := p.2^2

theorem envelope (x : List (R × R)) :
    1048000*total dot x - 17161*total first x ≤ 16000000*total second x := by
  induction x with
  | nil => simp only [total]; grind
  | cons p xs ih =>
    have step := coordinate p.1 p.2
    simp only [total, dot, first, second]
    grind

/-- a and b are the constant terms in the saving and reference loss.
Each pair in x is a coordinate of the free residual and projected update. -/
structure File (R : Type) where
  a : R
  b : R
  x : List (R × R)

def gain (f : File R) := f.a + 2*total dot f.x
def loss (f : File R) := f.b + total first f.x

def bound (f : File R) := 524000*f.a - 17161*f.b + 16000000*total second f.x

theorem oneFile (f : File R) : 524000*gain f - 17161*loss f ≤ bound f := by
  have h := envelope f.x
  unfold gain loss bound
  grind

/-- The cap must cover every allowed choice of recovered labels for its file. -/
def fits : List (File R) → List Int → Prop
  | [], [] => True
  | f :: fs, k :: ks => bound f ≤ (k : R) ∧ fits fs ks
  | _, _ => False

theorem aggregate (fs : List (File R)) (ks : List Int) (h : fits fs ks) :
    524000*total gain fs - 17161*total loss fs ≤ (ks.sum : R) := by
  induction fs generalizing ks with
  | nil =>
    cases ks with
    | nil => simp only [total, List.sum_nil, Ring.intCast_zero]; grind
    | cons => contradiction
  | cons f fs ih =>
    cases ks with
    | nil => contradiction
    | cons k ks =>
      have both : bound f ≤ (k : R) ∧ fits fs ks := h
      have tail := ih ks both.2
      have head := oneFile f
      have lim := both.1
      simp only [total, List.sum_cons, Ring.intCast_add]
      grind

/-- One outward-rounded integer upper bound per recording, in increasing order. -/
def caps : List Int := [
  -775684633, -743028964, -381229437, -375172739, -341865633, -315096896, -300515822,
  -273812314, -241289838, -233264628, -204657415, -202933946, -200972239, -196703204,
  -191751147, -186180825, -181581210, -171789485, -167332645, -166892955, -161707713,
  -159290668, -158677075, -148039178, -147005209, -138469342, -122935246, -122279446,
  -115752079, -104141255, -101464750, -99209392, -97439461, -96205461, -93028215,
  -92767902, -90614958, -88995702, -86861360, -86107443, -84736976, -75681182,
  -73189966, -72044495, -59459134, -59428728, -59179397, -55963820, -53969263,
  -48652413, -47167503, -46779493, -46007467, -42537311, -41391174, -41019435,
  -39463169, -39214556, -38421716, -37327056, -36545429, -35312383, -28244328,
  -27833355, -27000678, -26768802, -26695210, -26423621, -20712719, -19801755,
  -17215968, -14943274, -14736133, -14570050, -12555743, -10195435, -9847919,
  -9078804, -8656249, -7654688, -7381963, -7343566, -7311854, -6798875,
  -6719325, -6417385, -5589949, -4820242, -3699181, -3628521, -2504063,
  -1208619, -1090323, -654641, -636503, -519937, -409887, 13885,
  41884, 79629, 81934, 202083, 221155, 243243, 393719,
  397937, 456834, 481602, 492007, 493250, 621904, 632894,
  994064, 1175428, 1255133, 1524471, 1575518, 1595235, 1630942,
  1846050, 1989548, 1994243, 2066198, 2291548, 2504268, 2875317,
  2967564, 4208857, 4520356, 5769726, 6181175, 7534782, 8494820,
  9144859, 12691566, 15787690, 18234018, 33392948, 37553819, 42790854,
  46122965, 50691785, 58377171, 78222966, 79886164, 82660545, 85153865,
  142461870, 145004923, 156066043, 217295557, 224945163, 227225689, 266627542,
  297008133, 347478723, 349831589, 354546499, 377449617, 399993514, 415476072,
  596500936, 623449043, 828508306, 898743286, 962802478, 1133325578]

set_option maxRecDepth 4096 in
theorem numbers : caps.length = 167 ∧ caps.sum = -608482 := by decide

/-- 131/4000 is 3.275 percent. Both losses always use the same restored labels. -/
theorem below (fs : List (File R)) (certified : fits fs caps) :
    4000 * total gain fs < 131 * total loss fs := by
  have summed := aggregate fs caps certified
  have h : caps.sum < (0 : Int) := by rw [numbers.2]; decide
  have hneg := neg_intCast_of_neg (R := R) caps.sum h
  grind

end Depth
