(set-option :timeout 5000)
(set-option :random-seed 0)
; API replay: solver.set(max_memory=1024) in MiB
; benchmark generated from python API
(set-info :status unknown)
(declare-fun x_0 () (_ BitVec 64))
(declare-fun x_prime_0 () (_ BitVec 64))
(declare-fun x_1 () (_ BitVec 64))
(declare-fun x_prime_1 () (_ BitVec 64))
(declare-fun x_2 () (_ BitVec 64))
(declare-fun x_prime_2 () (_ BitVec 64))
(declare-fun x_3 () (_ BitVec 64))
(declare-fun x_prime_3 () (_ BitVec 64))
(declare-fun x_4 () (_ BitVec 64))
(declare-fun x_prime_4 () (_ BitVec 64))
(declare-fun x_5 () (_ BitVec 64))
(declare-fun x_prime_5 () (_ BitVec 64))
(assert
 (= x_prime_0 (bvxor x_0 (_ bv1 64))))
(assert
 (= x_prime_1 (bvxor x_1 (_ bv0 64))))
(assert
 (= x_prime_2 (bvxor x_2 (_ bv0 64))))
(assert
 (= x_prime_3 (bvxor x_3 (_ bv0 64))))
(assert
 (= x_prime_4 (bvxor x_4 (_ bv0 64))))
(assert
 (= x_prime_5 (bvxor x_5 (_ bv0 64))))
(assert
 (= ((_ extract 0 0) (bvxor x_0 x_prime_0)) (_ bv1 1)))
(check-sat)
