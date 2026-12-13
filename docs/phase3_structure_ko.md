# P3 구조와 정확 계수의 범위

69–77번의 새 분석 대상은 균등 전체 상태 X의 A=F_186,299(X), B=F_187,300(X)다. 실제 64비트 회전·상수·순차 갱신을 유지한다. 공개 AEAD의 제어 가능한 입력 분포와는 다르다.

## 검증된 좌표 변환과 사건의 차이

첫 r0의 even lane 갱신 뒤 좌표 U_i=X_i XOR f(odd neighbours)를 사용한다. odd 좌표를 고정하면 각 even 좌표의 XOR는 자기 역함수다. 따라서 384비트 균등 측도를 보존한다. E186/E187은 even lane2의 bit58/59이며 odd 입력을 바꾸지 않으므로 이 좌표에서도 같은 차분이다. 이어서 원래 odd 갱신·RC·재배열을 적용하고 실제 r1/r2를 계산한다. 이 변환은 서로 다른 덧셈이나 라운드를 독립으로 가정하지 않는다.

| 사건 | 원래 cone 노드/도달 좌표 | 축약 cone 노드/도달 좌표 | 정확히 제외 가능한 좌표 |
| --- | --- | --- | --- |
| A | 4133 / 384 | 2997 / 376 | 103–108, 371, 372 |
| B | 4154 / 384 | 3020 / 378 | 104–108, 372 |

도달 가능한 좌표 수는 논리적 최소 support라는 주장이 아니다. 공유 XOR node는 상쇄하고 AND와 carry chain은 공유 원본 변수를 그대로 참조한다. 좌표 교량 3개는 BV의 반례 질의에서 UNSAT이고, 독립 proof checker는 사용하지 않았다. 새 DAG의 P0–P3/Q 350건 대조, 축약식 268건 C/BV 대조가 추가 근거다. 같은 X에서 A≠B인 실제 반례는 `p3-reductions.json`에 있다. 두 사건의 동일성은 기각되지만 다른 대칭의 부재나 주변 확률의 부등식을 증명한 것은 아니다.

## 정확 계수와 부분 경계

Tseitin 변수는 결정적인 보조 변수이며 원래 384개 변수만 분모에 들어간다. CNF 투영 계수와 정수 인자 제거는 자유 비트 12개 이하의 실제 완전열거로 검증했다. 공유 carry DP는 기존 P2의 8개 초기 carry 조건에서 알려진 정수와 일치했다. 이는 새 계수기의 양성 대조이고 P2를 신규 성과로 세지 않는다.

A/B와 네 결합 사건 각각에 투영 모델 1000개까지 열거했으나 정의역 전체 계수는 완료하지 못했다. 이어 4개 좌표의 16개 서로 겹치지 않는 영역에서 참/거짓 고정-support 부분공간을 확인했다. 각 영역의 전체 질량=참+거짓+미분류 질량을 정수로 검사했다. 참/거짓 대표는 C/Python으로 재생했고, 제외 좌표에는 사건이 의존하지 않으므로 그 대표의 자유 좌표 전체가 같은 값을 갖는다.

얻은 결정론적 경계는 A의 경우 2^-372 ≤ Pr(A) ≤ 1−2^-372, B 및 네 결합 사건은 2^-374 ≤ Pr(event) ≤ 1−2^-374이다. 거의 [0,1]이라 확률을 설명하는 유용한 좁은 경계가 아니다. 미분류 질량을 제거하거나 표본의 빈도를 증명으로 바꾸지 않았다. PAC backend는 선택·검증하지 않아 not_run이다. 정확 유리수나 compact carry 식은 여전히 확보하지 못했다.

## 사전 동결 확인 표본

각 주변 사건에 새 dataset 4개 × 2^20쌍을 사용했다. 총 8,388,608쌍, 가족 크기 8, 귀무 p=1/2, 정확 이항 log-p·pointwise Wilson99·가족별 Bonferroni 0.01이다. 모든 셀에서 유의한 편향을 재확인했다.

| 사건 | dataset | 반전 수 / 표본 | 관측 확률 |
| --- | --- | --- | --- |
| confirm-A | 0 | 13268 / 1048576 | 0.012653351 |
| confirm-A | 1 | 13152 / 1048576 | 0.012542725 |
| confirm-A | 2 | 13249 / 1048576 | 0.012635231 |
| confirm-A | 3 | 13394 / 1048576 | 0.012773514 |
| confirm-B | 0 | 16775 / 1048576 | 0.015997887 |
| confirm-B | 1 | 16994 / 1048576 | 0.016206741 |
| confirm-B | 2 | 16716 / 1048576 | 0.015941620 |
| confirm-B | 3 | 16376 / 1048576 | 0.015617371 |

별도 도메인의 같은 base 1,048,576개에 A/B를 함께 계산했다. (00,01,10,11)=(1021416,14091,10208,2861), 차분 평가는 2,097,152회다. 주변 빈도의 독립 곱이면 기대 11 셀은 약 211.282인데 관측값은 2861이다. 사전등록한 Fisher 조건부 양측 검정의 log-p는 −5329.077이다. 이 독립성 검정은 가족 크기 1이며 주변 가족 8과 합쳐 전체 FWER 0.01이라고 주장하지 않는다. 표본은 같은 입력을 고려한 강한 양의 의존성을 지지한다. 정확 결합분포의 증명이 아니다.

## 재현과 증거

`research/results/phase3/{dag-validation,count-validation,p3-reductions,p3-counts,p3-confirmation}.json`에 manifest·지문·실제 완료량·버전·검증 범위를 보존했다. `coordinate-proofs/`에 BV 질의가 있다. 다음은 실제 도구다.

```sh
python research/phase3/check_dag.py build-p3/research/phase3/phase3_worker --output build-p3/dag.json
python research/phase3/check_counting.py
python research/phase3/check_reductions.py build-p3/research/phase3/phase3_worker --output build-p3/reductions.json
python research/phase3/count_events.py build-p3/research/phase3/phase3_worker --output build-p3/counts.json
python research/phase3/confirm.py build-p3/research/phase3/phase3_diff_worker build-p3/research/phase3/phase3_joint_worker --output build-p3/confirmation.json --work build-p3/new-confirmation
```

같은 case/seed/chunk 재실행은 새 독립 표본이 아니다. 이번 결과는 전체 순열 최대 차분확률, 긴 라운드 안전성 또는 실제 AEAD 공격을 뜻하지 않는다. 외부 독립 검토는 실시하지 않았다.
