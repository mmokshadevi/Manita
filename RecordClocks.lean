import Std

/-!
# Record clocks

Standalone core Lean 4 + Std. Run with: lean RecordClocks.lean
The variables are indices in fixed histories. Neither a spacetime nor a metric
is a parameter of the record order. The hypotheses on first appearances and
the convention used to read off coordinates are explicit.

A and B start at the same origin. Two presentations of index zero stand for
that same record. Positive indices count local hops. A directed comparison
means that the target contains, or has access to, the source record.
-/

namespace RecordClocks

abbrev Rule := Nat → Nat

inductive Book where
  | A | B
  deriving DecidableEq

open Book

/-- Monotone first appearances and no positive round trip to an earlier
or identical entry give a consistent pair of record books. -/
structure Coherent (f g : Rule) : Prop where
  zeroF : f 0 = 0
  zeroG : g 0 = 0
  monoF : ∀ {i j}, i ≤ j → f i ≤ f j
  monoG : ∀ {i j}, i ≤ j → g i ≤ g j
  roundA : ∀ i, i ≤ g (f i)
  roundB : ∀ i, i ≤ f (g i)
  forwardA : ∀ i, 0 < i → i < g (f i)
  forwardB : ∀ i, 0 < i → i < f (g i)

def available (f g : Rule) : Book → Nat → Book → Nat → Prop
  | A, i, A, j => i ≤ j
  | B, i, B, j => i ≤ j
  | A, i, B, j => f i ≤ j
  | B, i, A, j => g i ≤ j

variable {f g : Rule}

theorem transitive (h : Coherent f g) (a b c : Book) (i j k : Nat)
    (u : available f g a i b j) (v : available f g b j c k) :
    available f g a i c k := by
  cases a <;> cases b <;> cases c <;> simp only [available] at *
  · exact Nat.le_trans u v
  · exact Nat.le_trans (h.monoF u) v
  · exact Nat.le_trans (h.roundA i) (Nat.le_trans (h.monoG u) v)
  · exact Nat.le_trans u v
  · exact Nat.le_trans u v
  · exact Nat.le_trans (h.roundB i) (Nat.le_trans (h.monoF u) v)
  · exact Nat.le_trans (h.monoG u) v
  · exact Nat.le_trans u v

theorem no_positive_cycle (h : Coherent f g) (i j : Nat)
    (ab : available f g A i B j) (ba : available f g B j A i) :
    i = 0 ∧ j = 0 := by
  change f i ≤ j at ab
  change g j ≤ i at ba
  have one := Nat.le_trans (h.monoG ab) ba
  have two := Nat.le_trans (h.monoF ba) ab
  constructor
  · by_cases hi : 0 < i
    · exact False.elim (Nat.not_lt_of_ge one (h.forwardA i hi))
    · omega
  · by_cases hj : 0 < j
    · exact False.elim (Nat.not_lt_of_ge two (h.forwardB j hj))
    · omega

/-- Event B n is the first B record to include A p, and A q the first
A record to include B n. The returning message has zero processing delay. -/
def Echo (f g : Rule) (p n q : Nat) : Prop := f p = n ∧ g n = q

/-- Coordinates are doubled so that half-integers present no problem. -/
def Interval (p n q : Nat) : Prop :=
  (p + q)^2 = (q - p)^2 + 4 * n^2

/-- The arithmetic identity alone says nothing about the middle clock. -/
theorem midpoint_identity {p q : Nat} (h : p ≤ q) :
    (p + q)^2 = (q - p)^2 + 4 * (p*q) := by
  have he : q = p + (q - p) := by omega
  generalize q - p = z at *
  rw [he]
  grind

theorem interval_iff {p n q : Nat} (h : p ≤ q) :
    Interval p n q ↔ n^2 = p*q := by
  unfold Interval
  rw [midpoint_identity h]
  omega

/-- The midpoint convention is forced IF a doubled time assignment is
additive on pairs, symmetric under exchanging the two readings, and agrees
with the local clock on the diagonal. -/
theorem symmetric_time (time2 : Nat → Nat → Nat)
    (add : ∀ a b c d, time2 (a+c) (b+d) = time2 a b + time2 c d)
    (symm : ∀ a b, time2 a b = time2 b a)
    (diag : ∀ a, time2 a a = 2*a) (p q : Nat) : time2 p q = p + q := by
  have h := add p q q p
  rw [Nat.add_comm q p, diag, symm q p] at h
  omega

/-- On every multiple of an input block of size r, both books
first record the other book's tag at the corresponding multiple of s.
This does not prescribe intermediate indices. -/
def MatchedBlocks (f g : Rule) (r s : Nat) : Prop :=
  ∀ m, f (m*r) = m*s ∧ g (m*r) = m*s

theorem exact_at_marks {r s p n q a b : Nat} (hr : 0 < r)
    (blocks : MatchedBlocks f g r s) (first : p = a*r) (middle : n = b*r)
    (echo : Echo f g p n q) : n^2 = p*q := by
  have h₁ : n*r = p*s := by
    have e := echo.1
    rw [first, (blocks a).1] at e
    rw [first, ← e]
    grind
  have h₂ : q*r = n*s := by
    have e := echo.2
    rw [middle, (blocks b).2] at e
    rw [middle, ← e]
    grind
  apply Nat.mul_right_cancel hr
  calc
    n^2 * r = n * (n*r) := by grind
    _ = n * (p*s) := by rw [h₁]
    _ = p * (n*s) := by grind
    _ = p * (q*r) := by rw [h₂]
    _ = p*q*r := by grind

theorem interval_at_marks {r s p n q a b : Nat} (hr : 0 < r)
    (blocks : MatchedBlocks f g r s) (first : p = a*r) (middle : n = b*r)
    (echo : Echo f g p n q) (order : p ≤ q) : Interval p n q :=
  (interval_iff order).mpr (exact_at_marks hr blocks first middle echo)

/-- At integer rates the discrepancy is exactly the directional asymmetry. -/
theorem directed_rates {a b p n q : Nat} (first : n = a*p) (second : q = b*n) :
    b*n^2 = a*(p*q) := by
  rw [second, first]
  grind

theorem unique_middle {p q n m : Nat} (order : p ≤ q)
    (one : Interval p n q) (two : Interval p m q) : n = m :=
  (Nat.pow_left_inj (by decide : 2 ≠ 0)).mp
    (((interval_iff order).mp one).trans ((interval_iff order).mp two).symm)

/-! Fixed record structures with exactly the same two outer tags. -/

def twice (i : Nat) := 2*i
def fourfold (i : Nat) := 4*i
def unchanged (i : Nat) := i
def bent (i : Nat) := i + min (2*i) 6

theorem twice_ok : Coherent twice twice := by
  constructor <;> intros <;> unfold twice <;> omega

theorem different_ok : Coherent fourfold unchanged := by
  constructor <;> intros <;> simp only [fourfold, unchanged] <;> omega

theorem bent_ok : Coherent bent bent := by
  constructor <;> intros <;> simp only [bent] <;> omega

theorem same_outer_records :
    (Coherent twice twice ∧ Echo twice twice 4 8 16 ∧ Interval 4 8 16) ∧
    (Coherent fourfold unchanged ∧ Echo fourfold unchanged 4 16 16 ∧
      ¬ Interval 4 16 16) ∧
    (Coherent bent bent ∧ Echo bent bent 4 10 16 ∧ ¬ Interval 4 10 16) := by
  exact ⟨⟨twice_ok, ⟨rfl, rfl⟩, by unfold Interval; decide⟩,
         ⟨different_ok, ⟨rfl, rfl⟩, by unfold Interval; decide⟩,
         ⟨bent_ok, ⟨rfl, rfl⟩, by unfold Interval; decide⟩⟩

/-! Finite precision. Close x y e means that either number is at most
e greater than the other. The proof compares f(p*n) in two ways. -/

def Close (x y e : Nat) : Prop := x ≤ y+e ∧ y ≤ x+e

theorem Close.chain {x y z a b : Nat} (u : Close x y a) (v : Close y z b) :
    Close x z (a+b) := by
  unfold Close at *
  omega

theorem Close.flip {x y a : Nat} (u : Close x y a) : Close y x a := ⟨u.2, u.1⟩

theorem Close.shift {x y a : Nat} (u : Close x y a) (z : Nat) :
    Close (x+z) (y+z) a := by
  unfold Close at *
  omega

theorem Close.scale {x y a : Nat} (u : Close x y a) (k : Nat) :
    Close (k*x) (k*y) (k*a) := by
  have h := Nat.mul_le_mul_left k u.1
  have j := Nat.mul_le_mul_left k u.2
  rw [Nat.mul_add] at h j
  exact ⟨h, j⟩

def Repeatable (f : Rule) (J : Nat) : Prop :=
  ∀ i j, Close (f (i+j)) (f i + f j) J

theorem repeated {J : Nat} (rep : Repeatable f J) (p t : Nat) :
    Close (f ((t+1)*p)) ((t+1)*f p) (t*J) := by
  induction t with
  | zero => simp [Close]
  | succ t ih =>
    rw [Nat.succ_mul (t+1) p, Nat.succ_mul (t+1) (f p), Nat.succ_mul t J,
        Nat.add_comm (t*J) J]
    exact (rep ((t+1)*p) p).chain (ih.shift (f p))

theorem bounded_residual {p n q J E : Nat} (hp : 0 < p) (hn : 0 < n)
    (rep : Repeatable f J) (swap : ∀ i, Close (f i) (g i) E)
    (echo : Echo f g p n q) :
    Close (n^2) (p*q) ((n-1)*J + (p-1)*J + p*E) := by
  have u := repeated rep p (n-1)
  have v := repeated rep n (p-1)
  rw [Nat.sub_add_cancel hn, echo.1, ← Nat.pow_two] at u
  rw [Nat.sub_add_cancel hp, Nat.mul_comm p n] at v
  have w := (swap n).scale p
  rw [echo.2] at w
  exact (u.flip.chain v).chain w

/-- No need to posit a multiplier when repeatability and exchange
symmetry hold exactly. -/
theorem from_record_rules {p n q : Nat} (hp : 0 < p) (hn : 0 < n)
    (add : ∀ i j, f (i+j) = f i + f j) (swap : ∀ i, f i = g i)
    (echo : Echo f g p n q) (order : p ≤ q) : Interval p n q := by
  have rep : Repeatable f 0 := by
    intro i j
    simp [Close, add]
  have rev : ∀ i, Close (f i) (g i) 0 := by
    intro i
    simp [Close, swap]
  have resid := bounded_residual hp hn rep rev echo
  rw [interval_iff order]
  unfold Close at resid
  omega

/-- Rounding the same rational rate s/r upwards on each crossing.
The errors a,b are the excesses in units of 1/r of a hop.
After clearing denominators the conclusion is -p < n^2-pq < n. -/
theorem ceiling_bound {p n q r s a b : Nat}
    (hp : 0 < p) (hn : 0 < n)
    (first : r*n = s*p+a) (second : r*q = s*n+b)
    (ea : a < r) (eb : b < r) :
    n^2 < p*q+n ∧ p*q < n^2+p := by
  have identity : r*n^2 + p*b = r*(p*q) + n*a := by
    calc
      _ = n*(r*n) + p*b := by grind
      _ = p*(s*n+b) + n*a := by rw [first]; grind
      _ = _ := by rw [← second]; grind
  have low := Nat.mul_lt_mul_of_pos_left eb hp
  have high := Nat.mul_lt_mul_of_pos_left ea hn
  rw [Nat.mul_comm p r] at low
  rw [Nat.mul_comm n r] at high
  constructor
  · apply Nat.lt_of_mul_lt_mul_left (a := r)
    rw [Nat.mul_add]
    omega
  · apply Nat.lt_of_mul_lt_mul_left (a := r)
    rw [Nat.mul_add]
    omega

/-- An arithmetic consequence of discrete clocks. -/
theorem impossible_unit_gap : ¬ ∃ n : Nat, Interval 1 n 2 := by
  rintro ⟨n, h⟩
  have eq := (interval_iff (by decide : 1 ≤ 2)).mp h
  by_cases hn : n ≤ 1
  · have := Nat.pow_le_pow_left hn 2
    omega
  · have := Nat.pow_le_pow_left (by omega : 2 ≤ n) 2
    omega

/-! A converse. Suppose both directions have the same monotone first-appearance
rule. If the exact interval law holds at EVERY positive input, and every
positive tag first appears at a strictly larger index, then the rule has
one integer multiplier. No additivity is assumed in this argument. -/

def orbit (f : Rule) (a : Nat) : Nat → Nat
  | 0 => a
  | t+1 => f (orbit f a t)

structure ExactMirror (f : Rule) : Prop where
  mono : ∀ {i j}, i ≤ j → f i ≤ f j
  later : ∀ i, 0 < i → i < f i
  law : ∀ i, 0 < i → (f i)^2 = i * f (f i)

theorem orbit_grows (h : ExactMirror f) {a : Nat} (ha : 0 < a) (t : Nat) :
    a+t ≤ orbit f a t := by
  induction t with
  | zero => simp [orbit]
  | succ t ih =>
    have lt := h.later (orbit f a t) (by omega)
    rw [orbit]
    omega

theorem orbit_sorted (h : ExactMirror f) {a b : Nat} (hab : a ≤ b) (t : Nat) :
    orbit f a t ≤ orbit f b t := by
  induction t with
  | zero => exact hab
  | succ t ih => exact h.mono ih

theorem orbit_ratio (h : ExactMirror f) {a : Nat} (ha : 0 < a) (t : Nat) :
    a * f (orbit f a t) = orbit f a t * f a := by
  induction t with
  | zero => rfl
  | succ t ih =>
    have hl := orbit_grows h ha t
    have hu : 0 < orbit f a t := by omega
    have law := h.law _ hu
    rw [orbit]
    apply Nat.mul_left_cancel hu
    calc
      _ = a * (orbit f a t * f (f (orbit f a t))) := by grind
      _ = a * (f (orbit f a t))^2 := by rw [← law]
      _ = f (orbit f a t) * (a * f (orbit f a t)) := by grind
      _ = _ := by rw [ih]; grind

theorem orbit_power (h : ExactMirror f) {a : Nat} (ha : 0 < a) (t : Nat) :
    orbit f a t * a^t = a * (f a)^t := by
  induction t with
  | zero => simp [orbit]
  | succ t ih =>
    rw [orbit, Nat.pow_succ, Nat.pow_succ]
    calc
      _ = (a * f (orbit f a t)) * a^t := by grind
      _ = (orbit f a t * a^t) * f a := by rw [orbit_ratio h ha t]; grind
      _ = _ := by rw [ih]; grind

theorem gain (x y : Nat) (lt : y < x) (t : Nat) :
    (y+t)*y^t ≤ y*x^t := by
  induction t with
  | zero => simp
  | succ t ih =>
    calc
      _ = ((y+t)*y + y)*y^t := by rw [Nat.pow_succ]; grind
      _ ≤ ((y+t)*y + (y+t))*y^t := Nat.mul_le_mul_right _ (by omega)
      _ = (y+t)*y^t*(y+1) := by grind
      _ ≤ y*x^t*x := Nat.mul_le_mul ih lt
      _ = _ := by rw [Nat.pow_succ]; grind

theorem ratio_sorted (h : ExactMirror f) {a b : Nat} (ha : 0 < a) (hab : a ≤ b) :
    b * f a ≤ a * f b := by
  have hb : 0 < b := by omega
  have comp (t : Nat) : a * (b*f a)^t ≤ b * (a*f b)^t := by
    calc
      _ = (a*(f a)^t)*b^t := by rw [Nat.mul_pow]; grind
      _ = orbit f a t * (a^t * b^t) := by rw [← orbit_power h ha]; grind
      _ ≤ orbit f b t * (a^t * b^t) := Nat.mul_le_mul_right _ (orbit_sorted h hab t)
      _ = (orbit f b t * b^t)*a^t := by grind
      _ = _ := by rw [orbit_power h hb, Nat.mul_pow]; grind
  apply Classical.byContradiction
  intro opposite
  let x := b*f a
  let y := a*f b
  have hy : 0 < y := Nat.mul_pos ha (Nat.lt_trans hb (h.later b hb))
  have lt : y < x := Nat.lt_of_not_ge opposite
  let t := b*y
  have lower := gain x y lt t
  have upper : x^t ≤ b*y^t :=
    Nat.le_trans (Nat.le_mul_of_pos_left _ ha) (comp t)
  have impossible : (y+t)*y^t ≤ t*y^t := by
    calc
      _ ≤ y*x^t := lower
      _ ≤ y*(b*y^t) := Nat.mul_le_mul_left _ upper
      _ = _ := by dsimp [t]; grind
  have := Nat.le_of_mul_le_mul_right impossible (Nat.pow_pos hy)
  omega

theorem mirror_rigidity (h : ExactMirror f) {n : Nat} (hn : 0 < n) :
    f n = n * f 1 := by
  have first := ratio_sorted h (by decide : 0 < 1) hn
  rw [Nat.one_mul] at first
  have large := orbit_grows h (by decide : 0 < 1) n
  have last := ratio_sorted h hn (by omega : n ≤ orbit f 1 n)
  have ratio := orbit_ratio h (by decide : 0 < 1) n
  rw [Nat.one_mul] at ratio
  rw [ratio, Nat.mul_left_comm n] at last
  exact Nat.le_antisymm (Nat.le_of_mul_le_mul_left last (by omega)) first

/-! A diagnostic for a network of such pairs. If f_AB and f_BA
are the positive directional rates, their ratio should be the ratio of
squared resolutions w_B/w_A. The equations below clear all denominators.
The three rates can be cleared to integers pair by pair. -/

theorem loop_necessary {ab ba bc cb ca ac A2 B2 C2 : Nat}
    (ha : 0 < A2) (hb : 0 < B2) (hc : 0 < C2)
    (e1 : ab * A2 = ba * B2) (e2 : bc * B2 = cb * C2)
    (e3 : ca * C2 = ac * A2) : ab * bc * ca = ba * cb * ac := by
  apply Nat.mul_right_cancel (Nat.mul_pos (Nat.mul_pos ha hb) hc)
  calc
    _ = (ab*A2) * (bc*B2) * (ca*C2) := by grind
    _ = (ba*B2) * (cb*C2) * (ac*A2) := by rw [e1, e2, e3]
    _ = _ := by grind

theorem loop_sufficient {ab ba bc cb ca ac : Nat}
    (hab : 0 < ab) (hba : 0 < ba) (hbc : 0 < bc) (hcb : 0 < cb)
    (loop : ab * bc * ca = ba * cb * ac) :
    ∃ A2 B2 C2 : Nat, 0 < A2 ∧ 0 < B2 ∧ 0 < C2 ∧
      ab*A2 = ba*B2 ∧ bc*B2 = cb*C2 ∧ ca*C2 = ac*A2 := by
  refine ⟨ba*cb, ab*cb, ab*bc, Nat.mul_pos hba hcb, Nat.mul_pos hab hcb,
    Nat.mul_pos hab hbc, ?_, ?_, ?_⟩
  · grind
  · grind
  · rw [Nat.mul_comm ca, loop, Nat.mul_comm ac]

/-! Two accumulated response channels. These polynomial identities use
signed integers. They do not formalize probability or a continuum limit. -/

/-- Diagonal totals u,v and two overlap components x,y.
The factor of four avoids fractions. -/
theorem channel_identity (u v x y : Int) :
    (u+v)^2 - ((u-v)^2 + (2*x)^2 + (2*y)^2) =
      4*(u*v - x^2 - y^2) := by grind

theorem channel_sign (u v x y : Int) :
    x^2 + y^2 ≤ u*v ↔ (u-v)^2 + (2*x)^2 + (2*y)^2 ≤ (u+v)^2 := by
  have h := channel_identity u v x y
  omega

/-- One row (a+ib,c+id) has zero determinant. -/
theorem single_row (a b c d : Int) :
    (a^2+b^2)*(c^2+d^2) = (a*c+b*d)^2 + (b*c-a*d)^2 := by grind

/-- Appending a second row makes the determinant a sum of squares. -/
theorem two_rows (a b c d e f g h : Int) :
    (a^2+b^2+e^2+f^2)*(c^2+d^2+g^2+h^2) -
        (a*c+b*d+e*g+f*h)^2 - (b*c-a*d+f*g-e*h)^2 =
    (a*g-b*h-c*e+d*f)^2 + (a*h+b*g-c*f-d*e)^2 := by grind

end RecordClocks

#print axioms RecordClocks.same_outer_records
#print axioms RecordClocks.interval_at_marks
#print axioms RecordClocks.bounded_residual
#print axioms RecordClocks.from_record_rules
#print axioms RecordClocks.loop_necessary
#print axioms RecordClocks.loop_sufficient
#print axioms RecordClocks.channel_sign
#print axioms RecordClocks.two_rows
#print axioms RecordClocks.mirror_rigidity
#print axioms RecordClocks.ceiling_bound
