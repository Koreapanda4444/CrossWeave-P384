# 수학적 보장과 남은 의무

## 결과의 분류

현재 규범과 실제 채택 C 코어를 유지한 채 새로 작성한 결과다. 기존 실험·공격 분석·성능 측정의 성공을 새 증명의 근거로 세지 않는다. 고정 P12/P16의 상수와 직렬화, 공개 KAT도 변경하지 않았다.

| 범위 | 완료 결과 | 분류 | 적용 경계 |
| --- | --- | --- | --- |
| LE64·48byte 상태·회전·mod 덧셈 | 11개 공개 정리 및8개 private helper | MACHINE_CHECKED | Lean BitVec/Vector 규범 |
| lane/round/P12/P16 | 26개 양방향 역관계 | MACHINE_CHECKED | 모든 상태; 보안 강도 의미 없음 |
| 고정 round 최적화 | 96개 모든64bit 입력 scalar 등식 | MACHINE_CHECKED | restricted C mapping은 별도 REVIEWED |
| AD·message·tail | 19개 길이·위치·호출 수 불변식 | MACHINE_CHECKED | 모든 유한 리스트; 정상 상한 연결 |
| 정상 암복호화 | 9개 feedback/전체 round-trip 정리 | MACHINE_CHECKED | 정상 길이·성공 storage 가정 |
| 오류·출력·인증 순서 | 15개 정리 | MACHINE_CHECKED | 정규화 transaction 모델; 실제 C 별도 검사 |
| 실제/이상 순열 모델 | 6개 합성·공유 순열 등식 | MACHINE_CHECKED | 실제 P16=Q∘P12; 독립으로 취급하지 않음 |
| 확률 counting·coupling 산술 | 22개 유한 weighted 정리 | MACHINE_CHECKED | 전체 adaptive 게임을 기계화한 것은 아님 |
| parameterized AEAD | 11개 실제 규범으로의 함수 refinement | MACHINE_CHECKED | 모든 입력에서의 순수 함수 대응 |
| tag fiber와 반복 검증 분모 | 14개 정리 | MACHINE_CHECKED | 균등 final 응답/고정 전단사 조건 |
| 기밀성·인증·검증 포함 기밀성 | 명시 β 및 이상 순열 가정 아래 수기 증명 | CONDITIONAL | 실제 R의 보안이나 작은 β를 증명하지 못함 |

공개 정리 합계229개, private helper8개다. [전체 이름과 전이 공리](../../research/results/validation/formal-assumption-audit.json)는 파일별 목록으로 제공한다. KAT10개는 실행 검사이고 정리 수에 합산하지 않는다. [주장 레지스트리](claims.json)는 더 넓은 구현 검증까지 포함하므로 아직 진행 중인 구현 항목과 위 수학 결과를 구분한다.

## 의존 관계

| 결론 | 필요한 결과·전제 | 아직 별도로 남는 연결 |
| --- | --- | --- |
| 순열 전단사 | serialization, XOR shear 역순, 재배열/회전 역 | 실제 컴파일러·heap 모델 |
| 전체 정상 round-trip | 동일 초기화·AD, ciphertext feedback invariant, tag 일치 | 호출자의 live object/alias·메모리 확보 |
| 실패 출력 원자성 | 검증 선행, private staging, tag 뒤 commit | 실제 C 경로·cleanse·allocation 검사 |
| I-Q의 조건부 CPA | 균등 P, 독립 고정 Q, nonce-respecting, Pr Bad_priv≤β_priv | 작은 β_priv, 실제 고정 R로의 환원 |
| I-Q의 조건부 인증 | 균등 P, Q, final target memoization, Pr Bad_auth≤β_auth | 작은 β_auth, 전체 game/ghost 기계화 |
| 검증 포함 기밀성 | reject-game CPA, fresh-acceptance game hop | reject 이력의 별도 β, 외부 증명 검토 |

N=2^384, T=2^128, B(q)=q(q−1)/(2N)이다. q는 기본 P 총 호출 수로 init/final을 포함한다. 과거 σ_all과 현재 σ_data를 혼용하지 않는다. `q=qP+2(qE+qV)+σ_data=qP+σ_all`의 동일한 예산을 사용한다.

[기밀성 정리](confidentiality_ko.md)는 `Adv_IND$CPA≤min(1,β_priv+B(q))`이며 LR 확률차이는 두 branch의 β와2B(q)를 더한다. [인증 정리](authenticity_ko.md)는 `Pr[fresh accepted]≤min(1,β_auth+B(q)+g(V,T))`다. V는 최종 제출을 포함한다. g는 V=0에서0, 1≤V≤T에서 min(1,V/(T−V+1)), 그 밖에는1이다. 검증 포함 기밀성은 reject 이력의 CPA 경계에 인증 game-hop 항을 더한다. 모든 β는 실제 정의된 내부 사건 확률의 상계 전제이며 값은 미확정이다. β=0이나 실용적인 수명으로 치환하지 않는다.

## 끝내지 못한 증명 의무

1. 실제 도달 가능한 이력에서 canonical critical P edge의 재사용/노출 확률 β를 작게 제한하려 했다. 공유 순열과 target 재계산을 정규화하고 정확한 table/retry coupling까지 정리했지만, 적응적 관측 뒤 전체 이력에 대한 유용한 정량 상계를 완성하지 못했다. 관련 결과는 **OPEN**이다.
2. 이상 순열 정리를 실제 고정 R로 옮기는 환원은 없다. 실제 P12/P16의 정확한 공유 관계와 functional refinement는 증명했으나 고정 R을 균등 순열로 취급할 근거가 되지 않는다. 실제 full-round 보안 비트와 키 수명은 **NOT_EVALUATED**다.
3. 전체 adaptive probability game과 proof ghost의 실제 추출 대응은 수기로 검토했다. 유한 counting과 projection/refinement만 기계화했다. 전체 게임 기계화는 **OPEN**이다.
4. 실제 C 전 구문·포인터·heap·컴파일러·기계어의 정제 증명은 없다. 96개 산술 등식, 소스 bridge, 실행 검사를 구분한다. 이 범위의 완전한 기계 증명은 **NOT_EVALUATED**다.
5. 실제 제3자 전문가 검토·논문 게재·동료 심사는 없다. 내부 감사와 독립 언어 구현을 외부 검토로 세지 않는다. 학술적 신규성도 입증하지 않았다.

이 미완료 항목은 수행한 증명을 생략한 자리가 아니라 실제 완성 지점과 그 밖의 연결이다. 독립 구현·메모리·이식성 검증은 뒤의 별도 근거로 추가한다. 연구 결과는 외부 전문 검토 전의 연구용 구성이고 운영 암호의 안전성 인증이 아니다.
