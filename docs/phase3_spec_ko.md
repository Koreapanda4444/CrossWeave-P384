# CrossWeave-P384 3차 연구 명세서와 커밋 계획

문서 개정: 1.0 / 작성일: 2026-12-04 (KST)  
대상: https://github.com/Koreapanda4444/CrossWeave-P384 / 브랜치: `main`  
기준: `b6cd6826ca6ac03bb0b5f14c3a1937ee0573defa`  
계획: **69–100, 총 32단계**  
연구 범위: P3 정확 분석, 구조 기반 다중 라운드 분석, AEAD 모드의 조건부 보안 근거, 호환 성능 개선 및 최종 기술 평가

이 문서는 실행 전 연구 명세다. 아래 신규 도구, 증명, 성능 개선 및 실험 결과를 이미 얻은 것으로 간주하지 않는다. 계획 완료는 목표한 유한 연구의 수행과 결과 보존을 뜻하며, 전체 라운드 안전성이나 실사용 적합성을 미리 보장하지 않는다.

## 1. 실행 원칙

이 파일 하나를 Codex/Work에 전달하여 기존 저장소에서 실행할 수 있도록 구성한다. `docs/spec_ko.md`는 규범 알고리즘의 원본이고, 이 문서는 `docs/phase3_spec_ko.md`에 보관한다. 기존 76개 Git 커밋과 1–68번 연구 이력을 유지한다. 69번은 논리적인 다음 계획 번호이며 69번째 실제 커밋이라는 의미가 아니다. 32개 계획 변경이 각각 한 커밋으로 끝나면 실제 총 커밋은 108개가 된다. 필요한 별도 수정 커밋은 이 수에 추가된다.

1. 시작 시 `origin/main` 및 실제 HEAD를 확인하고, 기존 사용자 변경사항을 보존한다. HEAD가 기준보다 앞서면 변경 내용을 검토하고 새 기준을 기록한다. 강제 reset, rebase, squash, force push 금지.
2. 사용자가 지정한 다음 미완료 번호부터 해당 번호까지 작업한다. 각 단계는 구현, 실제 검증, 관련 결과 기록, 커밋, 허용된 푸시 순이다. 실행 요청의 범위 안에서는 매 단계 사용자 확인을 요구하지 않는다. 권한이나 환경 오류는 별도 보고하고 가능한 로컬 작업을 보존한다.
3. 기존 연구 결과를 덮어쓰거나 통계적으로 불리한 원시 결과를 없애지 않는다. 2차 full 실행의 도구 지문과 현재 정비 HEAD는 다르므로 과거 checkpoint는 원래 도구에서만 재개한다.
4. 규범 수식, RC/IV, 라운드 수, 키/nonce/tag, rate/capacity, 패딩·도메인·키 주입 및 공개 API 계약을 임의 변경하지 않는다. 설계상 결함이 확인되면 기존 규격의 증거를 보존하고 수정 필요성과 영향을 보고한다. 설계 변경은 별도 사용자 결정이다.
5. 기존 구현과 설치 기능을 유지한다. GUI, 서버, 제품용 프레임워크, 새 암호 모드, streaming API, 언어 바인딩, 배포 자동화, 논문 투고, 상용 인증은 범위에 포함하지 않는다. 새 공개 라이선스나 릴리스를 임의 발행하지 않는다.
6. 연구 도구는 프로젝트의 공개된 자체 알고리즘 및 로컬 모델에 한정한다. 실제 외부 시스템이나 제3자의 비밀 데이터는 대상으로 삼지 않는다.
7. 신규 도구가 작동한다는 사실과 연구 질문이 해결됐다는 사실을 구분한다. timeout, unknown, not_run, 환경 실패, 부분 완료는 각각 따로 기록한다. 가짜 성공 로그, 빈 실행기, 결과에 맞춘 기준 변경, 커밋 수를 위한 빈 커밋을 금지한다.

## 2. 2차 종료 기준선과 3차 연구 질문

### 2.1 실제 저장소 기준

| 항목 | 확인된 기록 |
| --- | --- |
| 1차 종료 | `827f068d9854af0bffabc0e515dd632d35449d0b` |
| 2차 통합 full 실행 소스 | `02079573ebcb8e803424b8f90ebdacdfb1befdec` |
| 2차 종료 | `c169ca5ce5260137916f04a8d0d0c9385b7d6be7` |
| 최종 정비 시작 기준 | `b6cd6826ca6ac03bb0b5f14c3a1937ee0573defa` |
| 마지막 커밋 | `docs: consolidate completed research and bilingual package usage` |
| 실제 이력 | 76개 커밋, 논리 계획 1–68 완료, 정비 2개 추가 |
| 생산 코어 지문 | `e0fd759a7c534df06ba42517f04be9a3c67bbaa5ff2e4eb177b17a94734e639d` |
| 정비 후 기록 | 전체 Release 37/37, ASan/UBSan 37/37, 공개 CMake 설치/export·독립 소비자 확인 |
| 최신 원격 CI | 6개 자동 작업 성공, 수동 full campaign은 skipped |
| 독립 대조 | 순열 13,472건, AEAD 400건, 보관 witness 9건 재생 |
| 2차 유한 실행 | 9개 구성 완료, 1,083.725초, 관측 peak RSS 2,344,398,848B |
| P2 | E383 → bit1 정확 반전 확률 279168614401/562949953421312 |
| P3 | E186 → bit299, E187 → bit300 편향이 독립 확인 표본에서 반복됨 |
| 차분·선형·회전 | 차분 44,941,312쌍, 선형 21,012,480상태, 회전 5,406,720쌍 |
| 일반 SMT | 4Δ × 7라운드 × 4 HW 상한, 112개 모두 timeout; 별도 기존 입력 재생으로 3조건 존재 확인, 나머지 109조건 미해결 |
| AEAD | feedback 합류 iff 및 P16=Q∘P12 확인. 기본 게임에서 실행 가능한 공격 가설 0개로 실제 공격 실험 not_run |
| scalar 후보 | 정확성 통과. 기하평균 1.067009배, 99% 구간 [1.019138, 1.105638]; 사전 하한 1.05 미충족으로 기각 |

근거: `docs/phase2_handoff_ko.md`, `docs/phase2_decision_ko.md`, `docs/phase2_campaigns_ko.md`, `docs/phase2_aead_ko.md`, `docs/phase2_implementation_ko.md`, `research/results/phase2/`. 최신 Actions: https://github.com/Koreapanda4444/CrossWeave-P384/actions/runs/47147640164 . 위 수치는 저장소 기록이며 70번에서 새 기준선으로 검증한다. 로컬 LSan은 과거 ptrace 제한으로 제외했으므로 로컬 누수 검증과 원격 default LSan을 구분한다.

2차 보고의 판단은 연구 기록 보존이었다. 이번 3차의 목적은 이를 단순 부정하거나 이미 완료한 결과를 반복하는 것이 아니라, 아직 구체적으로 해결 가능한 핵심 질문을 새로운 방법으로 조사하여 판단의 근거를 강화하는 것이다.

### 2.2 우선순위

| 우선순위 | 핵심 질문 | 원하는 새로운 성과 |
| --- | --- | --- |
| 1 | P3의 두 강한 편향은 같은 구조에서 발생하는가? | 실제 64bit 공유 carry/경로의 정확한 관계, 정수 확률 또는 검증된 상·하한 |
| 2 | 긴 라운드의 저중량 차분과 제약 분석이 왜 막혔는가? | 실제 순열을 보존하는 새 모델, 분해·증분 탐색, 동등 조건 비교, 재생 가능한 결론 |
| 3 | P12/P16을 뒷받침할 정량적 근거는 어디까지 확보 가능한가? | 범위가 명시된 최대 차분/특정 hull/투영 상관 등의 경계 또는 분석 불가의 객관적 기록 |
| 4 | 실제 AEAD의 모드에 보안 경계를 부여할 수 있는가? | 상관된 순열의 명시적 모델, 프레이밍·전이 보조정리, 조건부 privacy/authenticity 경계 또는 명확한 실패 원인 |
| 5 | 호환성을 유지한 순열 최적화가 실질적 개선을 주는가? | 실제 병목 기반의 새로운 후보와 동일 호스트 확인 실측, 채택 또는 기각 |

P2의 정확식 재유도, 동일 406개 차분 탐색 반복, 동일 112개 SMT 질의의 단순 시간 연장, 이미 기각된 LE64 블록 경로 및 schedule table 후보의 단순 재시험을 신규 성과로 인정하지 않는다. 필요한 소규모 회귀는 예외다.

## 3. 고정 알고리즘과 공개 계약

기존 `docs/spec_ko.md` 및 `include/crossweave.h`가 최우선이다. 아래는 새 분석기의 공통 전제다.

- 상태는 6개 LE64 lane, 전역 bit b는 byte b//8의 LSB-first bit b%8이다. 연구 표기 E_b는 해당 전역 단일 bit XOR 차분이다.
- `f(a,b,r,i)=ROL64(a,alpha) XOR ROL64(b,beta) XOR (a AND ROL64(b,11)) XOR ((a+b) mod 2^64)`, `alpha=(7i+3r)%63+1`, `beta=(13i+5r)%63+1`.
- 순차 lane 갱신 `(0,2,4,1,3,5)`, 각 갱신의 원래 입력을 보존한다. 공개 RC는 lane0/3에 XOR, 이후 `PERM=(2,5,1,4,0,3)` 및 `ROT=(1,7,19,31,43,57)`로 재배열·회전한다.
- P12는 r0..11, P16은 r0..15. Q는 실제 r12..15의 합성이다. 구간의 r을 0으로 다시 시작하거나 RC를 제거한 모델을 원본으로 부르지 않는다.
- AEAD: 128bit key/nonce/tag, 128bit rate, 256bit capacity. 초기 `P16(N||K||IV)` 후 `S[16:32]^=K`. AD full/tail 0x11/0x12, message full/tail 0x21/0x22, final 0x31은 byte47에 XOR한다. tail에는 실제 잔여 바이트 및 0x80 패딩이 적용되며 빈 tail도 실행된다. message rate는 ciphertext를 저장한다. final에서 capacity 키 주입, P16, `tag=rate XOR K`.
- AD/메시지 각 16MiB 상한, 정확한 in-place 허용, 부분 겹침 거부, 오류 우선순위·출력 원자성·태그 검증 전 외부 평문 미공개·소거를 보존한다. 기존 공개 함수 4개와 설치 export `CrossWeaveP384::crossweave`를 유지한다.

기존 `tests/reference.py`와 `research/phase2/model.py`는 검증 대조군이다. 새로운 모델의 정확성을 기존 C만 호출하여 증명했다고 주장하지 않는다.

## 4. 기술 구성과 산출물

C11/CMake 3.20+/OpenSSL 3.x, Python 3.11+를 유지한다. 정확 분석은 기존 Z3 BV64와 별도로 bit-level Boolean/XOR 표현을 추가한다. SAT·정확/근사 계수 backend는 실제 지원 API와 라이선스를 확인한 뒤 검증된 버전으로 고정한다. 기존 Phase 2 요구사항을 덮어쓰지 않는다. 새로운 도구는 `CRYPTO_BUILD_PHASE3_RESEARCH`의 명시적 opt-in에서만 필요하며 일반 빌드·설치에는 Python이나 솔버가 필요하지 않다.

| 위치 | 산출물 |
| --- | --- |
| `research/phase3/` | DAG/의존성, 정확 계수, 제약 모델, 제한된 분해 탐색, 모델 모드, 통합 실행기 |
| `research/phase3/manifests/` | 사전 동결한 질문, 표본, solver 옵션, 예산 및 성능 기준 |
| `research/results/phase3/` | 선정한 결과 JSON, 최소 witness, 증명/검증 파일, manifest 및 digest |
| `docs/phase3_spec_ko.md` | 이번 명세 및 논리 계획 |
| `docs/phase3_structure_ko.md` | P3 및 구조적 분석 결과 |
| `docs/phase3_bounds_ko.md` | 다중 라운드 분석, 경계의 의미와 범위 |
| `docs/phase3_aead_ko.md` | 보안 게임, 모드 정리/조건부 경계, 결과 |
| `docs/phase3_performance_ko.md` | 최적화 및 호환성 검증, 실제 성능 |
| `docs/phase3_handoff_ko.md` | 계획↔SHA 및 최종 증거 인계 |

위 목록은 역할 기준이며 실제 코드가 필요한 파일만 생성한다. 기존 phase2 인계 기록은 역사적 자료로 보존한다. 새로운 tool 별도 README, 제품 구조 변경, 범용 연구 프레임워크화는 필요 없다. 대용량 원시 로그·빌드·환경별 임시 CNF·체크포인트는 build 아래에 둔다. 최종 README 두 개는 완료된 사실과 실행법만 간단히 갱신하며, 향후 로드맵·미완성 과제 나열·개발 일지를 붙이지 않는다. 연구 결과의 불확실성과 증명 범위는 해당 연구 문서에 필수로 남긴다.

## 5. 공통 증거 및 실행 규약

### 5.1 결과 종류

각 결과는 `exact_identity`, `exact_count`, `certified_interval`, `pac_estimate`, `sample_observation`, `sat_witness`, `unsat_within_scope`, `heuristic_candidate`, `conditional_theorem`, `timeout`, `unknown`, `not_run`, `environment_error` 중 의미에 맞게 기록한다. 이는 solver 실행 결과 및 campaign 실행 상태와 별개다. 예를 들어 30개 질의 모두 timeout이면 캠페인 실행은 완료됐을 수 있으나 해결된 질문은 0개다.

SAT witness는 실제 두 입력, 정확 차분, round start/count, 중간 및 최종 출력, 조건 확인을 포함하고 C/Python 독립 재생을 요구한다. UNSAT는 명시된 수식에 대한 판정이다. 독립 검증 가능한 proof/certificate를 요구하는 최종 정리에는 그것이 실제 검증되었는지 명시한다. 단일 solver의 UNSAT를 기계 검증된 정리라고 부르지 않는다. 모델 불일치가 나타나면 그 모델의 결과를 보류하고 영향을 받은 실험만 수정 후 재검증한다.

### 5.2 고정 입력·통계·지문

신규 표본은 기존 도메인과 분리하여 다음으로 정의한다.

```text
seed = 0x4357504833303236
prefix = ASCII("CrossWeave/phase3/") || ASCII(case_id) || 0x00
         || LE64(seed) || LE32(round_start) || LE32(round_count)
         || LE32(dataset_id) || LE64(chunk_index)
stream = SHAKE256(prefix, 48 * n_chunk)
state[j] = stream[48*j : 48*j+48]
```

`case_id`는 ASCII, NUL 없음, 고정된 manifest의 고유 식별자다. chunk size 4096, 마지막 chunk는 나머지 상태 수다. 48바이트 LE 상태를 단위로 사용한다. 모델별 키/nonce 등 별도 폭 입력은 새로운 case_id와 명시한 직렬화로 생성한다. 키는 시험 데이터에만 사용한다. 동일 case_id/seed/chunk를 재실행한 결과는 재현이지 새 독립 증거가 아니다.

고정 가설·탐색·확인용 도메인은 분리한다. 확인 후보, round, mask, 표본 수, 검정군은 결과를 보기 전에 동결한다. 차분의 귀무가설 p=1/2에 대한 정확 이항검정·안정적 log-p와 pointwise Wilson99를 사용하며, 가족별 Bonferroni FWER 0.01을 적용한다. 여러 군의 합을 전체 FWER 0.01로 부르지 않는다. 단순 편향 검정 외에 정확 확률 후보 비교에는 그 후보 확률을 명시한 검정/구간을 별도 사용한다. 무작위 표본으로 얻은 비유의 결과는 안전성 근거로 일반화하지 않는다.

모든 결과에 시작/종료 Git SHA, 생산 코어·모델·도구·실행 파일의 지문, manifest hash, 명령, 버전, seed, 생성 입력, 실제 완료량, 시작/종료 시간, 중단 이유, 메모리 관측 방법을 기록한다. 파일은 원자적 교체로 저장하고 resume 시 이 항목들의 일치를 요구한다. 과거 결과와 현재 실행의 도구가 다르면 새 출력 경로를 사용한다.

### 5.3 유한 실행 예산

장기 캠페인 1회의 벽시계 상한은 **14,400초(4시간)**, 동시 연구 worker 최대 2개, 대상 메모리는 합산 8GiB 이내다. 이는 개발 전체 소요시간이 아니며 연구가 그 시간 안에 성공한다는 보장도 아니다. 8GiB를 감당할 수 없는 환경에서는 시작 전에 하향 조정하여 새 manifest를 남긴다. OS 지원 범위에서 프로세스/자식 제한을 적용하고, RSS 관측과 강제 상한을 구별한다. ASan shadow memory에 주소 공간 제한을 무비판적으로 적용하지 않는다.

| 묶음 | 상한(초) |
| --- | ---: |
| 기준 회귀 및 도구 검증 | 600 |
| P3 정확 계수·조건 분석 | 2400 |
| 구조/분해 제약 및 경계 탐색 | 3600 |
| 제한된 추가 통계 확인 | 1800 |
| AEAD 모드·축소 검증 | 1800 |
| 성능 후보 측정 및 확인 | 1800 |
| 통합 재생 및 기록 검증 | 1200 |
| 실행 overhead·정리 여유 | 1200 |
| 합계 | 14400 |

모든 solver 질의에 모델 생성부터 witness 재생까지 외부 timeout을 적용한다. 예산 종료 후 새 질의 dispatch 금지. 실행 수를 맞추기 위한 추가 무한 반복 금지. 미완료 구간은 계획 수와 처리 수를 기록한다. 이미 얻은 음성·부분 결과도 삭제하지 않는다. 성능 측정은 다른 연구 worker가 종료되고 동일 호스트 조건을 확인한 뒤 실행한다.

## 6. P3 정확 구조 분석 (72–77)

### 6.1 고정 사건과 목표

균등한 전체 384bit 상태 X에 대해

```text
F_b,j(X) = bit_j(P3(X) XOR P3(X XOR E_b))
A = F_186,299(X)
B = F_187,300(X)
```

2차의 두 편향은 P3의 서로 다른 입력/출력 쌍이다. 각각의 확률뿐 아니라 같은 X에서의 결합 분포 `Pr(A=a,B=b)`를 구분해 다룬다. A와 B를 독립이라고 가정하지 않는다. P2의 정확 값은 새 계수기의 실제 64bit 양성 대조군이다. 두 P3 확률의 정확 유리수나 일치 관계를 미리 가정하지 않는다.

### 6.2 경로 및 계수 방법

- bit-level SSA/DAG를 만들고 원본 X의 각 bit를 공유 변수로 표현한다. XOR는 GF(2), AND는 Boolean, 덧셈은 원래 carry chain을 보존한다. 실제 RC, 순차 갱신, 회전을 포함한다. 원본/차분 궤적의 공유 입력과 동일 중간 node를 유지한다.
- 출력 사건의 backward cone을 계산하고 상수 전파, 동일 node/XOR 상쇄, 불필요한 좌표 제거를 적용한다. dependency graph의 단순 도달 가능성과 정확한 논리 의존성을 구별한다. 축약 식의 동치는 전체 BV 모델과 대조한다. 제한 내 검증에 실패하면 축약 결과를 정확식으로 채택하지 않는다.
- cone의 분리 가능한 부분만 exact carry DP, 변수 제거 또는 BDD로 계산한다. 공유 변수는 한 번만 합산한다. 변수 제거 순서/최대 intermediate width를 기록한다. 독립성이 증명되지 않은 lane·round 사건의 확률 곱셈 금지.
- 대안으로 deterministic Boolean CNF의 원래 384개 X 변수에 대한 projected model count를 사용한다. auxiliary 변수 수를 확률 분모로 사용하지 않는다. 기여하지 않는 자유 X bit는 정확히 2의 거듭제곱으로 보정한다. 분모는 항상 2^384 또는 동치로 증명된 축소 변수 수다.
- exact count가 예산 내 불가능하면 서로 겹치지 않는 입력 부분공간을 분할한다. 각 영역의 크기 및 증명된 참/거짓/미분류 여부를 기록하여 `L <= Pr(F=1) <= U`를 만든다. 미분류 질량을 0으로 보지 않는다. 참/거짓 확인 없이 샘플 비율만으로 certified interval을 만들지 않는다.
- PAC 모델 계수는 검증된 backend를 선택적으로 사용한다. 보장 형태·projection 변수·epsilon/delta를 명시한다. 계획상 P3 두 주변 사건과 결합 네 사건을 사용하면 6개 질의 각각 delta<=0.01/6, epsilon=0.1을 사전 고정한다. 완료 실패 시 추정값을 창작하지 않는다. 이는 exact count도 결정론적 경계도 아니다.

### 6.3 검증과 결과

축소 폭 Boolean 모델·carry 계수는 12개 이하 자유 bit의 실제 완전열거, 별도 local 함수 경계·carry 사례로 검증한다. 축소 폭은 분석기 시험이고 P3 실제 확률로 확대하지 않는다. 실제 64bit의 P0–P3 및 Q 구간을 기존 C/Python/BV와 대조한다. 최소 64개 입력 및 6개 lane 경계 사례를 포함한다. P2 정확 결과에 대해서는 알려진 정수 계수와 새 방법이 일치하거나, 부분 경계가 정확값을 포함해야 한다.

A와 B 각각 4개 새 dataset × 2^20쌍의 확인 표본을 사용한다(총 8,388,608 입력쌍, family 8). 결합 분포가 필요한 경우 새 base 2^20개에 A/B를 함께 평가해 네 셀의 count를 기록한다(2^21 차분 평가, 공동 분포 총 base 2^20). 독립성 검정은 동일 base를 고려한 별도 사전등록 검정으로 한다. 결과를 보고 count 목표나 검정군을 바꾸지 않는다.

정확식이 나오면 수식, 경로, 정수 계수, 두 구현 재생, 독립 검토용 최소 스크립트를 기록한다. 결과가 부분 경계라면 그 폭과 미분류 질량, 제거하지 못한 공유 변수, 모델 크기 및 메모리 상한을 남긴다. 동일 현상이라고 결론내리려면 동치·대칭 또는 조건 대응을 입증해야 한다.

## 7. 구조 기반 다중 라운드 분석 (78–86)

### 7.1 실제 2차 실패를 대조군으로 사용

기존 `multiround-constraints.json`의 112질의는 Δ={E383,E0,E1,E2}, round={2,3,4,6,8,12,16}, 전체 출력 HW bound={8,16,32,64}다. 각 자식 전체 15초의 제한에서 모두 timeout이다. 신규 분석기는 2차 기록을 수정하지 않는다.

새 방법의 성능을 비교하기 위해 같은 4Δ, round={2,4,8}, bound={16,64}의 24조건을 선정한다. 각 조건에서 원래 BV 및 새 모델에 동일한 전체 15초 예산, 동일 호스트, worker 수, 메모리 제한을 적용하여 48회 비교한다. 기존 SAT 존재 3조건 중 해당되는 조건은 보관 witness 재생으로 먼저 검증하지만, search 자체의 해결 수와 알려진 witness 제출을 분리한다. 비교 결과는 model build time, search time, replay time, 변수/제약 수, peak memory, SAT/UNSAT/unknown 수, timeout 수다. 기존에 timeout이었던 문제를 증명된 UNSAT로 바꿀 때는 동일 질문임을 확인한다.

### 7.2 분석기 구조

새 Boolean 모델은 carry와 AND를 정확하게 표현하고 XOR parity를 보존한다. 일반 CNF backend에서도 논리적으로 동치인 Tseitin 제약을 사용한다. 원본과 차분 변수의 relation을 강제하고, 각 round/lane 경계를 명시하여 내부 node와 원래 round index를 추적한다. HW는 384bit XOR 차분의 실제 개수로 계산한다. mask 또는 축소 상태의 HW로 원래 조건을 바꾸지 않는다.

단계별 제약 공유 및 incremental solver를 사용하되, bound를 tightening/loosening할 때 이전 가정이 남지 않도록 한다. `HW<=w`의 단조성을 검사한다. 독립 상태를 매 round 새로 도입하는 relaxation이나 ternary activity model은 후보 탐색에만 사용한다. relaxation이 원래 모든 해를 포함한다는 포함관계를 보였을 경우에만 relaxation의 UNSAT를 원래 질문에 적용한다. over-approximation의 SAT는 실존 증거가 아니다. under-approximation의 UNSAT는 불가능 차분 증거가 아니다.

### 7.3 분해/연결 탐색

round interval을 앞쪽/뒤쪽으로 나눠 동일한 실제 중간 상태 변수 및 차분 변수를 연결한다. 실제 역순열을 사용하며 상수 인덱스를 유지한다. 중간 차분만 같다고 해서 원본 상태쌍도 같다고 간주하지 않는다. 필요한 경우 후보 생성/정확성 확인의 CEGAR 방식으로 처리한다. 근사 후보를 정렬할 heuristic은 실제 공격 확률이나 증명된 하한으로 표시하지 않는다.

정확 local XOR 차분 관계를 얻을 때 `(a,b)`의 공유 구조와 회전된 AND 항·덧셈의 의존성을 함께 보존한다. 작은 폭에서 모든 local 입력을 열거해 모델을 검사하고, 실제 폭의 MSB 96개 관계 및 기존 P2 정리를 회귀로 사용한다. local 입력 분포의 균등성이 전체 조건부 trail에서 유지되는지 증명 없이 가정하지 않는다.

### 7.4 범위가 정해진 경계 캠페인

24조건 비교 후, 별도 24조건(4Δ × round={3,6,12} × HW bound={16,64})을 새 방법으로 각 최대 60초 실행한다. P16은 기존 24조건 비교에 포함되지 않으므로 4Δ × bound={16,64}의 8조건을 각각 최대 60초 실행한다. 순서를 사전 고정하고 전체 3600초 안에서 실행한다. 남은 예산에서 아직 해결되지 않은 위 조건 8개를 사전 정의된 순서로 각 최대 60초 추가 시도할 수 있다. 추가 시도는 첫 실행과 구별한다. 이 계획의 명시 질의 수는 48+24+8=80회, 추가 최대8회다. worker 2개 상한과 전역 시간 상한이 우선한다.

존재하는 차분의 최소 HW를 주장하려면 해당 HW witness와 그보다 작은 모든 범위를 포함하는 UNSAT 또는 증명된 하한이 모두 있어야 한다. 특정 input Δ에 대한 bound를 모든 nonzero Δ에 대한 bound로 발표하지 않는다. 연구 대상 라운드에 대한 최대 차분확률은 가능한 모든 full output difference를 포함하는 별도의 경계가 있을 때만 주장한다. single trail, full differential/hull, projected bit probability를 구분한다.

가능하면 고정된 중간 조건의 사건을 정확 계수하거나, 분리된 부분공간의 질량을 합산해 상한을 제공한다. 정의역 전체를 커버하지 못하면 특정 집합의 경계라고 기록하고, 확률 상계와 탐색 점수를 구분한다. 고정 mask의 선형/차분-선형 상관은 동일 원본 입력의 정확 기대값 또는 통계적 추정으로만 보고한다.

### 7.5 추가 표본은 구조적 가설에만 사용

임의 406개 탐색을 반복하지 않는다. P3 구조 결과, 검증된 중간 조건 및 새 분석기가 산출한 후보로부터 round 4/6/8/12/16 각각 최대 4개의 (Δ, 출력 mask)를 선정한다. 후보 기준은 분석기에 사전 작성하고, 동률이면 round, Δ의 LE 정수, mask의 LE 정수 순으로 정렬한다. 후보가 없는 라운드는 0개이며 채우기용 무작위 후보를 넣지 않는다. 최대 20후보 × 4개 새 dataset × 2^20 = 최대 83,886,080 입력쌍의 독립 확인이다. 확인 family는 실제 사전 동결 셀 수(최대80)다. 작은 p에서 paired difference XOR mask의 정의 및 이항 귀무가설의 성립을 명시한다. P12/P16에 유의 신호가 없다는 이유만으로 보안 비트나 보안 여유를 선언하지 않는다.

## 8. 실제 AEAD 모드의 정량적 근거 (87–93)

### 8.1 보안 게임과 모델의 구분

2차의 고유 nonce 암호화·반복 가능한 검증 nonce 규칙을 유지한다. 동일 길이 LR challenge, 정확한 기존 tuple 복호화 제외, 새 유효 tuple 인증 게임, 실패 평문 미공개를 유지한다. 단일 숨은 균등128bit K를 기본으로 하고 다중 사용자는 독립 균등키를 별도 가정한다. qE, qV, qP(공개 순열/역순열 질의), sigma(실제 내부 순열 호출 수), u(사용자 수)를 구분한다. 실제 구현에서는 공개 알고리즘 계산 가능성을 별도로 비용화한다.

| 모델 | 정의 | 결론 적용 범위 |
| --- | --- | --- |
| R | 원래 고정 P12/P16 | 실제 CrossWeave, 독립 랜덤 순열 가정 없음 |
| I-Q | P를 균등 랜덤 384bit 순열로 샘플링, Q는 원래 공개 고정 4라운드 전단사, P12=P, P16=Q∘P | 원래 공유 prefix 관계를 유지한 이상화 모드 |
| I-PQ | P와 Q를 독립적인 균등 랜덤 순열로 샘플링, P16=Q∘P | 별도 강한 이상화, R 및 I-Q와 동일하다고 가정 금지 |

I-Q에서 P16과 P12는 독립이 아니며 P16 질의는 P에 대한 접근과 공개 Q 계산으로 대응한다. P16 inverse의 P inverse/Q inverse 순서를 정확히 구현한다. I-PQ도 P와 P16에 독립 oracle을 주는 방식과 실제 시뮬레이션 관계를 명시하지 않고 같은 모델이라고 간주하지 않는다. 실제 고정 Q에 대한 보조조건을 사용하는 경우 그것을 확인 또는 미증명 가정으로 표기한다.

중요: 공개된 고정 순열의 전체 함수 oracle을 균등 랜덤 순열 oracle로 바꾸는 것을 근거 없이 현실적인 PRP 가정으로 선언하지 않는다. 원본 공개 P를 직접 평가해 비교할 수 있으므로 무제한 공개 oracle의 일반적 PRP 환원은 성립하지 않는다. R의 결론은 실제 구조 또는 타당한 별도 구조 가정에 의존해야 하며, I-Q/I-PQ 결과를 R의 안전 비트로 전환하지 않는다.

### 8.2 전이/프레이밍 정리

기존 feedback 합류 iff와 동일 tail 길이 조건을 정리의 기준으로 한다. AD, message full/tail 및 final의 사건을 (phase, block index, consumed length, actual state map)로 구별한다. byte47 도메인 XOR를 외부에서 보이는 독립 입력처럼 취급하지 않는다. 프레이밍의 고유성이 상태 경로 자체의 비충돌을 자동 보장하지 않는다.

입력 transcript의 injectivity를 가능한 범위에서 수학적으로 증명하고, 실제 상태 전이의 합류 조건을 phase/length가 다른 경우까지 분석한다. 동일 state, 서로 다른 state, 같은 surviving capacity 등의 경우를 분리한다. 상태를 임의 선택한 대조군 반례와 숨은 K의 oracle 이력에서 도달 가능한 반례를 분리한다. domain separation이 단순 XOR 상쇄로 없어질 조건이 있더라도 실제 이력·공격자 제어 조건 없이 위조로 부르지 않는다.

### 8.3 정량적 증명 시도

I-Q를 우선 대상으로 game hopping/lazy sampling의 단일 P table과 inverse consistency를 유지한다. 각 게임이 원본과 동일한 분포를 갖는지, 어느 단계에서 가정이 추가되는지 기술한다. 다음 bad event를 별개로 정의하고 조건부 확률을 계산하거나 계산 불가를 기록한다.

- 숨은 K가 포함된 초기화/최종화 입력과 공개 순열 질의 사이의 적중.
- 내부 순열 입력/출력의 예상치 못한 충돌 및 ciphertext 대입 후 surviving capacity 합류.
- 이미 기록된 transcript에서 새 태그를 만들 때의 조건부 태그 추측 확률.
- 여러 사용자 사이 동일 키, 동일 초기 입력 또는 공유 공개 primitive table의 교차 사건.

증명은 사건에 대한 conditioning history, 아직 공개되지 않은 자유 좌표의 수, 샘플링 비복원 효과, 적응적 선택, 공개 역질의, 유효/실패 검증 질의 처리를 빠뜨리지 않는다. 단순히 256bit capacity라는 이유만으로 birthday 항을 적거나 tag 길이만 보고 위조 확률을 발행하지 않는다. 독립성을 입증하지 못한 사건은 union bound를 사용하되 각 항 자체가 증명된 경우에 한한다.

가능한 결과 형식은 `Adv_priv <= B_priv(qE,qV,qP,sigma,...)`와 `Pr[forge] <= B_auth(...)`다. 모든 항, 적용 범위, 변수 정의 및 상한이 1을 넘는 경우의 처리까지 명시한다. 일부 사건만 해결되면 해당 보조정리와 아직 상계되지 않은 나머지 항을 그대로 기록한다. `unknown` 항을 0으로 넣어 최종 수치 경계를 만드는 것을 금지한다. I-Q에서 필요한 가정이 입증되지 않을 경우 I-PQ 분석은 별도 조건부 결과로 제공하되 I-Q를 해결했다고 주장하지 않는다.

### 8.4 작은 모형과 독립 검토

수학적 증명의 오류를 찾기 위한 축소 toy mode를 별도 구현한다. 예: bit state 6 또는 8, rate/capacity와 key/tag 크기가 합리적인 작은 독립 toy 규격을 명시한다. 실제 384bit의 XOR 도메인·키 주입·프레이밍과 어떤 점이 동형이고 어떤 점이 아닌지 표로 기록한다. toy는 원래 규범이 아니다. P/Q의 완전한 전단사 표는 작은 상태에서 실제 순열을 샘플링한다. tractable한 4bit 이하 toy permutation의 전체 순열 나열은 16!처럼 불가능한 경우 수행하지 않는다. 최대 2^18개 상태/키/짧은 transcript 조합의 결정적 검사 또는 최대 128개의 새 toy P/Q 표에서 사전 정의한 제한 이력 검사를 실시한다. 전수 범위를 명시한다.

정리의 분포/조건부 경계에 반례가 나오면 수식이나 가정을 다시 검토하고 최초 실패를 보존한다. toy 회귀가 통과해도 실제 폭 정리의 증명은 별도로 필요하다. 두 번째 독립 검토 절차에서 원래 정의와 bad event 부등식을 다시 읽고, 가능한 각 보조정리의 반례 질의를 별도 모델로 검사한다. 내부 교차 검토를 외부 전문가 검토로 표현하지 않는다.

### 8.5 키 수명과 최종 결론

완전하게 입증된 이상화 모드 경계가 있다면 그 모델에 한해 qE/qV/qP/sigma/u를 대입한 예시 계산표를 만든다. 목표 이득 2^-32, 2^-48, 2^-64에 대한 허용량은 증명된 수식의 역산으로만 구한다. 정수 연산/고정밀 로그로 경계 검사하고, 16MiB 입력 제한을 키당 안전 데이터량과 혼동하지 않는다. R에 대한 적용 근거가 없으면 실제 운영 한도는 발행하지 않는다.

기존 H1/H2/H3 및 새 P3 구조를 제어/관찰/비용 관점에서 다시 검토한다. 실제 게임과 연결할 수 있는 자체 알고리즘의 가설만 시험한다. 실행 가능한 조건이 없으면 not_run과 정확한 장벽을 남긴다. 알려진 키로 구성한 자유 상태·중간 상태 접근·관련키·nonce 중복·축소 라운드 결과는 기본 게임의 성공으로 세지 않는다. 기본 게임의 정량적 결과가 확인되면 원래 소스/명세/재현 입력 및 영향 범위를 보존하고 자동 규격 변경은 하지 않는다.

## 9. 성능 개선 및 구현 안전성 (94–97)

2차 profiling에서는 순열 포함 구간이 지배적이었다. 단순 공개 rotation schedule table은 통계적 기준 미충족으로 기각됐다. 3차에서는 다음 두 종류 중 실제 생성 코드와 병목으로 설명 가능한 최대 2개 후보만 만든다.

- 후보 A: 고정 P12/P16을 위한 컴파일 시점 상수 기반 round 특수화와 순차 lane register 유지. 런타임 modulo 계산과 인덱스 간접 접근을 줄일 수 있는지 확인한다. 공개 r/i별 rotate가 즉시 상수로 컴파일되는지 실제 생성 코드로 대조한다. 생성 코드가 필요하면 결정적인 작은 generator와 결과 일치 검사를 제공한다.
- 후보 B: 순열 word↔byte 및 round 임시 state 이동/정리의 비용을 측정한 뒤, 규범과 소거 계약을 그대로 만족하는 다른 register/state 표현을 평가한다. round마다 배열을 반드시 유지해야 한다는 가정을 하지 않되 정리/소거를 제거해서 속도를 얻지 않는다. 같은 방향의 후보가 A에 이미 포함되면 B를 강제로 만들지 않는다.

하드웨어별 SIMD나 어셈블리 backend 도입은 이번 범위의 필수 작업이 아니다. 기본 후보는 portable C11이며 플랫폼별 컴파일 실패를 숨기지 않는다. 비밀값을 table index나 분기에 사용하지 않는다. 기존에 기각한 LE64 full-block 또는 단순 table 경로를 그대로 다시 제출하지 않는다.

후보는 공개 API에 노출하지 않고 별도 opt-in research target으로 먼저 평가한다. 채택 전에 전체 기준 Release/sanitizer, 기존 KAT와 13,472/400 독립 대조, 기존 private round/역순열 trace, 모든 저장 witness, 오류 원자성·최대 입력·설치 consumer를 다시 통과해야 한다. 후보 생성 코드의 비밀 의존 분기/주소 및 소거를 GCC/Clang의 실제 지원 플랫폼에서 다시 확인한다. 후보가 생성 코드/계측을 바꾸면 2차 부채널 검토를 그대로 가져오지 않는다. 지원되는 환경에서 2차와 같은 fixed-vs-random timing 절차를 새로 실행하며 유의하지 않은 결과를 constant-time 증명으로 쓰지 않는다.

### 9.1 측정 설계 및 채택 기준

- 동일 호스트, release 컴파일러/플래그, OpenSSL, CPU affinity 가능 여부, CPU 부하와 clock, warmup, 반복 횟수, fresh nonce 및 checksum을 기록한다.
- P12/P16 단독 지연, AD32B 메시지 16/1024/16384/1048576B의 암호화/정상 복호화 8조건, 인증 실패, 메모리 및 객체 text 크기를 실제 측정한다. AES-GCM/ChaCha20-Poly1305의 같은 전체 API 비교는 최종 후보가 채택된 경우 새 동일 호스트에서 측정하고, 기각 시 기존 baseline과 새 호스트 기준을 구분한다.
- 후보 하나당 9 ABBA block의 pilot/validation과 별도 9 ABBA block의 확인 측정을 최대 예산 내 실시한다. pilot은 채택에 사용하지 않는다. 후보 구성과 지표, 평가 순서 및 기준은 확인 실행 전에 동결한다. 전체 1800초 중 후보별 최대 900초로 제한한다. 후보가 두 개이면 확인에 대한 family-wise 0.01을 보존하도록 각 후보 99.5% paired bootstrap 구간(단일 후보이면 99%)을 사용한다. 동일 block index를 8조건 전체에 함께 재표집하고 seed/20,000회 횟수를 사전 등록한다. bootstrap 구간은 방법에 따른 추정 불확실성이며 엄밀한 성능 보장이 아니다.
- 새 채택 기준(측정 전 확정): 8조건 throughput ratio 기하평균의 확인 구간 하한 >=1.10, 모든 조건의 확인 하한 >=0.97, 객체 text 크기 비율 <=2.0, 기존 API·안전성 검증 전부 통과. 연구 도구 외의 Python/solver 의존성 추가 금지. 개별 조건의 구간은 동시 신뢰구간이라고 주장하지 않는다.
- 두 후보 모두 조건 충족 시 사전에 정한 높은 기하평균 하한, 작은 text 크기, 낮은 복잡도 순으로 하나만 선택한다. 후보를 병합하여 검증하지 않은 결과를 출시하지 않는다. 조건을 충족하지 못하면 기존 코어 유지. 환경 오류가 아닌 낮은 성능을 이유로 기준 완화나 반복 재측정 금지.

채택은 성능 개선일 뿐 암호 설계 변경이나 안전성 향상이 아니다. 변경된 코어의 새 지문을 생성하고 원래 코어와 bit compatibility를 기록한다. 기존 연구의 원본 지문·원시 결과는 그대로 보존하고 새 구현의 재생 결과는 별도 기록한다.

## 10. 확정 커밋 계획 (69–100)

각 행은 논리 번호, 실제 제목, 작업과 검증 완료 기준이다. 번호·Phase 3·Commit n을 실제 커밋 제목에 붙이지 않는다. 과거 제목 관례인 `feat:`, `fix:`, `test:`, `docs:`를 유지하고, 실제 빌드 구성 변경에는 `build:`도 허용한다. 연구 결과가 불확실해도 실제 분석을 수행하고 그 상태를 보존한 커밋은 유효하다. 성공을 미리 제목에 가정하지 않는다.

### A. 기준선과 실행 기반 — 69–71

| 번호 | 실제 커밋 제목 | 작업 및 검증 |
| ---: | --- | --- |
| 69 | `docs: define third-phase research scope and execution plan` | 최신 HEAD·기존 76개 이력·규범/코어/벡터/설치 구성 및 기존 결과 지문 확인. 이 명세와 계획 연속성 기록, 기존 이력 보존. |
| 70 | `test: reproduce the completed research baseline` | 전체 Release/ASan-UBSan, 독립 대조, 보관 witness 9개, 설치 consumer와 Python 없는 library-only 검사. 실제 로컬/원격 범위 및 환경 실패 구분. |
| 71 | `feat: add bounded structural research execution` | opt-in Phase3 CMake target, manifest/지문/원자 checkpoint/시간·메모리 제한/실행 로그. 중단·재개, manifest 불일치, budget0, solver child timeout을 회귀로 검증. |

### B. P3의 정확한 원인 — 72–77

| 번호 | 실제 커밋 제목 | 작업 및 검증 |
| ---: | --- | --- |
| 72 | `feat: represent shared bit-level permutation dependencies` | 실제 64bit SSA/Boolean DAG 및 역방향 cone, 원본/짝의 공유 입력. P0–P3 및 Q의 C/Python/BV 비교와 순차 갱신·RC 음성 대조. |
| 73 | `test: validate exact carry and projected counting models` | carry DP/변수 제거, exact 및 projection count adapter, 축소 완전열거와 P2 기존 정확식 대조. 자유 변수 분모·auxiliary 변수 중복 검사. |
| 74 | `feat: derive reduced expressions for the two p3 projections` | E186→299 및 E187→300의 실제 cone·축약·동치 검증, 공유 변수와 carry 의존성 기록. 실패한 축약은 폐기하고 원래 모델 보존. |
| 75 | `test: evaluate exact and bounded p3 event counts` | A/B 주변·결합 계수, exact 또는 유효 상·하한, 필요한 경우 PAC 별도 기록. 조건 분할의 겹침/커버리지 및 count 총량을 확인. |
| 76 | `test: confirm p3 events on new paired-state samples` | 8,388,608 입력쌍 계획과 공동 base 2^20, 고정 family 및 독립 도메인 검증. 정확 후보/부분 경계와 표본을 구분해 비교. |
| 77 | `docs: report the mechanism and limits of p3 differentials` | 두 사건의 정확 관계/차이, 검증된 확률 또는 부분 경계, 공유 의존성, 실패한 계수/검증 기록. 분석기 재실행과 최소 증거 연결. |

### C. 다중 라운드 구조 분석 — 78–86

| 번호 | 실제 커밋 제목 | 작업 및 검증 |
| ---: | --- | --- |
| 78 | `feat: encode exact local xor differential constraints` | 실제 회전·AND·carry·공유 입력을 보존한 관계 모델. 축소 완전열거, MSB 96관계·P2 양성 회귀, 독립성 가정 음성 대조. |
| 79 | `feat: add incremental boolean permutation constraints` | 실제 paired-state Boolean/CNF 및 384bit HW 제약, 가정 기반 증분 질의. 동일 BV 조건·알려진 SAT/UNSAT·단조성·witness 재생 대조. |
| 80 | `feat: connect forward and inverse round constraints` | 정확 구간 합성, 중간 state 연결, relaxation과 정확 검증 분리. round index 및 RC가 다른 음성 대조, 잘못된 중간 연결 거부. |
| 81 | `test: compare structural constraints with the prior solver` | 동일 24질문×2방식, 동일 15초 조건 비교. 생성/검색/재생 시간·메모리·해결량, 기존 timeout 보존. |
| 82 | `feat: evaluate bounded low-weight differential conditions` | 24개 3/6/12라운드 및 8개 P16 조건의 제한 실행. 각 최대60초, witness 재생, 실제 scope·timeout 기록. |
| 83 | `test: verify scoped probability and weight bounds` | 해 존재·최소 HW·확률 경계의 차이를 검증. 가능한 조건의 정확 계수/부분공간 경계 및 독립 검증 결과 저장. 전역 보장 없는 부분은 명시. |
| 84 | `feat: select structurally motivated projection candidates` | 구조 기반 4/6/8/12/16라운드 후보 선정 규칙과 manifest 동결. 최대20개, 구조 근거 없는 후보는 추가하지 않음. |
| 85 | `test: evaluate selected longer-round projections` | 최대83,886,080 새 입력쌍 확인, 실제 family/완료량/seed/통계 기록. 후보0이면 명시적 not_run. |
| 86 | `docs: assess the available permutation security bounds` | 전체 라운드와 분석 범위, hull·trail·projection 분류, 새 solver의 개선/실패, P12/P16에 대해 실제 주장 가능한 경계만 작성. |

### D. AEAD 모드 및 조건부 보안 — 87–93

| 번호 | 실제 커밋 제목 | 작업 및 검증 |
| ---: | --- | --- |
| 87 | `docs: specify correlated-permutation aead security games` | R/I-Q/I-PQ의 분포·공개 질의·역질의·LR/INT 게임, nonce·검증·다중 사용자 정의 동결. 공개 고정 순열의 이상화 한계를 명확히 구분. |
| 88 | `feat: implement consistent ideal-mode experiment models` | 단일 P table 및 역관계, Q 고정/랜덤 분리, 짧은 toy 모형. round prefix 관계·LR challenge·중복 nonce·replay 경계 검증. |
| 89 | `test: formalize framing and state-transition conditions` | 프레이밍 injectivity와 phase/length 전이 합류의 보조정리 또는 반례. 전체 상태 전이와 도달 가능성의 구별, 독립 모델 검사. |
| 90 | `docs: derive conditional privacy and authenticity bounds` | I-Q 우선 game hopping, bad event·조건부 분포·적응적 질의·공개 inverse의 항별 증명 시도. 입증되지 않은 항은 미해결로 남김. |
| 91 | `test: validate mode lemmas on bounded independent models` | toy 최대 범위의 완전/유한 검사, 독립 검토 및 오류 반례 보존. 완전 폭의 증명과 toy 관측 구분. |
| 92 | `docs: evaluate usage bounds and multi-user accounting` | 증명된 경계에만 qE/qV/qP/sigma/u 대입 및 목표 이득 역산. R에 적용 불가능한 경우 실제 운용 한도 발행하지 않음. |
| 93 | `docs: assess practical implications for the original aead` | P2/P3·구조 조건의 기본 게임 연결, 도달/관찰/비용 분석 및 실제 실행 여부. R에 관한 정량 근거와 미증명 가정을 분리. |

### E. 의미 보존 성능 연구 — 94–97

| 번호 | 실제 커밋 제목 | 작업 및 검증 |
| ---: | --- | --- |
| 94 | `test: isolate fixed-round permutation implementation costs` | 기존 profiling 재확인, 실제 생성 코드 및 register/state 이동 비용 측정, 새 후보 1–2개의 근거와 사전 기준 동결. |
| 95 | `feat: implement compatible fixed-round scalar candidates` | A 및 필요할 때 B의 격리 구현, 순차 갱신·고정 수식·정리 계약 보존. 실제 코어/참조/기존 KAT·trace·witness 비교. |
| 96 | `test: evaluate scalar correctness and paired performance` | 후보 전체 회귀, ABI/설치, sanitizer, 생성 코드/타이밍, 동일 호스트 pilot·별도 ABBA 확인 및 채택 규칙 판정. |
| 97 | `docs: record the verified implementation performance decision` | 채택 또는 기각, 원시 표본·지문·구간·코드크기 기록. 채택 시 정확한 구현 변경과 재검증을 실제 제목 `feat: adopt the verified fixed-round implementation`으로 기록할 수 있음. |

### F. 통합·최종 판단 — 98–100

| 번호 | 실제 커밋 제목 | 작업 및 검증 |
| ---: | --- | --- |
| 98 | `test: integrate third-phase evidence and reproducibility checks` | opt-in smoke/full/archived-witness, 모든 기존/신규 결정적 회귀, manifest·증거 hash·중단 resume 검증. 새 소스 사본에서 실행. Linux research CI 및 기존 6개 자동 작업 유지. |
| 99 | `docs: assess the cryptographic contribution and evidence` | 1/2차 대비 새 기술적 성과, P3·긴 라운드·AEAD·성능의 근거와 한계, 문헌 비교, 실사용 적합성 판단. 주장별 근거 연결. |
| 100 | `docs: finalize reproducible third-phase research handoff` | 계획 69–100↔SHA, 실행 기록/증거/명령, CI와 마지막 로컬/원격 SHA, 양언어 README의 실제 완료 결과 정리. 새 기능 계획이나 4차 로드맵은 추가하지 않음. |

단계별 완료 시 증거와 보고서를 기록한다. 조건부 작업에서 가설이 성립하지 않아 not_run이면 사유와 조건을 남기며, 불필요한 엔진을 추가하지 않는다. 97번의 채택 여부는 실제 성능에 따라 결정되며 알고리즘 명세 변경은 아니다. 실제 결함 수정은 별도 `fix:` 커밋으로 진행표에 연결한다.

## 11. 빌드와 검증 명령

다음 신규 target은 계획된 이름이며 71–98번에서 실제 구현하기 전에는 존재하지 않는다. 현재 저장소에 실행 가능한 기존 target과 구분한다. 옵션/명령의 세부 구현은 기존 CMake 계약과 맞추고 최종 문서에서 실제 작동 명령으로 교정한다.

```sh
# 생산 라이브러리 및 기존 기본 검증
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON
cmake --build build --config Release --parallel 2
ctest --test-dir build -C Release --output-on-failure

# 2차와 3차의 opt-in 연구 구성 (3차 도구 구현 후)
python -m pip install -r research/phase2/requirements.txt
python -m pip install -r research/phase3/requirements.txt
cmake -S . -B build-phase3 -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_PHASE2_RESEARCH=ON -DCRYPTO_BUILD_PHASE3_RESEARCH=ON -DCRYPTO_BUILD_BENCHMARKS=ON
cmake --build build-phase3 --config Release --parallel 2
ctest --test-dir build-phase3 -C Release --output-on-failure
cmake --build build-phase3 --config Release --target check-differential
cmake --build build-phase3 --config Release --target phase2-smoke
cmake --build build-phase3 --config Release --target phase2-archive-check
cmake --build build-phase3 --config Release --target phase3-smoke
cmake --build build-phase3 --config Release --target phase3-archive-check
python research/phase3/run.py --suite full --build-dir build-phase3 --config Release --manifest research/phase3/manifests/full.json --output build-phase3/phase3-full
# 동일 identity의 중단 실행에 한해 같은 명령에 --resume 추가

# Linux GCC/Clang sanitizer
cmake -S . -B build-sanitize -DCMAKE_BUILD_TYPE=Debug -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_PHASE2_RESEARCH=ON -DCRYPTO_BUILD_PHASE3_RESEARCH=ON -DCRYPTO_ENABLE_SANITIZERS=ON
cmake --build build-sanitize --parallel 2
ctest --test-dir build-sanitize --output-on-failure

# 라이브러리 설치와 외부 소비자
cmake -S . -B build-lib -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF
cmake --build build-lib --config Release
cmake --install build-lib --config Release --prefix /your/prefix
cmake -S examples/consumer -B build-consumer -DCMAKE_PREFIX_PATH=/your/prefix
cmake --build build-consumer --config Release
ctest --test-dir build-consumer -C Release --output-on-failure
```

일반 build에는 solver, 후보, 장기 campaign을 켜지 않는다. CI는 결정적 smoke/회귀 중심으로 하고 통계 유의성, 장기 solver 성공, 성능 결과를 기본 무작위 통과 조건으로 넣지 않는다. 장기 full 실행은 명시적인 실행이며 2차의 manual campaign이 skipped였던 사실처럼 실행 여부를 투명하게 기록한다. 지원하지 않는 플랫폼의 연구 실행을 통과했다고 쓰지 않는다. Linux sanitizer 기본 누수 검사와 로컬 환경의 누수 제한을 구별한다.

## 12. 최종 연구 판정

3차 연구 완료 후에는 다음 다섯 항목을 따로 평가한다.

| 항목 | 충분한 근거의 예 | 인정하지 않는 근거 |
| --- | --- | --- |
| 구조 설명 | 실제 폭의 정확식/계수 또는 검증된 확률 경계 | 반복 표본의 증가만으로 정확 증명 주장 |
| 긴 라운드 | 정확 제약의 해결 및 명시된 범위의 경계 | timeout, 비유의 표본, relaxation의 SAT만으로 안전 주장 |
| AEAD | 실제 전이 보조정리 및 명시 모델의 조건부 경계 | capacity 숫자 대입, 독립 순열 가정 오용 |
| 성능 | 사전 기준을 만족한 호환 구현의 확인 실측 | pilot 최고치·다른 호스트·약화된 암호 비교 |
| 연구 가치 | 기존 결과에서 새로 얻은 검증 가능 명제 또는 방법 | 기능 수·문서 분량·커밋 수 |

목표는 가능한 범위에서 연구 결론을 한층 강하게 만드는 것이다. 모든 질문이 반드시 해결된다고 전제하지 않는다. 실제 기본 게임의 구조적 결함을 찾으면 수정 없이 증거를 보존하고 별도 검토를 권고한다. 기본 게임의 안전성에 대해 근거가 여전히 충분하지 않으면 그대로 실사용 권장 불가로 판단한다. 이상화 모드의 조건부 정리와 실제 고정 순열의 안전성은 끝까지 구별한다. 외부 독립 검토와 문헌상 독창성 조사가 없었다면 없다고 적는다.

최종 인계는 (1) Git, (2) 정확성/설치/CI, (3) P3 및 다중 라운드, (4) AEAD, (5) 성능, (6) 실제 수행량과 연구 판단을 포함한다. 이번 계획을 마친 뒤 자동으로 4차를 설계하거나 앞으로 할 일을 README에 나열하지 않는다. 추가 연구 여부는 최종 근거를 사용자에게 보여 준 뒤 별도 판단한다. 프로젝트를 무한히 확장하거나 안전성 보장이 생길 때까지 반복하는 지시가 아니다.

## 13. 참조 자료와 적용 범위

### 저장소 원본

아래 파일들은 기준 HEAD의 실제 구현/연구 기록이다. 외부 연구 문헌으로 대체하지 않는다.

- [기준 커밋](https://github.com/Koreapanda4444/CrossWeave-P384/commit/b6cd6826ca6ac03bb0b5f14c3a1937ee0573defa)
- [규범 명세](https://github.com/Koreapanda4444/CrossWeave-P384/blob/b6cd6826ca6ac03bb0b5f14c3a1937ee0573defa/docs/spec_ko.md)
- [2차 연구 명세](https://github.com/Koreapanda4444/CrossWeave-P384/blob/b6cd6826ca6ac03bb0b5f14c3a1937ee0573defa/docs/phase2_spec_ko.md)
- [2차 최종 인계](https://github.com/Koreapanda4444/CrossWeave-P384/blob/b6cd6826ca6ac03bb0b5f14c3a1937ee0573defa/docs/phase2_handoff_ko.md)
- [차분·선형 등 캠페인](https://github.com/Koreapanda4444/CrossWeave-P384/blob/b6cd6826ca6ac03bb0b5f14c3a1937ee0573defa/docs/phase2_campaigns_ko.md)
- [AEAD 모드 분석](https://github.com/Koreapanda4444/CrossWeave-P384/blob/b6cd6826ca6ac03bb0b5f14c3a1937ee0573defa/docs/phase2_aead_ko.md)
- [구현 및 성능 연구](https://github.com/Koreapanda4444/CrossWeave-P384/blob/b6cd6826ca6ac03bb0b5f14c3a1937ee0573defa/docs/phase2_implementation_ko.md)

### 방법론 참고

- Lipmaa, Moriai, *Efficient Algorithms for Computing Differential Properties of Addition*, FSE 2001 proceedings (2002), https://doi.org/10.1007/3-540-45473-X_28 . 모듈러 덧셈의 차분 계산 참고. 공유 AND/회전과 다른 덧셈 간의 의존성이 자동으로 해결되는 것은 아니다.
- Xu et al., *Do NOT Misuse the Markov Cipher Assumption — Automatic Search for Differential and Impossible Differential Characteristics in ARX Ciphers*, https://eprint.iacr.org/2022/135 . 라운드 상수와 연산 의존성 및 차분 탐색 가정 검토용.
- *Formally Certified Approximate Model Counting*, https://link.springer.com/chapter/10.1007/978-3-031-65627-9_8 . 확률적 projected model count의 보장과 인증을 구분하기 위한 방법론 참고.
- Bertoni et al., *Duplexing the Sponge: Single-Pass Authenticated Encryption and Other Applications*, https://keccak.team/files/SpongeDuplex.pdf . 2차에 이미 비교한 SpongeWrap 정리의 가정과 실제 전이의 차이 재검토.
- RFC 9771, https://www.rfc-editor.org/rfc/rfc9771.html . AEAD 기본·추가 속성의 정의를 통일하기 위한 정보성 문서. CrossWeave의 인증 또는 표준 문서가 아니다.

위 자료의 서지·공개 초록/설명과 기존 저장소의 인용 범위를 확인하여 명세에 반영했다. 새로운 증명에서 해당 자료의 정리를 실제 적용할 때는 원문과 보조정리의 가정을 직접 읽고, 적용 범위를 기록해야 한다. 새 CrossWeave의 확률식, 보안 상한, 성능 수치가 외부 자료에서 이미 입증된 것처럼 인용하지 않는다.

---

## Codex / Work 실행 요청

```text
첨부한 CrossWeave_Phase3_Spec.md 기준으로 Koreapanda4444/CrossWeave-P384의 3차 연구를 진행해.
기존 main과 1–68번 연구 및 정비 이력을 유지하고 최신 HEAD와 명세의 기준 SHA를 먼저 확인해.
69–100번까지 계획 순서대로 구현, 실제 검증, 연구 실행, 커밋 및 허용된 푸시를 수행해.
이전 명세의 규범 수식과 공개 API 및 기존 연구 증거를 보존하고, 과거 결과를 다시 쓴 것으로 신규 연구를 대체하지 마.
P3의 정확 분석, 새로운 구조적 제약 방법, AEAD의 조건부 보안 근거, 실제 호환 최적화 평가에 집중해.
확률의 정확 계수·통계 추정·존재 증거·증명된 경계·조건부 정리·미해결을 서로 구별해. 예산 초과/환경 실패/not_run을 성공으로 표시하지 마.
매 단계 산출물과 실제 검증을 근거로 지정된 제목으로 커밋해. 저장소 정비나 새 제품 개발로 범위를 넓히지 마.
100번에서 실제 연구 성과와 근거를 최종 인계하고 4차 연구나 향후 로드맵을 자동으로 추가하지 마.
```

전체 실행 대신 `69–77번까지`처럼 끝 번호를 지정할 수 있다. 이 문서 작성은 연구를 실제로 실행하거나 GitHub에 새 커밋을 생성한 것이 아니다.
