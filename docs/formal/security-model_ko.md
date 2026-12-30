# 보안 정의와 가정

[SecurityModel.lean](../../proofs/CrossWeave/SecurityModel.lean)은 단일 사용자·고정 key/nonce/tag 폭·길이 제한·oracle transcript·재생 제외·질의 예산과 공유 순열을 정의한다. 함수적 연결6개를 기계 검증했으며 모델 정의 자체를 보안 증명이라고 표시하지 않는다. [실행 기록](../../research/results/validation/security-model.json), [가정 목록](security-assumptions.json)에 전제를 고유ID로 둔다.

## 실제와 이상 모델

R은 기존 고정 P12/P16이다. Q는 실제12..15라운드의 합성이다. P16=Q∘P12와 양방향 가역성, inverse=P12^-1∘Q^-1를 증명했다. I-Q에서는 단일 균등 무작위384bit P를 한 번 뽑고 실제 Q를 고정해 P16=Q∘P를 정의한다. I-PQ에서는 독립 P/Q를 각각 한 번 뽑지만 P16이 P를 공유한다는 관계는 유지한다. forward/inverse는 하나의 일관된 table을 공유한다. I-Q/I-PQ의 가정을 실제 고정 R이 충족했다고 선언하지 않는다.

## 기밀성

기본 목표는 nonce-respecting IND$-CPA다. 실제 암호화 결과와 같은 길이의 독립 균등 ciphertext/tag를 구별하는 확률 차이를 사용한다. 같은 nonce를 암호화에 두 번 쓰지 않으며 nonce/AD/길이와 공개 순열 응답은 관측한다. 균등 key는128bits이고 caller 제공 key의 실제 엔트로피를 검증했다는 뜻은 아니다.

동일 길이 두 평문에 대한 LR은 별도 corollary이며 AdvLR=|Pr[D(view1)=1]−Pr[D(view0)=1]|로 정의한다. win−1/2와의 factor2를 혼동하지 않는다. verification을 허용하는 목표는 과거 LR/encryption에서 반환한 정확한(N,A,C,T) 전체를 복호화 질의하지 않는 규칙을 추가한다. 이 확장의 증명은 CPA에서 자동으로 완료되지 않는다.

## 무결성과 반복 검증

무결성은 검증이 plaintext를 반환한(N,A,C,T)가 이전 암호화 응답의 정확한 전체 tuple이 아닌 사건의 확률이다. nonce는 검증에서 반복할 수 있고 실패 검증 뒤에 다른 tag나 같은 tag를 다시 낼 수 있다. 실패의 관측과 조건부 확률을 숨기지 않는다. 동일(N,A,C) target의 기대 tag는 결정적이므로 재시도 때 새 독립 tag로 뽑지 않는다. 기존 encryption-origin의 정확한 tuple을 성공 수에서 제외하는 것은 게임 정의이며 실제 API의 replay 방지 기능을 뜻하지 않는다.

## 예산·관측·내부 사건

qE/qV는 암호화/검증 호출, qP는 P12 및 파생P16의 공개 정·역 호출이 사용한 기본 P 질의, 이번 장의 sigma_data는 모든 AEAD AD/message의 tail 포함 P12 호출 수다. 기본 P 총 호출 상한은 Q=qP+2(qE+qV)+sigma_data다. 기존 연구의 sigma_all은 초기화/최종화를 포함하여 sigma_all=sigma_data+2(qE+qV)다. 역사적 문서와 원본 수치는 바꾸지 않았다. I-PQ의 공개 Q 질의 qQ는 별도로 기록하며 두 개의 독립 P12/P16 table로 바꾸지 않는다. 사용자는1명으로 고정한다.

증명용 PrimitiveEntry history는 private 단계·owner·offset·critical 여부와 P의 실제 input/output edge를 갖는다. 이 ghost 정보는 공개 transcript가 아니다. fullCriticalSeparation은 의미가 다른 critical edge의 재사용/노출을 제외하는 내부 조건이다. owner/offset은 임의 label이 아니라 실제 semantic prefix/target과 대응해야 한다. privacy와authenticity는 critical call의 선택과 허용되는 재생이 달라 동일한 Bad 사건으로 자동 취급하지 않는다. 관련 확률 상계와 실제 AEAD simulation 연결은 아직 증명 의무다. 이를0으로 놓거나 '안전하다'를 가정하는 방식은 사용하지 않는다.

길이/상태의 수학적 모델은 valid-call 영역을 대상으로 한다. dangling pointer, 거짓 capacity, OS/physical side channel은 밖에 있다. 인증 전 호출자 출력 비공개는110번 기능 계약이고 실제 constant-time 범위는121번에서 별도로 검토한다.

정의 비교의 기준은 [Rogaway2002 §3](https://web.cs.ucdavis.edu/~rogaway/papers/ad.pdf)와 [RFC5116 §2–3](https://www.rfc-editor.org/rfc/rfc5116.html)이다. 기존 논문의 특정 구성에 관한 보안 정리를 CrossWeave에 차용한 것이 아니다.

```sh
cd proofs
lake build CrossWeave
```
