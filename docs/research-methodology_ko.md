# 실험 방법론

## 원본 입력과 기술 모델

`research/common/baseline_inputs.py`, `exact_records.py`, `structure_records.py`는 기존 seed·SHAKE label·dataset ID·지문 규칙을 보존한다. 원본 등록은 `research/experiments/registrations` 및 `manifests`에 있으며 바이트를 바꾸지 않았다. 역사적 domain과 phase 식별자는 입력과 증거 출처의 일부다.

정확 BV/DAG/CNF는 같은 원본 변수를 공유한다. Tseitin 보조변수는 결정적이므로 계수 분모에는 원래 384변수만 들어간다. 투영 확률·full differential·trail/hull·모델 SAT·실제 키/nonce 도달 가능성은 별개다. SAT는 독립 C/Python으로 재생하며 외부 UNSAT proof checker는 사용하지 않았다.

## 표본·선정·통계

P3 A/B 주변 확인은 사건별 새 dataset4개×2^20쌍, family8의 Bonferroni0.01과 정확 이항 log-p·pointwise Wilson99를 사용한다. 별도 같은 base의 공동 사건은 네 셀을 함께 계산하며 Fisher 조건부 양측 family1이다. 두 family를 합친 FWER를 주장하지 않는다. seed가 같은 재실행은 새 독립 표본이 아니다.

긴 라운드 추가 표본은 구조·중간 조건을 확보한 후보에만 진입한다. 등록된 진입 후보가 0개여서 해당 확인은 not_run이다. timeout이나 임의 표본으로 대체하지 않았다. 정확 계수의 미분류 질량을 지우거나 표본 빈도를 수학적 질량으로 바꾸지 않는다.

## 실행 예산·checkpoint

실행기는 manifest hash·코어·도구·바이너리·입력·완료 chunk를 묶는다. 동일 identity의 중단 실행에만 `--resume`을 적용하고 변조·중복·호환되지 않는 resume를 거부한다. 새 배치에서 도구 지문이 달라졌으므로 과거 완료 checkpoint를 새로운 실행으로 재개하지 않는다. 저장 결과는 재계산 없이 읽고 재생할 수 있다.

등록된 구조 full은14400초·4GiB·최대2worker다. 각 task의 예산은 불변 manifest에 있다. 동일 24질의 모델 비교는 자식당15초, 별도32질의는60초였다. Linux 자식의1536MiB 주소 공간 제한과50ms 전체 RSS 관측은 서로 다른 지표다. unknown·외부 deadline·내부 timer timeout을 구별한다.

고정 라운드 성능 등록은 후보 하나,9ABBA pilot와 별도9ABBA 확인,8전체API 조건이다. 동일 block index를 묶어 seed 고정20000회 paired bootstrap99를 계산한다. 확인 기하평균 하한≥1.10·모든 pointwise 하한≥0.97·object text≤2배·정확성 검증이 채택 조건이었다. 확인을 본 뒤 기준을 완화하거나 반복하지 않았다. 세부는 [성능](performance_ko.md)에 있다.

## 증거와 재생

관측/정확 계산/보증 경계/조건부 solver/미해결/미실행 등급과 프로세스 실행 상태는 독립 필드다. 결과 원문·manifest·SMT·witness·benchmark raw를 보존한다. `research/evidence`는 archive와 구조/모드/통계/성능 자료를 재생하며 `common/layout.py`는 원본 경로와 현재 위치를 연결한다. [검증](validation_ko.md)에 현재 명령을 둔다.
