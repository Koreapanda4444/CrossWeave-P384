import CrossWeave.SecurityModel

namespace CrossWeave.Security.AEAD
open CrossWeave

def mixKey (s : ByteState) (key : List Byte) : ByteState :=
  Vector.ofFn fun i => if 16 ≤ i.val ∧ i.val < 32 then
    s i ^^^ key.getD (i.val - 16) 0 else s i

def initState (primitives : CoupledPrimitives) (key nonce : List Byte) : ByteState :=
  let input : ByteState := Vector.ofFn fun i =>
    if i.val < 16 then nonce.getD i.val 0
    else if i.val < 32 then key.getD (i.val - 16) 0
    else initialVector.getD (i.val - 32) 0
  mixKey (primitives.p16.forward input) key

def advance (primitives : CoupledPrimitives) (ctx : Cursor) (s : ByteState) (domain : Byte) : Cursor :=
  {state := if ctx.pos.val = 15 then primitives.p.forward (xorByte s 47 domain) else s,
   pos := ⟨(ctx.pos.val + 1) % 16, Nat.mod_lt _ (by decide)⟩}

def adStep (primitives : CoupledPrimitives) (ctx : Cursor) (b : Byte) : Byte × Cursor :=
  (b, advance primitives ctx (xorByte ctx.state ctx.pos.val b) 0x11)

def feedback (primitives : CoupledPrimitives) (ctx : Cursor) (c : Byte) : Cursor :=
  advance primitives ctx (setByte ctx.state ctx.pos.val c) 0x21

def encStep (primitives : CoupledPrimitives) (ctx : Cursor) (b : Byte) : Byte × Cursor :=
  let c := b ^^^ byteAt ctx.state ctx.pos.val
  (c, feedback primitives ctx c)

def decStep (primitives : CoupledPrimitives) (ctx : Cursor) (c : Byte) : Byte × Cursor :=
  (c ^^^ byteAt ctx.state ctx.pos.val, feedback primitives ctx c)

def finishTail (primitives : CoupledPrimitives) (ctx : Cursor) (domain : Byte) : ByteState :=
  primitives.p.forward (xorByte (xorByte ctx.state ctx.pos.val 0x80) 47 domain)

def absorbAD (primitives : CoupledPrimitives) (s : ByteState) (ad : List Byte) : ByteState :=
  finishTail primitives (walk (adStep primitives) ⟨s, 0⟩ ad).2 0x12

def makeTag (primitives : CoupledPrimitives) (s : ByteState) (key : List Byte) : List Byte :=
  let t := primitives.p16.forward (xorByte (mixKey s key) 47 0x31)
  (List.range 16).map (fun j => byteAt t j ^^^ key.getD j 0)

def encrypt (primitives : CoupledPrimitives) (key nonce ad message : List Byte) : List Byte × List Byte :=
  let s := absorbAD primitives (initState primitives key nonce) ad
  let (ciphertext, last) := walk (encStep primitives) ⟨s, 0⟩ message
  (ciphertext, makeTag primitives (finishTail primitives last 0x22) key)

def decrypt (primitives : CoupledPrimitives) (key nonce ad ciphertext tag : List Byte) : Option (List Byte) :=
  let s := absorbAD primitives (initState primitives key nonce) ad
  let (plaintext, last) := walk (decStep primitives) ⟨s, 0⟩ ciphertext
  if makeTag primitives (finishTail primitives last 0x22) key = tag then some plaintext else none

@[simp] theorem real_p16_function : realPrimitives.p16.forward = CrossWeave.p16 :=
  funext real_p16_matches

@[simp] theorem init_real (key nonce : List Byte) :
    initState realPrimitives key nonce = initializeState key nonce := by
  simp only [initState, initializeState, mixKey, real_p16_function]

@[simp] theorem advance_real (ctx : Cursor) (s : ByteState) (domain : Byte) :
    advance realPrimitives ctx s domain = CrossWeave.advance ctx s domain := rfl

@[simp] theorem adStep_real : adStep realPrimitives = CrossWeave.adStep := rfl
@[simp] theorem encStep_real : encStep realPrimitives = CrossWeave.encStep := rfl
@[simp] theorem decStep_real : decStep realPrimitives = CrossWeave.decStep := rfl

@[simp] theorem finish_real (ctx : Cursor) (domain : Byte) :
    finishTail realPrimitives ctx domain = CrossWeave.finishTail ctx domain := rfl

@[simp] theorem absorb_real (s : ByteState) (ad : List Byte) :
    absorbAD realPrimitives s ad = CrossWeave.absorbAD s ad := by
  simp only [absorbAD, CrossWeave.absorbAD, adStep_real, finish_real]

@[simp] theorem tag_real (s : ByteState) (key : List Byte) :
    makeTag realPrimitives s key = CrossWeave.makeTag s key := by
  simp only [makeTag, CrossWeave.makeTag, finalizeState, mixKey, real_p16_function]

theorem encrypt_real (key nonce ad message : List Byte) :
    encrypt realPrimitives key nonce ad message = encryptCore key nonce ad message := by
  simp only [encrypt, encryptCore, init_real, absorb_real, encStep_real,
    finish_real, tag_real, finishMessage]

theorem decrypt_real (key nonce ad ciphertext tag : List Byte) :
    decrypt realPrimitives key nonce ad ciphertext tag = decryptCore key nonce ad ciphertext tag := by
  simp only [decrypt, decryptCore, init_real, absorb_real, decStep_real,
    finish_real, tag_real, finishMessage]

end CrossWeave.Security.AEAD
