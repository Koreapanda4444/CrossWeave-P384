# CrossWeave-P384 2차 연구 최종 인계

37–68의 유한 구현·실행·인계를 완료했다. 전체 라운드 보안 증명·표준화·상용 인증의
완료라는 뜻은 아니다. 최신 판단은 [기여 평가](phase2_decision_ko.md), 상세 수식은
[정확 P2 기록](phase2_research_ko.md), 실행은 [통합 명령](phase2_execution_ko.md)을 따른다.

## 1. 연구 소스와 원격 상태

| 항목 | 소스 |
| --- | --- |
| 1차 마감 | `827f068d9854af0bffabc0e515dd632d35449d0b` |
| 통합 full 실행 | `02079573ebcb8e803424b8f90ebdacdfb1befdec` |
| 2차 연구 마감 | `c169ca5ce5260137916f04a8d0d0c9385b7d6be7` |

기존 main과 이력을 유지했다. 연구 마감 SHA의 [Actions](https://github.com/Koreapanda4444/CrossWeave-P384/actions/runs/47055569943)는 기존 플랫폼·sanitizer·Linux phase2 job 모두 성공했다. 원격 manual full은 실행하지 않았다. 아래 full 시간·계수는 고정 실행 소스의 기록이며 이후 정비 HEAD의 새 측정값이 아니다.

## 2. 정확성과 재현

생산 src·공개 header·기존 vector·규범 spec은 출발42번과 byte 단위로 같다.
코어 지문은 e0fd759a7c534df06ba42517f04be9a3c67bbaa5ff2e4eb177b17a94734e639d다.
최종 Linux GCC Release35/35·ASan/UBSan35/35와 독립 순열13,472·AEAD400 대조를
확인했다. 로컬 LSan은 ptrace 제약으로 제외했고 CI는 default leak 검사를 유지한다.
새 Git 없는 소스 사본에서도 configure/build·35개 CTest·phase2-smoke를 재현했다.
private 연구 도구의 Windows/macOS 실행 전체를 로컬 검증으로 주장하지 않는다.

모델은64bit 실제 값·RC·순차 갱신·구간·역순열을 사용한다. P0..16/r12..15의1,176개
C/Python/Z3 대조, 공유 입력 항등식96개, 축소 carry 완전 열거262,144건, P2 경로4개
UNSAT·carry8조건·희귀2사례가 있다. archive verifier는 정상 witness9개를 원래 질의
조건과 대조하고 C/Python에 재생한다. 음성 control은 deep copy로 분리한다.

## 3. 암호분석 결과와 한계

- 균등 전체 상태의 E383→P2 bit1 반전 확률은 정확히279168614401/562949953421312다.
- 새 확인에서 P3의 E186→bit299·E187→bit300 편향이 반복됐다. 고정 E383→bit1 가설과는 다르다.
- P4 이상 선택 차분 후보·69×69 pool의 선형 후보는 이번 확인에서 유의하지 않았다. 공격 부재 증명은 아니다.
- 실제 RC 회전 관계는 P1/P2에서 확인됐고 P3 이상 선택 후보에서는 확인되지 않았다.
- 720개 cube 중 비영12차 미분은 차수≥12의 존재 증거이며 상한·integral은 아니다.
- 범용 SMT112질의는 모두 timeout이었다. 별도 최종 재생은784쌍의 기존 회귀 입력에서 E0/E1/E2의 P2 출력 HW58/59/57을 C/Python/BV로 확인해 HW≤64의3조건을 만족시켰다. 추가 SMT 검색은0회이며 나머지109조건은 미해결이다.

SAT/만족 배정은 확률이나 효율적인 AEAD 공격을 뜻하지 않는다. P2 E383은 초기 IV
영역이고 P3 입력/관측은 숨은 key/capacity 조건이다. 실제 feedback 합류 iff·공유 prefix는
확인했지만 기본 게임의 새 위조·키 복구·기밀성 공격 witness를 얻지 않았다.
58번은 실행 가능한 공격 가설0개라 장벽 분석 분기로 완료했고, 공격 실행은 not_run이다.
모드 전체 환원·key lifetime/u 경계·commitment/RUP/양자 속성은 미증명이다.

## 4. 실제 수행량과 예산

| 구성 | 예정/완료 | 단위 |
| --- | ---: | --- |
| 고정 차분 | 7,340,032 / 7,340,032 | 입력쌍, family28 |
| 차분 탐색 | 16,629,760 / 16,629,760 | 입력쌍,406Δ×10라운드 |
| 차분 확인 | 20,971,520 / 20,971,520 | 입력쌍, family80 |
| 선형 탐색+확인 | 21,012,480 / 21,012,480 | 입력 상태; 확인 family80 |
| cube | 1,048,320 / 1,048,320 | 순열 평가,720cube |
| 회전 탐색+확인 | 5,406,720 / 5,406,720 | 입력쌍; 확인 family80 |
| 정확 HW 제약 | 112 / 112 | 제한까지 시도; solver timeout112 |
| 최종 만족 배정 재생 | 784 / 784 | 기존 회귀 입력쌍; 만족3조건 |
| 모드 전이/prefix | 1,512 / 1,512 | 결정적 검사; 별도 framing10,404 |

통합 full9개 component는1,083.725초에 완료했고 합산 RSS 관측 최대는2,344,398,848B였다.
최종 재생30초 계획과 함께7,200초 예산 안이다.100ms 목표 RSS 감시는 kernel hard cap이
아니며 표본 사이 overshoot·지원하지 않는 플랫폼 한계가 있다. 실제 time/peak/지문은
full-result.json·component index와 각 개별 결과에 있다. 같은 입력의 재실행 count는
새 독립 표본으로 합산하지 않는다. 검정군28/80/80/80도 전체 FWER0.01로 합치지 않는다.

```sh
python -m pip install -r research/phase2/requirements.txt
cmake -S . -B build-phase2 -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_BENCHMARKS=ON -DCRYPTO_BUILD_PHASE2_RESEARCH=ON
cmake --build build-phase2 --parallel 2
ctest --test-dir build-phase2 --output-on-failure
cmake --build build-phase2 --target phase2-smoke
python research/phase2/run.py --suite full --build-dir build-phase2 --config Release --manifest research/phase2/default_manifest.json --output build-phase2/phase2-full
# 동일 manifest/core/tool/binary의 중단 기록에 한해서 재개:
python research/phase2/run.py --suite full --build-dir build-phase2 --config Release --manifest research/phase2/default_manifest.json --output build-phase2/phase2-full --resume
python research/phase2/close_constraints.py --build-dir build-phase2 --source build-phase2/phase2-full/constraints/result.json --output build-phase2/closing-replay
cmake --build build-phase2 --target phase2-archive-check
```

full 실측은66번 고정 소스, closing은67번, archive verifier는68번 추가다.
각 기록의 tool/core/binary 지문으로 다른 버전의 checkpoint를 섞지 않는다. 시간·환경이
포함된 결과 file hash 일치를 재현 성공 조건으로 쓰지 않고 입력 생성과 정수 count를 비교한다.

## 5. 구현·성능

GCC14.2/Clang22.1.8 생성 코드를 범위를 정해 검토했고,2×2^20 시간 관측에서
사전 진단 신호를 찾지 못했다. 공유 호스트·단일 실행이며 상수시간 증명은 아니다.
profiling의 inclusive timer는 겹치며 byte/word 변환까지 개별 분리한 비율이 아니다.

scalar 후보는 전체34개 Release/ASan-UBSan과 독립 대조를 통과했지만, 새9ABBA block의
기하평균 비율1.0670·99%구간[1.0191,1.1056]은 사전 하한1.05를 만족하지 못해 기각했다.
기존 코어를 유지하고 후보는 기본OFF 연구 target으로 남긴다. 예비 측정을 포함해
386.742초로900초 안이다. OpenSSL의 동일 AD/message 실측은 키/nonce 길이·가속 차이를
기록했다. 미측정 CPU를 추정값으로 채우거나 새 루트 배포 license를 선언하지 않았다.

## 6. 판단

**연구 기록으로 보존**한다. 구체적인 저라운드 구조 설명·재현 가능한 증거와 한계는
얻었지만 상용 암호/제품/범용 framework로 확대할 근거는 얻지 못했다. 외부 독립 검토·문헌상 독창성의 완전 조사·전체 라운드 안전성은 미완료이며 자체
시험 통과로 대신하지 않는다.

## 7. 최종 프로젝트 정비

2026-12-04 정비에서 src·공개 헤더·규범 명세·벡터·연구 코드·원시 결과를 유지했다. 작은 메모리/소거 파일은 실패 주입과 link wrapper 계측의 분리 지점이므로 합치지 않았다. 공개 정적 라이브러리를 외부 프로젝트에서 사용할 수 있도록 최소 install/export, `CrossWeaveP384::crossweave` 패키지와 독립 소비자를 추가했다. 내부 경고 옵션 target은 export하지 않고 OpenSSL Crypto 의존성만 연결했다. 스칼라 후보는 기존대로 기본 OFF 연구 target이다.

Linux GCC 14.2.0 / OpenSSL 3.5.9에서 전체 Release CTest 37/37, ASan·UBSan 37/37과 저장 witness 9개 원래 질의 대조·C/Python 재생을 통과했다. LSan은 실제 ptrace 오류로 실행되지 않아 로컬 계측은 `detect_leaks=0`이며 원격 누수 검사를 대체하지 않는다. 설치물 이동·고정 KAT·인증 실패 출력 보존, 사용자 지정 include 경로의 Python 없는 제품 단독 빌드도 검사했다. 기존 full 관측과 결과 파일은 덮어쓰지 않았다.

CMake 변경은 도구 지문에 포함되므로 과거 checkpoint는 그 당시 소스에서 재개한다. 코어 지문은 그대로이며 기존 실행의 도구·바이너리 지문을 현재 것으로 교체하지 않았다. 영어·한국어 README는 전체 완료 결과와 설치·검증 경로를 같은 수준으로 안내한다.
