import CrossWeave.Permutation

/- Generated from the restricted production C expressions. -/
namespace CrossWeave.Refinement
open CrossWeave

theorem fixed_0_0 (a b : Word) :
    a.rotateLeft 1 ^^^ b.rotateLeft 1 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 0 0 := by rfl

theorem fixed_0_2 (a b : Word) :
    a.rotateLeft 15 ^^^ b.rotateLeft 27 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 0 2 := by rfl

theorem fixed_0_4 (a b : Word) :
    a.rotateLeft 29 ^^^ b.rotateLeft 53 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 0 4 := by rfl

theorem fixed_0_1 (a b : Word) :
    a.rotateLeft 8 ^^^ b.rotateLeft 14 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 0 1 := by rfl

theorem fixed_0_3 (a b : Word) :
    a.rotateLeft 22 ^^^ b.rotateLeft 40 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 0 3 := by rfl

theorem fixed_0_5 (a b : Word) :
    a.rotateLeft 36 ^^^ b.rotateLeft 3 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 0 5 := by rfl

theorem fixed_1_0 (a b : Word) :
    a.rotateLeft 4 ^^^ b.rotateLeft 6 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 1 0 := by rfl

theorem fixed_1_2 (a b : Word) :
    a.rotateLeft 18 ^^^ b.rotateLeft 32 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 1 2 := by rfl

theorem fixed_1_4 (a b : Word) :
    a.rotateLeft 32 ^^^ b.rotateLeft 58 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 1 4 := by rfl

theorem fixed_1_1 (a b : Word) :
    a.rotateLeft 11 ^^^ b.rotateLeft 19 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 1 1 := by rfl

theorem fixed_1_3 (a b : Word) :
    a.rotateLeft 25 ^^^ b.rotateLeft 45 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 1 3 := by rfl

theorem fixed_1_5 (a b : Word) :
    a.rotateLeft 39 ^^^ b.rotateLeft 8 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 1 5 := by rfl

theorem fixed_2_0 (a b : Word) :
    a.rotateLeft 7 ^^^ b.rotateLeft 11 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 2 0 := by rfl

theorem fixed_2_2 (a b : Word) :
    a.rotateLeft 21 ^^^ b.rotateLeft 37 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 2 2 := by rfl

theorem fixed_2_4 (a b : Word) :
    a.rotateLeft 35 ^^^ b.rotateLeft 63 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 2 4 := by rfl

theorem fixed_2_1 (a b : Word) :
    a.rotateLeft 14 ^^^ b.rotateLeft 24 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 2 1 := by rfl

theorem fixed_2_3 (a b : Word) :
    a.rotateLeft 28 ^^^ b.rotateLeft 50 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 2 3 := by rfl

theorem fixed_2_5 (a b : Word) :
    a.rotateLeft 42 ^^^ b.rotateLeft 13 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 2 5 := by rfl

theorem fixed_3_0 (a b : Word) :
    a.rotateLeft 10 ^^^ b.rotateLeft 16 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 3 0 := by rfl

theorem fixed_3_2 (a b : Word) :
    a.rotateLeft 24 ^^^ b.rotateLeft 42 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 3 2 := by rfl

theorem fixed_3_4 (a b : Word) :
    a.rotateLeft 38 ^^^ b.rotateLeft 5 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 3 4 := by rfl

theorem fixed_3_1 (a b : Word) :
    a.rotateLeft 17 ^^^ b.rotateLeft 29 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 3 1 := by rfl

theorem fixed_3_3 (a b : Word) :
    a.rotateLeft 31 ^^^ b.rotateLeft 55 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 3 3 := by rfl

theorem fixed_3_5 (a b : Word) :
    a.rotateLeft 45 ^^^ b.rotateLeft 18 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 3 5 := by rfl

theorem fixed_4_0 (a b : Word) :
    a.rotateLeft 13 ^^^ b.rotateLeft 21 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 4 0 := by rfl

theorem fixed_4_2 (a b : Word) :
    a.rotateLeft 27 ^^^ b.rotateLeft 47 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 4 2 := by rfl

theorem fixed_4_4 (a b : Word) :
    a.rotateLeft 41 ^^^ b.rotateLeft 10 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 4 4 := by rfl

theorem fixed_4_1 (a b : Word) :
    a.rotateLeft 20 ^^^ b.rotateLeft 34 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 4 1 := by rfl

theorem fixed_4_3 (a b : Word) :
    a.rotateLeft 34 ^^^ b.rotateLeft 60 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 4 3 := by rfl

theorem fixed_4_5 (a b : Word) :
    a.rotateLeft 48 ^^^ b.rotateLeft 23 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 4 5 := by rfl

theorem fixed_5_0 (a b : Word) :
    a.rotateLeft 16 ^^^ b.rotateLeft 26 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 5 0 := by rfl

theorem fixed_5_2 (a b : Word) :
    a.rotateLeft 30 ^^^ b.rotateLeft 52 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 5 2 := by rfl

theorem fixed_5_4 (a b : Word) :
    a.rotateLeft 44 ^^^ b.rotateLeft 15 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 5 4 := by rfl

theorem fixed_5_1 (a b : Word) :
    a.rotateLeft 23 ^^^ b.rotateLeft 39 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 5 1 := by rfl

theorem fixed_5_3 (a b : Word) :
    a.rotateLeft 37 ^^^ b.rotateLeft 2 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 5 3 := by rfl

theorem fixed_5_5 (a b : Word) :
    a.rotateLeft 51 ^^^ b.rotateLeft 28 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 5 5 := by rfl

theorem fixed_6_0 (a b : Word) :
    a.rotateLeft 19 ^^^ b.rotateLeft 31 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 6 0 := by rfl

theorem fixed_6_2 (a b : Word) :
    a.rotateLeft 33 ^^^ b.rotateLeft 57 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 6 2 := by rfl

theorem fixed_6_4 (a b : Word) :
    a.rotateLeft 47 ^^^ b.rotateLeft 20 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 6 4 := by rfl

theorem fixed_6_1 (a b : Word) :
    a.rotateLeft 26 ^^^ b.rotateLeft 44 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 6 1 := by rfl

theorem fixed_6_3 (a b : Word) :
    a.rotateLeft 40 ^^^ b.rotateLeft 7 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 6 3 := by rfl

theorem fixed_6_5 (a b : Word) :
    a.rotateLeft 54 ^^^ b.rotateLeft 33 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 6 5 := by rfl

theorem fixed_7_0 (a b : Word) :
    a.rotateLeft 22 ^^^ b.rotateLeft 36 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 7 0 := by rfl

theorem fixed_7_2 (a b : Word) :
    a.rotateLeft 36 ^^^ b.rotateLeft 62 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 7 2 := by rfl

theorem fixed_7_4 (a b : Word) :
    a.rotateLeft 50 ^^^ b.rotateLeft 25 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 7 4 := by rfl

theorem fixed_7_1 (a b : Word) :
    a.rotateLeft 29 ^^^ b.rotateLeft 49 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 7 1 := by rfl

theorem fixed_7_3 (a b : Word) :
    a.rotateLeft 43 ^^^ b.rotateLeft 12 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 7 3 := by rfl

theorem fixed_7_5 (a b : Word) :
    a.rotateLeft 57 ^^^ b.rotateLeft 38 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 7 5 := by rfl

theorem fixed_8_0 (a b : Word) :
    a.rotateLeft 25 ^^^ b.rotateLeft 41 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 8 0 := by rfl

theorem fixed_8_2 (a b : Word) :
    a.rotateLeft 39 ^^^ b.rotateLeft 4 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 8 2 := by rfl

theorem fixed_8_4 (a b : Word) :
    a.rotateLeft 53 ^^^ b.rotateLeft 30 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 8 4 := by rfl

theorem fixed_8_1 (a b : Word) :
    a.rotateLeft 32 ^^^ b.rotateLeft 54 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 8 1 := by rfl

theorem fixed_8_3 (a b : Word) :
    a.rotateLeft 46 ^^^ b.rotateLeft 17 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 8 3 := by rfl

theorem fixed_8_5 (a b : Word) :
    a.rotateLeft 60 ^^^ b.rotateLeft 43 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 8 5 := by rfl

theorem fixed_9_0 (a b : Word) :
    a.rotateLeft 28 ^^^ b.rotateLeft 46 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 9 0 := by rfl

theorem fixed_9_2 (a b : Word) :
    a.rotateLeft 42 ^^^ b.rotateLeft 9 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 9 2 := by rfl

theorem fixed_9_4 (a b : Word) :
    a.rotateLeft 56 ^^^ b.rotateLeft 35 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 9 4 := by rfl

theorem fixed_9_1 (a b : Word) :
    a.rotateLeft 35 ^^^ b.rotateLeft 59 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 9 1 := by rfl

theorem fixed_9_3 (a b : Word) :
    a.rotateLeft 49 ^^^ b.rotateLeft 22 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 9 3 := by rfl

theorem fixed_9_5 (a b : Word) :
    a.rotateLeft 63 ^^^ b.rotateLeft 48 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 9 5 := by rfl

theorem fixed_10_0 (a b : Word) :
    a.rotateLeft 31 ^^^ b.rotateLeft 51 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 10 0 := by rfl

theorem fixed_10_2 (a b : Word) :
    a.rotateLeft 45 ^^^ b.rotateLeft 14 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 10 2 := by rfl

theorem fixed_10_4 (a b : Word) :
    a.rotateLeft 59 ^^^ b.rotateLeft 40 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 10 4 := by rfl

theorem fixed_10_1 (a b : Word) :
    a.rotateLeft 38 ^^^ b.rotateLeft 1 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 10 1 := by rfl

theorem fixed_10_3 (a b : Word) :
    a.rotateLeft 52 ^^^ b.rotateLeft 27 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 10 3 := by rfl

theorem fixed_10_5 (a b : Word) :
    a.rotateLeft 3 ^^^ b.rotateLeft 53 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 10 5 := by rfl

theorem fixed_11_0 (a b : Word) :
    a.rotateLeft 34 ^^^ b.rotateLeft 56 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 11 0 := by rfl

theorem fixed_11_2 (a b : Word) :
    a.rotateLeft 48 ^^^ b.rotateLeft 19 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 11 2 := by rfl

theorem fixed_11_4 (a b : Word) :
    a.rotateLeft 62 ^^^ b.rotateLeft 45 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 11 4 := by rfl

theorem fixed_11_1 (a b : Word) :
    a.rotateLeft 41 ^^^ b.rotateLeft 6 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 11 1 := by rfl

theorem fixed_11_3 (a b : Word) :
    a.rotateLeft 55 ^^^ b.rotateLeft 32 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 11 3 := by rfl

theorem fixed_11_5 (a b : Word) :
    a.rotateLeft 6 ^^^ b.rotateLeft 58 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 11 5 := by rfl

theorem fixed_12_0 (a b : Word) :
    a.rotateLeft 37 ^^^ b.rotateLeft 61 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 12 0 := by rfl

theorem fixed_12_2 (a b : Word) :
    a.rotateLeft 51 ^^^ b.rotateLeft 24 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 12 2 := by rfl

theorem fixed_12_4 (a b : Word) :
    a.rotateLeft 2 ^^^ b.rotateLeft 50 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 12 4 := by rfl

theorem fixed_12_1 (a b : Word) :
    a.rotateLeft 44 ^^^ b.rotateLeft 11 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 12 1 := by rfl

theorem fixed_12_3 (a b : Word) :
    a.rotateLeft 58 ^^^ b.rotateLeft 37 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 12 3 := by rfl

theorem fixed_12_5 (a b : Word) :
    a.rotateLeft 9 ^^^ b.rotateLeft 63 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 12 5 := by rfl

theorem fixed_13_0 (a b : Word) :
    a.rotateLeft 40 ^^^ b.rotateLeft 3 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 13 0 := by rfl

theorem fixed_13_2 (a b : Word) :
    a.rotateLeft 54 ^^^ b.rotateLeft 29 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 13 2 := by rfl

theorem fixed_13_4 (a b : Word) :
    a.rotateLeft 5 ^^^ b.rotateLeft 55 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 13 4 := by rfl

theorem fixed_13_1 (a b : Word) :
    a.rotateLeft 47 ^^^ b.rotateLeft 16 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 13 1 := by rfl

theorem fixed_13_3 (a b : Word) :
    a.rotateLeft 61 ^^^ b.rotateLeft 42 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 13 3 := by rfl

theorem fixed_13_5 (a b : Word) :
    a.rotateLeft 12 ^^^ b.rotateLeft 5 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 13 5 := by rfl

theorem fixed_14_0 (a b : Word) :
    a.rotateLeft 43 ^^^ b.rotateLeft 8 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 14 0 := by rfl

theorem fixed_14_2 (a b : Word) :
    a.rotateLeft 57 ^^^ b.rotateLeft 34 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 14 2 := by rfl

theorem fixed_14_4 (a b : Word) :
    a.rotateLeft 8 ^^^ b.rotateLeft 60 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 14 4 := by rfl

theorem fixed_14_1 (a b : Word) :
    a.rotateLeft 50 ^^^ b.rotateLeft 21 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 14 1 := by rfl

theorem fixed_14_3 (a b : Word) :
    a.rotateLeft 1 ^^^ b.rotateLeft 47 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 14 3 := by rfl

theorem fixed_14_5 (a b : Word) :
    a.rotateLeft 15 ^^^ b.rotateLeft 10 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 14 5 := by rfl

theorem fixed_15_0 (a b : Word) :
    a.rotateLeft 46 ^^^ b.rotateLeft 13 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 15 0 := by rfl

theorem fixed_15_2 (a b : Word) :
    a.rotateLeft 60 ^^^ b.rotateLeft 39 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 15 2 := by rfl

theorem fixed_15_4 (a b : Word) :
    a.rotateLeft 11 ^^^ b.rotateLeft 2 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 15 4 := by rfl

theorem fixed_15_1 (a b : Word) :
    a.rotateLeft 53 ^^^ b.rotateLeft 26 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 15 1 := by rfl

theorem fixed_15_3 (a b : Word) :
    a.rotateLeft 4 ^^^ b.rotateLeft 52 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 15 3 := by rfl

theorem fixed_15_5 (a b : Word) :
    a.rotateLeft 18 ^^^ b.rotateLeft 15 ^^^
      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b 15 5 := by rfl

end CrossWeave.Refinement
