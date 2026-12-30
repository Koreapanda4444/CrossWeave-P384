# 조건부 기밀성: 공통 table coupling

## 정의와 정리

이 문서의 E^{P,Q}는 규범에서 P12를 P, P16을 Q∘P로 바꾼 순수 함수다. [ParametricAEAD.lean](../../proofs/CrossWeave/ParametricAEAD.lean)은 그 함수들을 정의하고 실제 P/Q를 대입한 encrypt/decrypt가 기존 규범 core와 모든 입력에서 같다는 정리를 검증한다. 이는 무작위 P 가정을 실제 고정 R이 만족한다는 정리는 아니다.

N=2^384, Q는 공개된 고정 전단사, P는 그와 독립인 균등 무작위 순열이다. 이 절의 q는 기본 P 총 호출 상한이며111번 Budget.totalP와 같다. CPA에서는 qV=0이다. B(q)=q(q−1)/(2N)으로 둔다. 모든 확률은 단일 사용자·유한 자원·독립 초기128bit key·nonce-respecting encrypt·정상 길이 입력·공개된 관측의 게임에서 취한다.

Bad_priv는 실제 I-Q 이력의 privacy-critical P edge가 의도하지 않게 재사용되거나 공개 정/역질의에 노출되는 사건이다. 모든 private encryption P호출을 critical로 둔다. owner는 encryption 호출, phase는 init/AD/message/final, offset은 해당 블록 인덱스다. private호출 입력이 기존 table에 있거나, 나중의 공개 호출이 그 private input/output edge를 건드리면 포함한다. 반복된 공개 조회는 같은 공개 table 응답을 재사용한다. P16질의도 공통 P의 forward/backward edge로 정규화한다.

**C-PRIV-CPA.** Pr_I-Q[Bad_priv]≤β_priv라는 명시적 전제에서

$$
\operatorname{Adv}_{\mathrm{IND\$-CPA}}
\le \min\{1,\;\beta_{priv}+B(q)\}.
$$

β_priv는 새로 도출한 작은 상수가 아니라 아직 상계하지 못한 실제 내부 사건의 확률이다. 이를0으로 놓지 않는다. q(q−1)/(2N) 하나로 전체 보안 비트를 주장하지 않는다. 무작위 독립 Q를 고르는 I-PQ는 Q를 고정한 조건부 정리를 평균해 적용한다. 실제 고정 R에 대한 환원은 없다.

## 한 번의 정확한 coupling

기존 table의 서로 다른 응답 d개를 제외해야 하는 fresh draw를 생각한다. U를 전체 N점에서 균등하게 뽑고, U가 사용된 점 밖이면 Y=U, 안이면 Y를 N−d개 남은 점에서 균등하게 다시 뽑는다. 남은 점 y의 확률은 1/N+d/(N(N−d))=1/(N−d)이므로 Y는 올바른 without-replacement 응답이다. 불일치 확률은 정확히 d/N이다. 역방향의 새 입력 배정에도 같은 논증을 쓴다.

공통 정수 분모 N(N−d)에서 equal branch의 각 남은 점은 weight N−d, retry branch의 사용된/남은 점 쌍은 weight1이다. 총 weight=(N−d)^2+d(N−d)=N(N−d), 각 Y marginal weight=N, 불일치 weight=d(N−d)다. [SecurityCounting.lean](../../proofs/CrossWeave/SecurityCounting.lean)의 retry_* 정리들이 이 정규화와 양성을 검증한다.

## 실제 관측까지의 결합

실제 게임은 하나의 양방향 P table을 사용한다. 이상 비교 게임의 공개 P는 별도의 정상적인 균등 순열 table이고, private 계산용 phantom 응답은 독립 U다. 두 게임은 같은 key·공격자 coins·새 draw 후보를 공유한다. 공개 table에서 이미 아는 질의는 같은 응답을 주고, private edge에 닿으면 Bad_priv다. 새 공개 forward는 출력, backward는 입력을 위 kernel로 결합한다. 공개 P16은 Q/P의 합성으로 처리한다. 모든 새 draw 전 배정 점 수는 호출 순서 i 이하이므로 불일치 합계는 Σ(i=0..q−1)i/N=B(q) 이하이다. 이미 배정된 점을 다시 읽는 호출은 새 draw가 아니다.

private 호출은 Bad_priv가 발생하기 전에는 fresh이고 그 실제 응답과 phantom U가 일치한다. 초기화·AD와 message의 순서 및 빈 tail 처리는108번 불변식을 따른다. 따라서 첫 Bad 또는 draw 불일치 전까지 두 게임의 private 상태와 실제 관측은 귀납적으로 같다. 그 이후에는 각 게임의 본래 sampler로 계속 실행해 marginal 법칙을 유지한다. 첫 draw 불일치보다 먼저 발생한 separation 실패는 실제 I-Q 이력의 Bad_priv에도 포함되므로 그 확률은 β_priv 이하이다.

이상 게임에서 각 full block의 pad는 fresh U의128bit rate이고, ciphertext=message XOR pad는 전단사 마스킹이다. 부분 블록은 같은 균등 rate의 prefix이므로 역시 균등하다. 임의 길이 byte vector의 XOR 전단사는 xorVector_involutive/xorPermutation으로 검증했다. 마지막 tag는 fresh U에 고정 전단사 Q를 적용한 rate XOR key다. Q(U)는 전체 균등 상태이며 각128bit rate의 완성은2^256개라 tag도 균등하다. 이 유한 fiber와 실제 tag 함수의 대응은 [인증 보조정리](../../proofs/CrossWeave/Authenticity.lean)로 기계 검증했다. 각 응답의 새 U는 현재까지의 전체 이력과 독립이므로 선택된 plaintext/AD에 의존하지 않는 올바른 IND$ 비교 분포가 된다. key를 고정한 계산에서도 이 마스킹 성질은 성립한다.

두 게임이 달라지는 확률은 β_priv+B(q) 이하이다. 공통 확률공간의 difference lemma를 적용하면 명시한 advantage 경계를 얻는다. 미래의 Good 전체로 현재 분포를 조건화하거나, 관측 뒤에도 key가 균등하다고 가정하지 않았다.

## 기계 검증과 수기 증명의 경계

유한 weighted experiment에서 Pr[E]=eventMass(E)/totalWeight다. positive weight를 전제로 하는 이 표현의 분자에 대해 difference lemma, union bound, 삼각부등식, 거리≤전체 질량, budgeted_coupling과2·triangular(q)=q(q−1)을 검증했다. 상태 크기와128/256bit 곱의 정수 관계도 확인한다. 전체 adaptive 게임의 확률법칙·ghost history 추출·위 coupling의 모든 step을 Lean 확률 모나드로 기계화한 것은 아니다. 해당 연결은 이 절의 수기 증명이며 외부 검토 대상이다.

두 LR branch의 이상 관측 분포는 동일하므로 삼각부등식으로

$$
\operatorname{Adv}_{LR}\le\min\{1,\;\beta_0+\beta_1+2B(q)\}.
$$

이 정의는 확률 차이이며 win−1/2 convention과 factor2가 다르다. verification을 제공하는 확장은 인증 성공으로 인한 게임 차이를 추가해야 하므로 이 CPA 정리만으로 완료하지 않는다.

## 남은 의무

완료한 것은 명시 가정의 조건부 정리와 일반 counting/refinement의 기계 검증이다. 실제 reachable history에서 β_priv를 작게 제한하는 정량 증명, 고정 R로의 연결, 전체 probability-game 기계화는 미완료다. 초기 공개 key-guess의 단순 상계를 AEAD 관측 뒤 이력에 재사용하지 않는다. 따라서 실제 키 수명·안전한 총 호출량·full-round 보안 비트를 발행하지 않는다. [검증 기록](../../research/results/validation/conditional-confidentiality.json)에 가정·완료 범위·미완료 의무를 함께 보존한다.

```sh
cd proofs
lake build CrossWeave
```
