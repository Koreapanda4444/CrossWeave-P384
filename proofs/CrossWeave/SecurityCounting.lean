import CrossWeave.SecurityModel

namespace CrossWeave.Security
open CrossWeave

@[simp] theorem mass_nil {α : Type} (p : α → Bool) : eventMass p [] = 0 := rfl

@[simp] theorem mass_cons {α : Type} (p : α → Bool) (a : α) (w : Nat)
    (xs : List (α × Nat)) :
    eventMass p ((a, w) :: xs) = (if p a then w else 0) + eventMass p xs := rfl

@[simp] theorem weight_nil {α : Type} : totalWeight ([] : List (α × Nat)) = 0 := rfl

@[simp] theorem weight_cons {α : Type} (a : α) (w : Nat) (xs : List (α × Nat)) :
    totalWeight ((a, w) :: xs) = w + totalWeight xs := rfl

theorem mass_le_total {α : Type} (p : α → Bool) (xs : List (α × Nat)) :
    eventMass p xs ≤ totalWeight xs := by
  induction xs with
  | nil => simp
  | cons sample rest ih =>
    rcases sample with ⟨a, w⟩
    simp only [mass_cons, weight_cons]
    cases p a <;> simp_all <;> omega

theorem mass_complement {α : Type} (p : α → Bool) (xs : List (α × Nat)) :
    eventMass p xs + eventMass (fun a => !(p a)) xs = totalWeight xs := by
  induction xs with
  | nil => simp
  | cons sample rest ih =>
    rcases sample with ⟨a, w⟩
    simp only [mass_cons, weight_cons]
    cases p a <;> simp_all <;> omega

theorem mass_or_bound {α : Type} (p q : α → Bool) (xs : List (α × Nat)) :
    eventMass (fun a => p a || q a) xs ≤ eventMass p xs + eventMass q xs := by
  induction xs with
  | nil => simp
  | cons sample rest ih =>
    rcases sample with ⟨a, w⟩
    simp only [mass_cons]
    cases p a <;> cases q a <;> simp_all <;> omega

theorem coupled_mass_bounds {α : Type} (p q bad : α → Bool) (xs : List (α × Nat))
    (agree : ∀ a, bad a = false → p a = q a) :
    eventMass p xs ≤ eventMass q xs + eventMass bad xs ∧
    eventMass q xs ≤ eventMass p xs + eventMass bad xs := by
  induction xs with
  | nil => simp
  | cons sample rest ih =>
    rcases sample with ⟨a, w⟩
    have hg := agree a
    have left : (if p a then w else 0) ≤
        (if q a then w else 0) + (if bad a then w else 0) := by
      cases hb : bad a <;> cases hp : p a <;> cases hq : q a <;> simp_all
    have right : (if q a then w else 0) ≤
        (if p a then w else 0) + (if bad a then w else 0) := by
      cases hb : bad a <;> cases hp : p a <;> cases hq : q a <;> simp_all
    simp only [mass_cons]
    constructor <;> omega

def massDistance (a b : Nat) := (a - b) + (b - a)

theorem difference_lemma {α : Type} (p q bad : α → Bool) (xs : List (α × Nat))
    (agree : ∀ a, bad a = false → p a = q a) :
    massDistance (eventMass p xs) (eventMass q xs) ≤ eventMass bad xs := by
  have h := coupled_mass_bounds p q bad xs agree
  unfold massDistance
  omega

theorem distance_triangle (a b c : Nat) :
    massDistance a c ≤ massDistance a b + massDistance b c := by
  unfold massDistance
  omega

theorem conditional_distance {α : Type} (p q bad : α → Bool) (xs : List (α × Nat))
    (agree : ∀ a, bad a = false → p a = q a) (bound : Nat)
    (bad_bound : eventMass bad xs ≤ bound) :
    massDistance (eventMass p xs) (eventMass q xs) ≤ bound := by
  exact Nat.le_trans (difference_lemma p q bad xs agree) bad_bound

theorem distance_le_total {α : Type} (p q : α → Bool) (xs : List (α × Nat)) :
    massDistance (eventMass p xs) (eventMass q xs) ≤ totalWeight xs := by
  have hp := mass_le_total p xs
  have hq := mass_le_total q xs
  unfold massDistance
  omega

def triangular : Nat → Nat
  | 0 => 0
  | n + 1 => triangular n + n

theorem twice_triangular (n : Nat) : 2 * triangular n = n * (n - 1) := by
  induction n with
  | zero => rfl
  | succ n ih =>
    change 2 * (triangular n + n) = (n + 1) * n
    cases n with
    | zero => simp [triangular]
    | succ k =>
      simp only [Nat.succ_eq_add_one, Nat.add_sub_cancel, Nat.mul_add, Nat.add_mul,
        Nat.one_mul, Nat.mul_one] at ih ⊢
      omega

theorem budgeted_coupling {α : Type} (p q critical draw : α → Bool)
    (xs : List (α × Nat)) (N Q : Nat)
    (agree : ∀ a, (critical a || draw a) = false → p a = q a)
    (draw_bound : N * eventMass draw xs ≤ triangular Q * totalWeight xs) :
    N * massDistance (eventMass p xs) (eventMass q xs) ≤
      N * eventMass critical xs + triangular Q * totalWeight xs := by
  have hd := difference_lemma p q (fun a => critical a || draw a) xs agree
  have hu := mass_or_bound critical draw xs
  calc
    N * massDistance (eventMass p xs) (eventMass q xs)
      ≤ N * eventMass (fun a => critical a || draw a) xs := Nat.mul_le_mul_left N hd
    _ ≤ N * (eventMass critical xs + eventMass draw xs) := Nat.mul_le_mul_left N hu
    _ = N * eventMass critical xs + N * eventMass draw xs := Nat.mul_add _ _ _
    _ ≤ N * eventMass critical xs + triangular Q * totalWeight xs :=
      Nat.add_le_add_left draw_bound _

theorem lr_triangle_bound (real0 real1 ideal bound0 bound1 : Nat)
    (h0 : massDistance real0 ideal ≤ bound0) (h1 : massDistance real1 ideal ≤ bound1) :
    massDistance real0 real1 ≤ bound0 + bound1 := by
  have ht := distance_triangle real0 ideal real1
  have hs : massDistance ideal real1 = massDistance real1 ideal := by
    unfold massDistance
    omega
  rw [hs] at ht
  omega

set_option exponentiation.threshold 512 in
theorem state_space_positive : 0 < (2 ^ 384 : Nat) := Nat.pow_pos (by decide)

/-- Integer masses for the fresh uniform / unused-output coupling kernel. -/
theorem retry_total_weight (N d : Nat) (hd : d ≤ N) :
    (N - d) * (N - d) + d * (N - d) = N * (N - d) := by
  rw [← Nat.add_mul, Nat.sub_add_cancel hd]

theorem retry_output_weight (N d : Nat) (hd : d ≤ N) : (N - d) + d = N :=
  Nat.sub_add_cancel hd

theorem retry_bad_fraction (N d : Nat) :
    N * (d * (N - d)) = d * (N * (N - d)) := by
  rw [← Nat.mul_assoc, Nat.mul_comm N d, Nat.mul_assoc]

theorem retry_total_positive (N d : Nat) (hd : d < N) : 0 < N * (N - d) := by
  apply Nat.mul_pos <;> omega

set_option exponentiation.threshold 512 in
theorem state_rate_capacity : (2 ^ 128 : Nat) * 2 ^ 256 = 2 ^ 384 := by
  rw [← Nat.pow_add]

def xorVector {n : Nat} (value mask : Vector Byte n) : Vector Byte n :=
  Vector.ofFn fun i => value.get i ^^^ mask.get i

theorem xorVector_involutive {n : Nat} (value mask : Vector Byte n) :
    xorVector (xorVector value mask) mask = value := by
  apply Vector.ext
  intro i hi
  simp [xorVector, Vector.get, BitVec.xor_assoc]

def xorPermutation {n : Nat} (mask : Vector Byte n) : Permutation (Vector Byte n) where
  forward value := xorVector value mask
  backward value := xorVector value mask
  backward_forward value := xorVector_involutive value mask
  forward_backward value := xorVector_involutive value mask

end CrossWeave.Security
