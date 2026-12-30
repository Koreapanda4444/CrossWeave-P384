import Std

/-! Pure normative model. C pointers, allocation and erasure are outside this model. -/
namespace CrossWeave

abbrev Byte := BitVec 8
abbrev Word := BitVec 64
abbrev Bytes8 := Fin 8 → Byte
abbrev ByteState := Vector Byte 48
abbrev Lanes := Vector Word 6

instance {α : Type} {n : Nat} : CoeFun (Vector α n) (fun _ => Fin n → α) where
  coe s := s.get

def loadLE (b : Bytes8) : Word :=
  ((((((b 7 ++ b 6) ++ b 5) ++ b 4) ++ b 3) ++ b 2) ++ b 1) ++ b 0

def storeLE (x : Word) : Bytes8 := fun i =>
  match i.val with
  | 0 => x.extractLsb' 0 8
  | 1 => x.extractLsb' 8 8
  | 2 => x.extractLsb' 16 8
  | 3 => x.extractLsb' 24 8
  | 4 => x.extractLsb' 32 8
  | 5 => x.extractLsb' 40 8
  | 6 => x.extractLsb' 48 8
  | _ => x.extractLsb' 56 8

def decodeState (bytes : ByteState) : Lanes := Vector.ofFn fun i =>
  loadLE (fun j => bytes ⟨8 * i.val + j.val, by omega⟩)

def encodeState (lanes : Lanes) : ByteState := Vector.ofFn fun j =>
  storeLE (lanes ⟨j.val / 8, by omega⟩) ⟨j.val % 8, Nat.mod_lt _ (by decide)⟩

def setLane (s : Lanes) (i : Fin 6) (v : Word) : Lanes :=
  Vector.ofFn fun j => if j = i then v else s j

def localF (a b : Word) (r i : Nat) : Word :=
  a.rotateLeft ((7 * i + 3 * r) % 63 + 1) ^^^
  b.rotateLeft ((13 * i + 5 * r) % 63 + 1) ^^^
  (a &&& b.rotateLeft 11) ^^^ (a + b)

def neighbour (i : Fin 6) (offset : Nat) : Fin 6 :=
  ⟨(i.val + offset) % 6, Nat.mod_lt _ (by decide)⟩

def laneStep (r : Nat) (i : Fin 6) (s : Lanes) : Lanes :=
  setLane s i (s i ^^^ localF (s (neighbour i 1)) (s (neighbour i 3)) r i.val)

def laneOrder : List (Fin 6) := [0, 2, 4, 1, 3, 5]

def updates (r : Nat) (s : Lanes) : Lanes :=
  laneOrder.foldl (fun current i => laneStep r i current) s

-- Literal constants are checked independently against normative SHAKE256 domains.
def roundConstants : Array (Word × Word) := #[
  (0xcab26712b1223857, 0x52cf70dd96cd3c07),
  (0x5b536fa99b0e76ec, 0x55a3e3e027b41324),
  (0xb657e57382c69161, 0x4480adfa3fde023c),
  (0xb37258bc16d8ddf1, 0x25c4b80d404a2c88),
  (0x62683d1214747bc1, 0x6a696e32d7bfe3a7),
  (0xc0cc3c91816f3d72, 0x0b5c39fe505bdfd4),
  (0xaa86befd07888133, 0x3507668f58feccf9),
  (0x776800d2687514a3, 0x9193e6c57fc5d659),
  (0x102a6da583eb9173, 0x3ef0f449f622c300),
  (0x3c19f564a70a046f, 0x7eeed671b9947029),
  (0x8de8a9f16082b6dc, 0x6353959d1da1d328),
  (0x1b17d4ffa5ba97e2, 0x117fc84a51a54852),
  (0xbde32af03a4a6516, 0x9922344ba7957fef),
  (0xb9abd67ed490138a, 0xf9da6c4aef5cdefa),
  (0x10f445b59f03ded6, 0x9e365bdd5b1b5316),
  (0xde43a64dcbd1505a, 0x4fdca47ea98dcff8)
]

def addConstants (r : Nat) (s : Lanes) : Lanes :=
  let rc := (roundConstants[r]?).getD (0, 0)
  setLane (setLane s 0 (s 0 ^^^ rc.1)) 3 (s 3 ^^^ rc.2)

def permIndex (i : Fin 6) : Fin 6 :=
  match i.val with
  | 0 => 2 | 1 => 5 | 2 => 1 | 3 => 4 | 4 => 0 | _ => 3

def rotAmount (i : Fin 6) : Nat :=
  match i.val with
  | 0 => 1 | 1 => 7 | 2 => 19 | 3 => 31 | 4 => 43 | _ => 57

def round (r : Nat) (s : Lanes) : Lanes :=
  let t := addConstants r (updates r s)
  Vector.ofFn fun i => (t (permIndex i)).rotateLeft (rotAmount i)

def permute (count : Nat) (s : Lanes) : Lanes :=
  (List.range count).foldl (fun current r => round r current) s

def permuteBytes (count : Nat) (s : ByteState) : ByteState :=
  encodeState (permute count (decodeState s))

def p12 := permuteBytes 12
def p16 := permuteBytes 16

def byteAt (s : ByteState) (n : Nat) : Byte :=
  if h : n < 48 then s ⟨n, h⟩ else 0

def setByte (s : ByteState) (n : Nat) (b : Byte) : ByteState :=
  Vector.ofFn fun i => if i.val = n then b else s i

def xorByte (s : ByteState) (n : Nat) (b : Byte) : ByteState :=
  setByte s n (byteAt s n ^^^ b)

def initialVector : List Byte := [0x8d, 0x65, 0xb4, 0xd7, 0x91, 0x7d, 0x81, 0xbb, 0xd9, 0x80, 0x3c, 0x3, 0xa1, 0x16, 0x40, 0x43]

def initializeState (key nonce : List Byte) : ByteState :=
  let input : ByteState := Vector.ofFn fun i =>
    if i.val < 16 then nonce.getD i.val 0
    else if i.val < 32 then key.getD (i.val - 16) 0
    else initialVector.getD (i.val - 32) 0
  let s := p16 input
  Vector.ofFn fun i => if 16 ≤ i.val ∧ i.val < 32 then
    s i ^^^ key.getD (i.val - 16) 0 else s i

structure Cursor where
  state : ByteState
  pos : Fin 16

def advance (ctx : Cursor) (s : ByteState) (domain : Byte) : Cursor :=
  {state := if ctx.pos.val = 15 then p12 (xorByte s 47 domain) else s,
   pos := ⟨(ctx.pos.val + 1) % 16, Nat.mod_lt _ (by decide)⟩}

def adStep (ctx : Cursor) (b : Byte) : Byte × Cursor :=
  (b, advance ctx (xorByte ctx.state ctx.pos.val b) 0x11)

def feedback (ctx : Cursor) (c : Byte) : Cursor :=
  advance ctx (setByte ctx.state ctx.pos.val c) 0x21

def encStep (ctx : Cursor) (b : Byte) : Byte × Cursor :=
  let c := b ^^^ byteAt ctx.state ctx.pos.val
  (c, feedback ctx c)

def decStep (ctx : Cursor) (c : Byte) : Byte × Cursor :=
  (c ^^^ byteAt ctx.state ctx.pos.val, feedback ctx c)

def walk (step : Cursor → Byte → Byte × Cursor) (ctx : Cursor) :
    List Byte → List Byte × Cursor
  | [] => ([], ctx)
  | b :: rest =>
    let (out, next) := step ctx b
    let (tail, last) := walk step next rest
    (out :: tail, last)

def finishTail (ctx : Cursor) (domain : Byte) : ByteState :=
  p12 (xorByte (xorByte ctx.state ctx.pos.val 0x80) 47 domain)

def absorbAD (s : ByteState) (ad : List Byte) : ByteState :=
  finishTail (walk adStep ⟨s, 0⟩ ad).2 0x12

def finishMessage (ctx : Cursor) : ByteState := finishTail ctx 0x22

def finalizeState (s : ByteState) (key : List Byte) : ByteState :=
  let t : ByteState := Vector.ofFn fun i => if 16 ≤ i.val ∧ i.val < 32 then
    s i ^^^ key.getD (i.val - 16) 0 else s i
  p16 (xorByte t 47 0x31)

def makeTag (s : ByteState) (key : List Byte) : List Byte :=
  let t := finalizeState s key
  (List.range 16).map (fun j => byteAt t j ^^^ key.getD j 0)

def encryptCore (key nonce ad message : List Byte) : List Byte × List Byte :=
  let s := absorbAD (initializeState key nonce) ad
  let (ciphertext, last) := walk encStep ⟨s, 0⟩ message
  (ciphertext, makeTag (finishMessage last) key)

def decryptCore (key nonce ad ciphertext tag : List Byte) : Option (List Byte) :=
  let s := absorbAD (initializeState key nonce) ad
  let (plaintext, last) := walk decStep ⟨s, 0⟩ ciphertext
  if makeTag (finishMessage last) key = tag then some plaintext else none

inductive Error where
  | invalidArgument | length | capacity | overlap | allocation | authentication
  deriving DecidableEq, Repr

def errorCode : Error → Nat
  | .invalidArgument => 1 | .length => 2 | .capacity => 3
  | .overlap => 4 | .allocation => 5 | .authentication => 7

def validLengths (key nonce ad message : List Byte) : Prop :=
  key.length = 16 ∧ nonce.length = 16 ∧ ad.length ≤ 16777216 ∧ message.length ≤ 16777216

instance (key nonce ad message : List Byte) : Decidable (validLengths key nonce ad message) :=
  inferInstanceAs (Decidable (key.length = 16 ∧ nonce.length = 16 ∧ ad.length ≤ 16777216 ∧ message.length ≤ 16777216))

def encryptChecked (key nonce ad message : List Byte) : Except Error (List Byte × List Byte) :=
  if validLengths key nonce ad message then .ok (encryptCore key nonce ad message) else .error .length

def decryptChecked (key nonce ad ciphertext tag : List Byte) : Except Error (List Byte) :=
  if validLengths key nonce ad ciphertext ∧ tag.length = 16 then
    match decryptCore key nonce ad ciphertext tag with
    | some plaintext => .ok plaintext
    | none => .error .authentication
  else .error .length

end CrossWeave
