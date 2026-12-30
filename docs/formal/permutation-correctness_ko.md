# 규범 순열의 함수적 가역성

[Permutation.lean](../../proofs/CrossWeave/Permutation.lean)은 384비트 전체 정의역에서 순차 XOR lane 갱신, 한 라운드, 합성 순열과 공개 P12/P16의 정방향·역방향 항등성을 기계 검증한다. 규범에 기술된 역함수 절차를 실제 함수와 일반 정리로 옮겼다.

lane i의 두 입력은(i+1) mod6과(i+3) mod6이다. 둘 다 i가 아니므로 i의 XOR 갱신은 그 마스크를 바꾸지 않는다. 동일 갱신을 두 번 하면 원래 lane으로 돌아간다. 이 불변식을 각 lane과 모든 r에 대해 증명하고,0/2/4/1/3/5의 역순으로 fold를 취소한다. 공개 상수 XOR, lane 재배열의 역 인덱스, 좌/우 회전의 상쇄를 결합해 각 round의 좌·우 역함수를 얻는다.

라운드 인덱스도 역순인 fold를 정의해 임의 prefix의 양방향 항등성을 증명했다.105번 직렬화 정리를 연결하여 모든48byte 입력에서 inverseBytes12(p12 x)=x, p12(inverseBytes12 x)=x 및16라운드의 두 방향을 얻었다. Nat helper의0..15밖 동작은 명시한 전체 함수 확장이며 공개 순열은 규범12/16을 유지한다.

[검증 기록](../../research/results/validation/permutation-invertibility.json)은 실제 완료한 정리 이름·소스 hash·각 정리의 공리를 포함한다. word-level 가역성은 투명한 Lean 정리이고 byte 표현 교량은105번의 명시된 검사 신뢰를 이어받는다. 새 목표 공리나 미완료 증명을 넣지 않았다.

```sh
cd proofs
lake build CrossWeave
```

이 결과의 분류는 MACHINE_CHECKED인 기능 정확성이다. 순열이 가역이라는 사실로 기밀성·인증·실제 사용의 보안 수준을 결론 내리지 않는다. 실제 C 계산과의 연결 범위는107번에서 별도로 다룬다. 공개 라이브러리 API에 역순열을 추가하지 않았다.
