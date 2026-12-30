# 고정 라운드 구현과 규범 수식의 대응

실제 채택된 src/crossweave_p384.c의16개 공개 round case와6개 순차 갱신을 읽어96개64bit 식을 [Refinement.lean](../../proofs/CrossWeave/Refinement.lean)으로 옮겼다. 각 식이 규범 localF와 같다는 정리를 rfl로 검사했다. 실제 공리 감사는96개 모두 Lean 기본 논리의 propext와 Quot.sound를 보고하며 목표를 가정한 추가 공리나 native checker는 없다. 입력 a/b의 모든64bit 값에 대한 식의 동등성이며 KAT의 유한 일치와 구분한다.

[연결 검사](../../tests/formal/check_refinement.py)는 제한된 C 구문만 허용한다. lane 순서·이웃 인덱스·회전/AND/add/XOR 식·생산 round pipeline·P12/P16 wrapper의 고정 count를 검사한다. 임의 C parser나 완전한 ISO C 의미론이 아니다.272byte 공개 상수도 규범의 SHAKE256 도메인에서 독립 산출해 C/Lean 배열과 대조한다. 실제 소스가 바뀌면 검증된 Lean 식과의 바이트 대응을 거부하며 잘못된 회전·갱신 대상·직렬화 대상3개 음성 대조를 포함한다.

전칭 산술 정리는 MACHINE_CHECKED, C 구문/의미 연결은 REVIEWED, 실제 public함수·참조/KAT 결과는 TESTED로 구분한다. 동일한 생산 소스 바이트로 빌드한 기준선의 constants·round·vectors·public API·13,472 corpus·AEAD KAT 관련 CTest7/7을 다시 통과했다. [기록](../../research/results/validation/fixed-round-equivalence.json)에 source/proof SHA256, 모든 정리의 실제 공리와 적용 범위가 있다.

```sh
python tests/formal/check_refinement.py
cd proofs
lake build CrossWeave
```

--write는 검토한 C subset에서 proof source를 재생성한다. 단순 재생성은 새 검증 성공이 아니며 이후 Lean build가 실제 식을 다시 확인해야 한다. 현재 C 소스와 공개 API·KAT·생산 구현은 수정하지 않았다. 전체 C 메모리, compiler translation, 모든 native 바이너리의 동등성을 증명했다고 표현하지 않는다.

최초 보고서 작성 검사는 의존성이 전혀 없다고 잘못 가정해 중단됐다. 실제 의존성을 기록하도록 수정했으며 검증된96개 수식과 증명은 바뀌지 않았다.
