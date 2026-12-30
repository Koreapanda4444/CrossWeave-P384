# 인증 출력과 실패 원자성 계약

[Contracts.lean](../../proofs/CrossWeave/Contracts.lean)은 검증 결정과 호출자 출력의 정규화된 transaction 모델이다. 길이→capacity→NULL→주소 범위→overlap의 우선순위를 정의하고, 주소+길이 overflow 검사와0길이 range 비중첩을 증명했다. 길이0인 데이터 출력이 NULL이면 capacity도0이어야 한다는 공개 계약을 유지한다.

검증 실패, 필요한 할당 실패, 인증 실패의 모든 transaction 분기에서 호출자 data/tag 출력은 before와 같다. 성공 시에는 실제 결과 prefix만 기록하고 여유 suffix는 보존한다. 결과 길이≤실제 살아 있는 출력 객체 길이라는 전제 아래 객체 길이도 유지된다. 복호화는 tag 입력을 바꾸지 않는다.

인증 결과는 private 단계의 Except 값으로 전달하고, 출력 commit 이전에 tagMatched 사건이 있어야 한다는 trace 계약을 증명했다. 인증 전에 private 임시 평문을 계산하는 것과 호출자에게 공개하는 것을 구분한다. 규범 decryptChecked가 전체16byte 기대 tag와 불일치하면 authentication 오류라는 정리도 연결했다. 이 정리는 공격자가 올바른 tag를 예측하지 못한다는 보안 주장이 아니다.

| 실제 C 단계 | 형식 모델 | 연결 범위 |
| --- | --- | --- |
| cw_validate_aead의 길이/capacity/포인터/range/overlap | Checks/preflight, Range | 실제 predicate 의미를 소스로 검토; 모든 C 포인터 의미론의 증명 아님 |
| 임시 할당과 오류 반환 | needsAllocation/allocationOK, error observation | 유효 객체·정직한 capacity가 전제 |
| private 계산·CRYPTO_memcmp·memcpy | verified decision, tagMatched, commitData | 전체 tag 결정과 정상 commit 순서; 소스 검토/실행 대조 |
| cw_free와 local tag/state cleanup | cleanupEvents | private wipe→free 등 정리 의무의 추상 trace; 실제 소거는120번 검증 |

C의 실제 계약 관련 CTest6/6도 재검증했다. 인자799개·실패 주입·in-place·변조·실제 최대 길이 검사는 기존 범위 그대로 유지한다. [기록](../../research/results/validation/output-contract-correctness.json)에15개 모델 정리·실제 공리와 C검사 결과를 두었다. 모델은 MACHINE_CHECKED, 실제 C검사는 TESTED, C-to-model 연결은 REVIEWED다.

```sh
cd proofs
lake build CrossWeave
```

dangling pointer·거짓 capacity·동시에 바뀌는 객체·외부 OpenSSL/컴파일러 전체·레지스터/캐시의 물리 소거는 이 모델의 보장에 포함하지 않는다. 이를 완전한 C프로그램 검증이라고 표시하지 않는다.
