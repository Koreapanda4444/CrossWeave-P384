import CrossWeave.RoundTrip

namespace CrossWeave

structure Checks where
  lengths : Bool
  capacity : Bool
  pointers : Bool
  ranges : Bool
  overlap : Bool

def preflight (checks : Checks) : Except Error Unit :=
  if !checks.lengths then .error .length
  else if !checks.capacity then .error .capacity
  else if !checks.pointers then .error .invalidArgument
  else if !checks.ranges then .error .invalidArgument
  else if !checks.overlap then .error .overlap
  else .ok ()

theorem length_error_precedes (c : Checks) (h : c.lengths = false) :
    preflight c = .error .length := by simp [preflight, h]

theorem capacity_error_precedes (c : Checks) (hl : c.lengths = true)
    (hc : c.capacity = false) : preflight c = .error .capacity := by
  simp [preflight, hl, hc]

theorem pointer_error_precedes (c : Checks) (hl : c.lengths = true)
    (hc : c.capacity = true) (hp : c.pointers = false) :
    preflight c = .error .invalidArgument := by simp [preflight, hl, hc, hp]

def outputNullAllowed (n capacity : Nat) : Prop := n = 0 ∧ capacity = 0

theorem null_output_requires_zero (n capacity : Nat) :
    outputNullAllowed n capacity ↔ n = 0 ∧ capacity = 0 := Iff.rfl

theorem range_overflow_check (address length maximum : Nat) (h : address ≤ maximum) :
    length ≤ maximum - address ↔ address + length ≤ maximum := by omega

structure Range where
  first : Nat
  length : Nat

def rangesOverlap (a b : Range) : Prop :=
  a.length ≠ 0 ∧ b.length ≠ 0 ∧
    a.first < b.first + b.length ∧ b.first < a.first + a.length

theorem overlap_symmetric (a b : Range) : rangesOverlap a b ↔ rangesOverlap b a := by
  simp only [rangesOverlap]
  omega

theorem zero_range_no_overlap (a b : Range) (h : a.length = 0) : ¬rangesOverlap a b := by
  simp [rangesOverlap, h]

structure Outputs where
  data : List Byte
  tag : List Byte

def writePrefix (value before : List Byte) : List Byte := value ++ before.drop value.length

theorem written_prefix (value before : List Byte) :
    (writePrefix value before).take value.length = value := by simp [writePrefix]

theorem preserved_suffix (value before : List Byte) :
    (writePrefix value before).drop value.length = before.drop value.length := by simp [writePrefix]

theorem preserved_capacity (value before : List Byte) (h : value.length ≤ before.length) :
    (writePrefix value before).length = before.length := by
  simp only [writePrefix, List.length_append, List.length_drop]
  omega

inductive Event where
  | validated | allocated | privateComputed | tagMatched | tagMismatched
  | commitData | commitTag | wipePrivate | freePrivate | wipeTag | wipeState
  deriving DecidableEq, Repr

def cleanupEvents (allocated : Bool) : List Event :=
  (if allocated then [.wipePrivate, .freePrivate] else []) ++ [.wipeTag, .wipeState]

structure Observation where
  status : Except Error Unit
  output : Outputs
  events : List Event

def decryptTransaction (before : Outputs) (checks : Checks)
    (needsAllocation allocationOK : Bool) (verified : Except Error (List Byte)) : Observation :=
  match preflight checks with
  | .error e => ⟨.error e, before, []⟩
  | .ok _ =>
    if needsAllocation && !allocationOK then
      ⟨.error .allocation, before, [.validated]⟩
    else
      let leadIn : List Event := [.validated] ++
        (if needsAllocation then [.allocated] else []) ++ [.privateComputed]
      match verified with
      | .error e =>
        ⟨.error e, before, leadIn ++ [.tagMismatched] ++ cleanupEvents needsAllocation⟩
      | .ok plaintext =>
        ⟨.ok (), ⟨writePrefix plaintext before.data, before.tag⟩,
          leadIn ++ [.tagMatched, .commitData] ++ cleanupEvents needsAllocation⟩

def encryptTransaction (before : Outputs) (checks : Checks)
    (needsAllocation allocationOK : Bool) (staged : Outputs) : Observation :=
  match preflight checks with
  | .error e => ⟨.error e, before, []⟩
  | .ok _ =>
    if needsAllocation && !allocationOK then
      ⟨.error .allocation, before, [.validated]⟩
    else
      ⟨.ok (), ⟨writePrefix staged.data before.data, writePrefix staged.tag before.tag⟩,
        [.validated] ++ (if needsAllocation then [.allocated] else []) ++
        [.privateComputed, .commitData, .commitTag] ++ cleanupEvents needsAllocation⟩

theorem decrypt_failure_atomic (before : Outputs) (checks : Checks)
    (need alloc : Bool) (verified : Except Error (List Byte)) (e : Error)
    (failed : (decryptTransaction before checks need alloc verified).status = .error e) :
    (decryptTransaction before checks need alloc verified).output = before := by
  cases hp : preflight checks with
  | error err => simp [decryptTransaction, hp]
  | ok u =>
    cases need <;> cases alloc <;> cases verified <;>
      simp_all [decryptTransaction, hp]

theorem encrypt_failure_atomic (before : Outputs) (checks : Checks)
    (need alloc : Bool) (staged : Outputs) (e : Error)
    (failed : (encryptTransaction before checks need alloc staged).status = .error e) :
    (encryptTransaction before checks need alloc staged).output = before := by
  cases hp : preflight checks with
  | error err => simp [encryptTransaction, hp]
  | ok u => cases need <;> cases alloc <;> simp_all [encryptTransaction, hp]

def authorizedRelease : List Event → Prop
  | [] => True
  | .tagMatched :: _ => True
  | .commitData :: _ => False
  | _ :: rest => authorizedRelease rest

theorem decrypt_release_authorized (before : Outputs) (checks : Checks)
    (need alloc : Bool) (verified : Except Error (List Byte)) :
    authorizedRelease (decryptTransaction before checks need alloc verified).events := by
  cases hp : preflight checks with
  | error err => simp [decryptTransaction, hp, authorizedRelease]
  | ok u =>
    cases need <;> cases alloc <;> cases verified <;>
      simp [decryptTransaction, hp, cleanupEvents, authorizedRelease]

theorem decrypt_preserves_tag (before : Outputs) (checks : Checks)
    (need alloc : Bool) (verified : Except Error (List Byte)) :
    (decryptTransaction before checks need alloc verified).output.tag = before.tag := by
  cases hp : preflight checks with
  | error err => simp [decryptTransaction, hp]
  | ok u => cases need <;> cases alloc <;> cases verified <;> simp [decryptTransaction, hp]

theorem mismatched_tag_is_rejected (key nonce ad ciphertext tag : List Byte)
    (hl : validLengths key nonce ad ciphertext) (ht : tag.length = 16)
    (mismatch : makeTag (finishMessage
      (walk decStep ⟨absorbAD (initializeState key nonce) ad, 0⟩ ciphertext).2) key ≠ tag) :
    decryptChecked key nonce ad ciphertext tag = .error .authentication := by
  simp only [decryptChecked, if_pos (And.intro hl ht), decryptCore, if_neg mismatch]

end CrossWeave
