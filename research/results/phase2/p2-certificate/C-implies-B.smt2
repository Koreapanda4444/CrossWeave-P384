(set-option :timeout 10000)
(set-option :random-seed 0)
; API replay: solver.set(max_memory=1024) in MiB
; benchmark generated from python API
(set-info :status unknown)
(declare-fun u0 () (_ BitVec 64))
(declare-fun v1 () (_ BitVec 64))
(declare-fun u4 () (_ BitVec 64))
(assert
 (let ((?x62 (bvxor (bvxor u4 (_ bv268435456 64)) (bvshl ((_ zero_extend 63) (bvxor ((_ extract 52 52) v1) (_ bv1 1))) (_ bv63 64)))))
(let ((?x86 (bvadd ?x62 u0)))
(let ((?x85 (bvadd u4 u0)))
(let ((?x87 (bvxor ?x85 ?x86)))
(let ((?x88 ((_ extract 39 39) ?x87)))
(and (= ((_ extract 60 60) ?x87) (_ bv1 1)) (= ?x88 (_ bv0 1)))))))))
(check-sat)
