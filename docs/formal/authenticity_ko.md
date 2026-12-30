# 조건부 인증과 검증 질의를 제공하는 기밀성

## 인증 게임과 사건

[보안 모델](security-model_ko.md)의 단일 사용자 게임을 사용한다. 정상 암호화에서 받은 정확한 `(nonce, AD, ciphertext, tag)`의 재전송은 위조가 아니다. 검증은 같은 nonce나 ciphertext의 반복을 허용한다. 라이브러리 자체에는 replay 상태가 없다. 태그 전체128bit를 비교하며, 실패 시 평문을 반환하지 않는 규범 함수를 대상으로 한다.

N=2^384, T=2^128이고 P는 공개 고정 전단사 Q와 독립인 균등 무작위 순열이다. P16은 Q∘P다. q는 init/final을 포함한 기본 P 호출 총 상한이다. V는 최종 제출까지 포함한 모든 검증 시도 수다. 최종 제출을 별도로 세는 게임이라면 V=qV+1로 바꾸고 q에도 그 최종 검증의 init/data/final P 호출을 포함해야 한다. B(q)=q(q−1)/(2N)이다.

기밀성 문서와 달리 **인증 critical edge는 최종 tag를 만드는 P edge**다. owner는 canonical `(nonce, AD, ciphertext)`이고 phase=final, offset=0이다. 같은 target에 대한 반복 검증은 같은 edge/tag를 재사용한다. AD와 ciphertext의 공통 prefix 재계산, 초기화의 정상 재사용 자체를 bad로 세지 않는다.

Bad_auth는 이 final edge가 다른 semantic target/용도에서 재사용되거나 공개 정/역질의로 노출되는 사건이다. 나중에 해당 edge에 닿는 데이터/초기화 호출도 포함한다. 실제 같은 target의 반복 호출은 제외하지만 owner를 임의로 다시 붙여 충돌을 감출 수는 없다. P16 및 역질의는 공통 P table로 정규화한다. **Pr_I-Q[Bad_auth]≤β_auth**는 명시적으로 남기는 전제이며, 이 연구는 그 확률의 작고 유용한 정량 상계를 완성하지 않았다.

## 고정 태그의 정확한 fiber

최종 P 응답 U와 key K를 고정하면 tag는 `rate(Q(U)) XOR K`다. 임의의 tag t에 대해

`capacity c ↦ Q⁻¹(join(t XOR K, c))`

는32byte capacity 공간과 tag=t인 전체48byte 상태 사이의 전단사다. 역함수는 `capacity(Q(U))`다. [Authenticity.lean](../../proofs/CrossWeave/Authenticity.lean)은 두 역관계, tag 일치, injectivity와 공간 크기 관계를 기계 검증한다. 따라서 균등 U의 tag는 균등128bit이며 각 tag의 fiber 크기는2^256이다. 이는 균등 U라는 전제에서의 성질이다. 실제 final 입력의 fresh 여부나 실제 고정 R의 안전성을 이 개수만으로 결론 내리지 않는다.

## 수기 coupling과 반복 실패

실제 게임은 하나의 양방향 순열 table을 사용한다. 이상 비교 게임은 공개/비critical 계산을 위한 정상 auxiliary table과 final target별 독립 균등 latent tag를 사용한다. 새 critical 응답은 전체 공간의 U로 생성하고 같은 target에는 반드시 memoize한다. 공개/비critical 새 응답은 [기밀성 증명](confidentiality_ko.md)의 retry kernel로 결합한다. 같은 final target의 계산은 결정적이며, 다른 용도의 재사용/노출 전에 각 게임의 private 상태와 출력은 일치한다. 각 신규 배정의 기존 점 수 d≤호출 순서 i이므로 draw 불일치 총 확률은 B(q) 이하이다. 첫 draw 불일치보다 앞선 critical separation 실패는 실제 Bad_auth에 포함된다. 이력 귀납과 difference lemma로 실제 위조와 이상 게임의 위조 확률 차이는 β_auth+B(q) 이하이다.

알려진 암호화 target의 latent tag는 이미 공개되었다. 같은 올바른 tag는 재전송이라 제외되고, 다른 tag는 항상 실패한다. 알려지지 않은 target에서 j개의 서로 다른 tag 추측이 실패한 뒤에는 같은 고정 latent tag가 남은 T−j개 중 균등하다. 같은 실패 추측을 반복하면 성공 확률0이다. 따라서 1≤V≤T에서, 이전 성공이 없는 각 시도의 성공 확률은 최대 `1/(T−V+1)`이다. j≤V−1이므로 분모는 양수다. 이 양성과 분모 순서는 Lean으로 검증했다. 이력별 조건부 확률에 union bound를 적용하며 시도들의 독립성은 가정하지 않는다.

V=0이면 g=0, 1≤V≤T이면 `g(V,T)=min(1,V/(T−V+1))`, V>T이면 g=1로 정의한다. 반복 실패 뒤에도 각 시도가 항상1/T라고 단정하지 않는다. 더 날카로운 V/T 경계는 이 문서의 결과로 주장하지 않는다.

**C-AUTH.** 위 전제와 정의 아래

$$
\Pr_{I-Q}[\mathrm{fresh\ accepted}]\le
\min\{1,\;\beta_{auth}+B(q)+g(V,T)\}.
$$

Q를 독립 균등하게 고르는 I-PQ에서는 Q를 고정한 위 정리를 평균한다. 실제 R에 대한 이식, β_auth의 정량 상계, 전체 확률 게임의 기계화와 외부 전문 검토는 미완료다. 기밀성의 성립을 인증의 전제로 사용하지 않았다.

## 검증 질의를 제공하는 기밀성

정확한 암호화-origin 재전송을 제외하는 검증 게임을, 허용된 모든 검증에 reject를 반환하는 게임으로 바꾼다. 같은 P를 처음에 한 번 샘플한 공통 공간에서 두 게임은 첫 fresh acceptance 전까지 같은 관측을 준다. 정상 core는 순수 함수이므로 숨겨진 실패 검증의 계산을 지워도 이미 샘플된 P나 공개 순열 값은 변하지 않는다. lazy table의 계산 순서가 달라졌다는 이유로 새로운 독립 P를 샘플하지 않는다.

F_auth를 위 인증 상계로 두고, reject 응답을 받는 CPA 공격자의 Bad_priv 확률을 β_priv^reject로 둔다. [C-PRIV-CPA](confidentiality_ko.md)와 difference lemma를 적용하면

`Adv_IND$-CCA ≤ min(1, β_priv^reject + B(q) + F_auth)`.

β_priv^reject를 원래 검증 게임의 β_priv와 근거 없이 같게 놓지 않는다. LR 형식은 각 branch에 이 game hop과 삼각부등식을 적용한다. 이 연결은 수기 증명이며 Lean에서 전체 adaptive CCA 게임을 구축한 결과가 아니다.

## 보장 범위

기계 검증은 순열/XOR/fiber와 유한 counting/분모 보조정리다. adaptive table coupling 및 이력 조건부 확률의 연결은 수기 증명이고, 전체 보안 정리는 미해결 사건 확률을 전제로 하는 **CONDITIONAL** 결과다. 실용적인 사용량, 키 수명, 실제 알고리즘의128bit 보안, 물리적 부채널 안전성 또는 외부 감사를 보장하지 않는다. C 구현은 전체 tag 비교와 성공 전 출력 비공개, 실패 원자성, 정상 nonce/길이 계약을 지켜야 한다. 그 구현 검증은 별도 API·메모리·상수 시간 기록에 연결한다.
