import CrossWeave.Contracts

namespace CrossWeave.Security
open CrossWeave

structure Permutation (α : Type) where
  forward : α → α
  backward : α → α
  backward_forward : ∀ x, backward (forward x) = x
  forward_backward : ∀ x, forward (backward x) = x

def compose {α : Type} (q p : Permutation α) : Permutation α where
  forward x := q.forward (p.forward x)
  backward x := p.backward (q.backward x)
  backward_forward x := by simp only [q.backward_forward, p.backward_forward]
  forward_backward x := by simp only [p.forward_backward, q.forward_backward]

def suffixRounds : List Nat := [12, 13, 14, 15]

def suffixLanes (s : Lanes) : Lanes :=
  suffixRounds.foldl (fun current r => round r current) s

def suffixBytes (s : ByteState) : ByteState := encodeState (suffixLanes (decodeState s))

def inverseSuffixBytes (s : ByteState) : ByteState :=
  encodeState (suffixRounds.reverse.foldl
    (fun current r => inverseRound r current) (decodeState s))

theorem prefix_suffix_lanes (s : Lanes) : permute 16 s = suffixLanes (permute 12 s) := by
  have hr : List.range 16 = List.range 12 ++ suffixRounds := by decide
  simp only [permute, suffixLanes, hr, List.foldl_append]

theorem actual_shared_permutation (s : ByteState) : p16 s = suffixBytes (p12 s) := by
  simp only [p12, p16, permuteBytes, suffixBytes, decode_encode, prefix_suffix_lanes]

theorem inverse_suffix_forward (s : ByteState) : inverseSuffixBytes (suffixBytes s) = s := by
  simp only [inverseSuffixBytes, suffixBytes, suffixLanes, decode_encode,
    reverse_round_fold, encode_decode]

theorem suffix_inverse_forward (s : ByteState) : suffixBytes (inverseSuffixBytes s) = s := by
  simp only [inverseSuffixBytes, suffixBytes, suffixLanes, decode_encode,
    round_reverse_fold, encode_decode]

def actualP : Permutation ByteState :=
  ⟨p12, inverseBytes 12, p12_left_inverse, p12_right_inverse⟩

def actualQ : Permutation ByteState :=
  ⟨suffixBytes, inverseSuffixBytes, inverse_suffix_forward, suffix_inverse_forward⟩

structure CoupledPrimitives where
  p : Permutation ByteState
  q : Permutation ByteState

def CoupledPrimitives.p16 (primitives : CoupledPrimitives) := compose primitives.q primitives.p

theorem coupled_inverse_order (primitives : CoupledPrimitives) (s : ByteState) :
    primitives.p16.backward s = primitives.p.backward (primitives.q.backward s) := rfl

def realPrimitives : CoupledPrimitives := ⟨actualP, actualQ⟩

theorem real_p16_matches (s : ByteState) : realPrimitives.p16.forward s = p16 s := by
  exact (actual_shared_permutation s).symm

inductive Model where
  | real | idealPFixedQ | independentIdealPQ
  deriving DecidableEq, Repr

abbrev Key := Vector Byte 16
abbrev Nonce := Vector Byte 16
abbrev Tag := Vector Byte 16

structure Message where
  bytes : List Byte
  bounded : bytes.length ≤ 16777216

structure LRRequest where
  nonce : Nonce
  ad : Message
  left : Message
  right : Message
  sameLength : left.bytes.length = right.bytes.length

structure VerifyRequest where
  nonce : Nonce
  ad : Message
  ciphertext : Message
  tag : Tag

inductive PermutationDirection where
  | p12Forward | p12Backward | p16Forward | p16Backward | qForward | qBackward
  deriving DecidableEq, Repr

inductive TranscriptEvent where
  | encryption (request : LRRequest) (ciphertext : Message) (tag : Tag)
  | verification (request : VerifyRequest) (plaintext : Option (List Byte))
  | permutation (direction : PermutationDirection) (input output : ByteState)

def encryptionNonces : List TranscriptEvent → List Nonce
  | [] => []
  | .encryption request _ _ :: rest => request.nonce :: encryptionNonces rest
  | _ :: rest => encryptionNonces rest

def nonceRespecting (transcript : List TranscriptEvent) : Prop :=
  (encryptionNonces transcript).Pairwise (fun a b => a ≠ b)

def sameRecord (request : VerifyRequest) (event : TranscriptEvent) : Prop :=
  match event with
  | .encryption original ciphertext tag =>
      request.nonce = original.nonce ∧ request.ad.bytes = original.ad.bytes ∧
      request.ciphertext.bytes = ciphertext.bytes ∧ request.tag = tag
  | _ => False

def permittedPrivacyVerification (before : List TranscriptEvent) (request : VerifyRequest) : Prop :=
  ∀ event ∈ before, ¬sameRecord request event

def freshAccepted (before : List TranscriptEvent) (request : VerifyRequest)
    (plaintext : Option (List Byte)) : Prop :=
  plaintext.isSome = true ∧ ∀ event ∈ before, ¬sameRecord request event

structure Budget where
  encryptionQueries : Nat
  verificationQueries : Nat
  publicPQueries : Nat
  publicQQueries : Nat
  dataPermutationCalls : Nat

def Budget.totalP (budget : Budget) : Nat := budget.publicPQueries +
  2 * (budget.encryptionQueries + budget.verificationQueries) + budget.dataPermutationCalls

inductive PrivatePhase where
  | initialization | associatedData | message | finalization
  deriving DecidableEq, Repr

/-- Proof-only history. It is not an observable transcript or an attack runner. -/
structure PrimitiveEntry where
  input : ByteState
  output : ByteState
  isPublic : Bool
  phase : PrivatePhase
  owner : Nat
  offset : Nat
  isCritical : Bool

def conflictingEntry (earlier later : PrimitiveEntry) : Prop :=
  (earlier.input = later.input ∨ earlier.output = later.output) ∧
  (earlier.owner ≠ later.owner ∨ earlier.phase ≠ later.phase ∨
    earlier.offset ≠ later.offset ∨ earlier.isPublic ≠ later.isPublic)

def criticalSeparation (history : List PrimitiveEntry) : Prop :=
  ∀ earlier ∈ history, ∀ later ∈ history,
    earlier.isCritical = true → later.isPublic = true →
    ¬conflictingEntry earlier later

/-- Also exclude unintended cross-purpose private reuse of a critical table edge. -/
def fullCriticalSeparation (history : List PrimitiveEntry) : Prop :=
  ∀ earlier ∈ history, ∀ later ∈ history,
    earlier.isCritical = true → ¬conflictingEntry earlier later

def totalWeight {α : Type} (samples : List (α × Nat)) : Nat :=
  (samples.map Prod.snd).sum

def eventMass {α : Type} (event : α → Bool) (samples : List (α × Nat)) : Nat :=
  (samples.map (fun sample => if event sample.1 then sample.2 else 0)).sum

structure FiniteExperiment (α : Type) where
  samples : List (α × Nat)
  positive : 0 < totalWeight samples

end CrossWeave.Security
