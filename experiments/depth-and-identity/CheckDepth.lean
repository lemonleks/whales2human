import Depth

open Std Lean.Grind Lean.Grind.OrderedRing Depth
attribute [local instance] Semiring.natCast Ring.intCast

variable {R : Type} [Field R] [LE R] [LT R] [LawfulOrderLT R]
  [IsLinearOrder R] [OrderedRing R]

example (fs : List (Depth.File R)) (certified : fits fs caps) :
    4000 * total gain fs < 131 * total loss fs :=
  below fs certified

example (u w : R) : 1048000*(u*w) - 17161*u^2 ≤ 16000000*w^2 :=
  coordinate u w

example : caps.length = 167 ∧ caps.sum = -608482 := numbers

#print axioms Depth.timeShift
#print axioms Depth.leaveOut
#print axioms Depth.swap
#print axioms Depth.coordinate
#print axioms Depth.envelope
#print axioms Depth.oneFile
#print axioms Depth.aggregate
#print axioms Depth.numbers
#print axioms Depth.below
