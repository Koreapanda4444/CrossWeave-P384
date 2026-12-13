# 3차 연구 최종 인계

2026-12-14 KST. 유한 계획 69–100을 완료했다. P3 구조·동시 사건, 실제 폭 Boolean 제약, 명시 범위의 계수, 상관 순열 모드의 국소 조건부 근거와 호환 구현 개선을 보존한다. 정확 P3 확률·유용한 긴 라운드 전역 경계·원래 AEAD의 완전 안전성은 확보하지 못했다. 실사용을 권장할 근거가 충분하지 않다. 주장별 평가와 문헌 적용 범위는 [기술 평가](phase3_assessment_ko.md)에 있다.

## 1. Git과 계획 대응

대상은 [CrossWeave-P384 main](https://github.com/Koreapanda4444/CrossWeave-P384/tree/main)이다. 시작 기준 `b6cd6826ca6ac03bb0b5f14c3a1937ee0573defa`의 기존76개 이력을 유지했다. 32개 계획 변경과 별도 수정2개를 각각 한 커밋 뒤 즉시 한 푸시로 반영하므로 이 마감 직후 실제 총 커밋은110개다. 계획 번호100은 실제 커밋 개수와 다르다. reset·rebase·squash·강제 푸시 없이 main의 선형 후속 이력으로 기록했다.

마감 직전 확인한 로컬 HEAD와 원격 main은 모두 `6deb6eccd13ce7ba4b90fa110738c5bf74eadf50`이다. 100번 자기 SHA는 그 커밋 안에 원형 참조로 넣지 않는다. 아래 명령은 최종 문서 커밋·현재 로컬·실제 원격 및 개수를 별도로 확인한다. `origin/main`은 fetch 결과임을 구별한다.

```sh
git log -1 --format=%H -- docs/phase3_handoff_ko.md
git rev-parse HEAD
git ls-remote origin refs/heads/main
git fetch origin main
git rev-parse origin/main
git rev-list --count main
git status --short
```

| 계획 | SHA | 실제 제목 |
| ---: | --- | --- |
| 69 | `f521c55d934cffab8be0569bc39c2b6fd2265adc` | docs: define third-phase research scope and execution plan |
| 70 | `292e5b945c4003574b82b9fe6184426f861120b5` | test: reproduce the completed research baseline |
| 71 | `cf1fd36683b15ef95ad20b4b5ab42ea6e2ed812d` | feat: add bounded structural research execution |
| 72 | `f868b295484a041164af57c6e72cfd8c0bcde38b` | feat: represent shared bit-level permutation dependencies |
| 73 | `3d45fc7d046b9f3bc6eefd3fca1617b45eba6394` | test: validate exact carry and projected counting models |
| 74 | `1b28556e66c2ead79b830d437d8b5cd7864479a5` | feat: derive reduced expressions for the two p3 projections |
| 75 | `87d25883acabb5c1a5c1d54fb24c1a60667bfbd7` | test: evaluate exact and bounded p3 event counts |
| 76 | `82f2b0239a55c1c0b08470582f021f913485236d` | test: confirm p3 events on new paired-state samples |
| 77 | `4d9c3f9642a170eb104ad8cf41097286e47883c5` | docs: report the mechanism and limits of p3 differentials |
| 78 | `5232960f67872f2a737642acef7278e754224af8` | feat: encode exact local xor differential constraints |
| 79 | `3f79acf83a29b62b5847a8738df2acaf17076c8a` | feat: add incremental boolean permutation constraints |
| 80 | `e0bef0a3cd171b08689ae1e04ca2314e7f86f65c` | feat: connect forward and inverse round constraints |
| 81 | `915e1da0fd760fc074419d36c1fba7f2c57a4069` | test: compare structural constraints with the prior solver |
| 82 | `2914e767a42209175b4817c5543d84ddd59a5fb8` | feat: evaluate bounded low-weight differential conditions |
| 83 | `4a5b691979095598f5298978ab155407309f1a35` | test: verify scoped probability and weight bounds |
| 84 | `b88a78915ef45a3a9fa017bea761d78e1b35a496` | feat: select structurally motivated projection candidates |
| 85 | `dc3533800c7e0fa24b0cc25d465b00e18ddbb654` | test: evaluate selected longer-round projections |
| 86 | `b2069d56a145068ac3522a9f9595a8cdc100a169` | docs: assess the available permutation security bounds |
| 87 | `455d070c739cd0501babad1a819c4e85966f51d6` | docs: specify correlated-permutation aead security games |
| 88 | `9e6e450fcaa6346cd2c069e65d0800c4ab0532cf` | feat: implement consistent ideal-mode experiment models |
| 89 | `6bfd866d82f7786cbb84cc5fb7aa36040064e29a` | test: formalize framing and state-transition conditions |
| 90 | `43cc23bc382527a08ed1656b72205a47467044d1` | docs: derive conditional privacy and authenticity bounds |
| 91 | `6b372a89c1355937c1f6bb574ef3386067f8a3df` | test: validate mode lemmas on bounded independent models |
| 92 | `33ed93787b77f56d767ed47f3ddb0953941f4d8f` | docs: evaluate usage bounds and multi-user accounting |
| 93 | `de0985104149b88045c5e8b370cee777308d88e9` | docs: assess practical implications for the original aead |
| 94 | `88e53112a0d813d10c3e3a951d708847600c93b7` | test: isolate fixed-round permutation implementation costs |
| 95 | `8a8772acdbf326b5cd16a45599b7486b158b7379` | feat: implement compatible fixed-round scalar candidates |
| 96 | `2a91b02d88d1f943f64331b3b3845fffddc1ed48` | test: evaluate scalar correctness and paired performance |
| 97 | `3173c81932faef638ad40a3fc63d8f6a21354c04` | feat: adopt the verified fixed-round implementation |
| 98 | `2060d34bd582e84e832499f77b656726e7a2105b` | test: integrate third-phase evidence and reproducibility checks |
| 99 | `41c7e783c98f64dcea160fe49310cdf9c2d862da` | docs: assess the cryptographic contribution and evidence |
| 100 | 이 문서를 추가한 커밋¹ | docs: finalize reproducible third-phase research handoff |

¹ `git log -1 --format=%H -- docs/phase3_handoff_ko.md`로 해소한다. 검증 상세는 [진행 기록](progress_ko.md)의 대응 행과 `research/results/phase3/handoff-validation.json`에 있다.

| 별도 수정 SHA | 실제 제목 |
| --- | --- |
| `2aa69b902eb684636c60a1724ac1a470b5dd0ee3` | fix: preserve the reproduced baseline validation evidence |
| `6deb6eccd13ce7ba4b90fa110738c5bf74eadf50` | fix: restore artifact retention to the upload configuration |

첫 수정은70번 결과 기록의 작성 경로 오류, 두 번째는99번 CI의 보관 기간 설정 위치 오류다. 실패 기록을 삭제하거나 성공으로 바꾸지 않았다.

## 2. 정확성·설치·CI와 실행 명령

고정 tree `a3603143cae4309c86d20ccd37eb02128b913bd6`를 새 Git 없는 디렉터리에 풀어 실행했다. Git SHA는 null이며 파일 지문으로 식별한다. 최종 도구·모델·코어 지문은 이 실행과 일치한다. 이후 변경은 보고서·README·CI 설정이며 연구 계산 코드는 바뀌지 않았다.

| 항목 | 실제 확인 |
| --- | --- |
| 새 소스 Release | CTest43/43 |
| 새 소스 ASan/UBSan | CTest43/43; 로컬 LSan ptrace 실패로 누수 검사는 제외 |
| 독립 대조 | 순열 정·역변환13,472건, AEAD400사례 |
| 공개 계약 | 인자799개, 변조·할당 실패·출력 원자성·비정렬·동시성·실제16MiB 상한 |
| 설치 | 설치물만 사용하는 외부 consumer, 위치 이동, Python 탐색을 차단한 library-only |
| archive | 과거 witness9개, P3 고정-support 대표192개, 부분공간 trajectory8개와 음성 대조 |
| 실행 제어 | budget0, 실제 SIGINT, 별도 session의 자식 정리, 자식 RSS 관측, 일치 resume·변경 binary 거부 |
| full 보관 파일 | 9/9 SHA256 일치; 총 증거 목록은 `evidence-index.json` |

통합 과정에서 phase2/phase3의 같은 Python module 이름 충돌을 발견해 고유 이름 loader로 고치고 개별 archive·같은 process smoke·새 소스43개 회귀를 재검증했다. 최초 실패와 성공 로그 해시는 `integrated-validation.json`에 있다. 최종 코어와 도구 지문은 다음과 같다.

```text
core: da64374d64d7478f5ecbbe4ef7dacdf22d25d0664f72d2ae4ad3951938a9daf7
tool: 9e99c68c95976afe34ee7aa773759b0c633555b231653f682363bb3bd46bb999
model: 53304f65cc6eaf7a12b7cb1d301a7b82567ed0fffc38868084335ea34e2864d0
```

마감 직전 검증한 [Actions 실행](https://github.com/Koreapanda4444/CrossWeave-P384/actions/runs/49135978925)은 위 로컬·원격 SHA의 Linux GCC/Clang·macOS Clang·Windows MSVC·sanitizer·2차 정확 회귀·3차 정확 회귀 **7개 자동 job 성공**, 수동2차 full1개 skipped다. 원격 sanitizer의 기본 누수 검사와 로컬 LSan 제한을 구분한다. 3차 원격 회귀는43/43과 보관 파일9/9 검증을 포함한다. [99번 실행](https://github.com/Koreapanda4444/CrossWeave-P384/actions/runs/49135382207)은43/43·9/9 이후 잘못 배치된 `retention-days: 14`를 shell 명령으로 실행해127로 실패했다. 이를 upload-artifact의 with 위치로 복구한 별도 수정과 원인은 `ci-repair.json`에 보존했다. 100번 푸시가 같은 workflow를 새로 실행하며 그 SHA의 실제 결론은 [Actions](https://github.com/Koreapanda4444/CrossWeave-P384/actions/workflows/ci.yml)에서 확인한다. 마감 문서가 아직 실행되지 않은 자기 CI의 성공을 예언하지 않는다.

공개 기본 빌드와 설치 consumer는 양언어 README의 명령을 사용한다. 선택 Linux 연구의 실제 명령은 다음과 같다.

```sh
python -m pip install -r research/phase2/requirements.txt -r research/phase3/requirements.txt
cmake -S . -B build-phase3 -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_PHASE2_RESEARCH=ON -DCRYPTO_BUILD_PHASE3_RESEARCH=ON -DCRYPTO_BUILD_BENCHMARKS=ON
cmake --build build-phase3 --parallel 2
ctest --test-dir build-phase3 --output-on-failure
cmake --build build-phase3 --target check-differential phase2-smoke phase2-archive-check phase3-smoke phase3-archive-check
python research/phase3/run.py --suite full --build-dir build-phase3 --config Release --manifest research/phase3/manifests/full.json --output build-phase3/phase3-full
```

full은 아래 전체7묶음을 실제 수행한다. 동일 식별자의 중단 실행만 같은 명령에 `--resume`를 붙일 수 있다. 소스·모델·코어·manifest·바이너리·소비한 저장 증거가 바뀌면 다른 출력 디렉터리를 사용한다. Linux의50ms PPid-tree RSS 관측은 cgroup hard ceiling이 아니고 순간 overshoot를 배제하지 못한다. 전체14400초·4GiB 관측 target·최대2개 query worker를 사전에 고정했다. 기본 라이브러리에 solver·Python·장기 실행을 추가하지 않았다. [실행 안내](phase3_execution_ko.md)에 예산과 실패 상태의 정확한 의미가 있다.

## 3. P3와 다중 라운드

| 주장 | 검증된 근거와 한계 |
| --- | --- |
| 균등 상태의 P3 A=E186→bit299, B=E187→bit300 | 첫 even 갱신 뒤 전단사 좌표가 균등 측도·입력 차분을 보존. cone은 각각2997노드/376좌표,3020노드/378좌표. 최소 support라는 주장은 아님. |
| 두 사건의 관계 | 같은 X에서 A≠B 반례를 C/Python 재생. 주변 확률의 부등식이나 모든 다른 대칭 부재를 증명하지 않음. |
| 정확 계수 | 주변2개·결합4개 각각1000 projected model까지; 미완료. 인증된 부분공간으로 A는[2^-372,1−2^-372], 나머지는[2^-374,1−2^-374]. 거의[0,1]인 약한 경계. PAC not_run. |
| 새 확인 통계 | 주변8셀 합계8,388,608평가, 가족8. 별도 joint base1,048,576개의00/01/10/11=[1021416,14091,10208,2861], Fisher log-p=−5329.077, 가족1. 같은 입력 양의 의존성을 지지하며 정확 결합확률 증명은 아님. |
| 정확 Boolean 모델 | 공유 입력·carry·AND·역순열 두 상태 연결·전체384bit HW totalizer를 보존. 알려진 양성 대조와 C/Python 중간값으로 검증. 독립 UNSAT certificate checker는 사용하지 않음. |
| 제한 탐색 |48개 비교+별도32개 장기 조건, 새로운 미리 고정하지 않은 SAT/UNSAT 해결0개. 재고정한 기존 배정3개의 SAT 검증은 신규 탐색 성과와 구분. |
| 실제 완전열거 범위 | 원래 X의 low12bit만 자유, 나머지0. P12/P16×4차분×4096=32,768쌍을 C/Python 모두 확인. 최소HW156–161, HW≤64는0. 전체 상태에는[0,1−2^-372]의 매우 약한 상한만 적용. |
| 긴 라운드 추가 통계 | 검증된 구조적 후보0개여서 별도 확인 not_run. 임의 후보·표본으로 대체하지 않음. |

최종 full에서48개 비교는41 timeout·7 solver out-of-memory unknown, 추가32개는32 timer timeout이었다. 초기81/82 기록과 새 실행의 상태·시간을 덮어쓰지 않았다. 모델 비용 개선과 미해결 상태를 함께 남겼다. P12/P16 전체 영역의 유용한 차분/선형 경계나 안전성 하한을 얻은 것은 아니다. [구조](phase3_structure_ko.md), [경계](phase3_bounds_ko.md), `p3-reductions.json`, `p3-counts.json`, `p3-confirmation.json`, `solver-comparison.json`, `solver-longer.json`, `full-components/constraints.json`에 근거를 연결했다.

## 4. AEAD의 정확 적용 범위

R은 실제 고정 순열, I-Q는 무작위 단일384bit P와 실제 고정 Q로 P16=Q∘P, I-PQ는 독립 무작위 P/Q이되 P16이 같은 P를 공유하는 모델이다. 합성 역방향은 P^-1∘Q^-1이다. P12와 P16을 독립 table로 치환하지 않았다.108경계 조건, 실제 R C/Python36건, 실제 Q64건과 실제 폭 전이256건을 대조했다.

fresh P 출력이 N−d개 남은 점에서 균등하다는 조건 아래 고정 전단사 Q의128bit tag fiber 크기2^256을 사용하면 국소 적중 상한은 min(1,2^256/(2^384−d))다. unused/full 균등분포의 TV=d/2^384, 관측 전 독립 key 추측·다중 사용자 key 충돌도 조건을 명시했다. 실패한 검증의 적응 이력, 기존 table 재사용, 숨은 상태 합류 등 남은 Bad항은 상계하지 못했다. unknown을0으로 놓은 완전 privacy/auth 수식이나 실제 R 키 수명 수치는 발행하지 않았다. 2^-32/48/64 목표의 사용량 역산도 not_run이다.

독립6bit 전이147,456조건과961프레임, 새8bit toy의 P64/Q32표·16,384짧은 transcript·49,152오류 tag를 검증했다. 실패 tag를 반복하면 조건부 다음 성공률이1/4→1/3→1/2→1이 되는 반례도 보존했다. toy는 실제 폭 안전성 증명이나 독립 외부 검토를 대체하지 않는다.

서로 다른 길이의 메시지 단일 전이에서 자유 상태를 선택하면 같은 P12 입력과 같은 다음 상태를 만드는 사례를 C/Python으로 재생했다. hidden-key 초기 상태에서 도달 가능하거나 모든 후속 padding·finalization 경로가 합쳐지는 결과는 아니다. H1–H5의 실제 공격 가정이 막혀 기본 게임의 공격은 not_run, 실제 공격 oracle 질의0개다. 모델·구현 대조 질의를 실제 공격 수로 바꾸지 않았다. [AEAD 보고](phase3_aead_ko.md), `mode-proof-attempt.json`, `mode-independent-review.json`, `framing-lemmas.json`, `usage-accounting.json`, `original-aead-assessment.json`에 조건과 반례를 보존했다.

## 5. 호환 성능 개선

한 개 후보A만 고정해 공개 라운드 상수를 특수화한 portable C11 코어를 평가했다. 규범 수식·RC·IV·12/16라운드·rate/capacity·키/nonce/tag·padding·공개4API는 유지한다. Release·ASan/UBSan·13,472/400대조·인자799·private1176·과거 witness·설치/이동/Python없는 구성을 통과했다. GCC14.2와 Clang22.1.8의 실제 생성 코드를 검토하고 같은 조건의 소거 호출 횟수도 대조했다. 별도 canonical timing2×2^20의 t=−0.9047/−0.9239는 해당 표본의 무신호 관측이며 상수시간 증명이 아니다.

| 성능 항목 | 실제 결과 |
| --- | --- |
| 동결 규칙 |4크기×encrypt/decrypt8조건·AD32B; pilot9ABBA와 별도 confirmation9ABBA; paired20,000 bootstrap99%; 기하평균 하한≥1.10·각 조건 하한≥0.97·객체 text≤2배 |
| 채택에 사용한 확인 | 기하평균1.712114배,99%[1.677227,1.751439], 각 조건 하한 최소1.630033 |
| 크기 | 객체 text4905→9785B,1.994903배 |
| 실제 측정량 | 한 후보의 pilot/confirmation 원시288회,154.532초; 새 키/nonce·순서 규칙 보존 |
| 결정 |97번에서 생산 코어로 채택;98번 새 소스 통합43/43 및 archive 재검증 |
| 외부 알고리즘 기준 | 채택 후 새 동일 host API12조건에서 AES-128-GCM·ChaCha20-Poly1305와 비교. 키/nonce 폭·OpenSSL 가속·CPU affinity 차이를 기록. 경쟁 우위 주장이 아님. |

pilot 최고치를 선택 근거로 사용하거나 성능이 낮다는 이유로 confirmation을 다시 뽑지 않았다. 해당 host/compiler에 대한 구현 개선이며 암호학적 안전성 향상이나 모든 플랫폼의1.71배 보장은 아니다. 원시 기록과 결정은 `performance-{pilot,confirmation,series,validation,decision}.json`, `candidate-compiled-review.json`, `candidate-timing.json`, `adopted-api-baselines.json` 및 [성능 보고](phase3_performance_ko.md)에 있다. full의 performance 묶음은 이 동결 기록의 재계산이며 새로운 측정이 아니다.

## 6. 실제 수행량과 연구 판단

| full 묶음 | 완료 | 초 | 관측 tree peakRSS(B) |
| --- | --- | ---: | ---: |
| baseline |1/1|9.338|330465280|
| counts |1/1|28.926|96452608|
| constraints |1/1|1308.861|1606205440|
| statistics |1/1|6.251|19804160|
| mode |1/1|1.125|18599936|
| performance |1/1|0.467|26443776|
| replay |1/1|6.715|43634688|

실측 합계는 **7/7·1361.705초·peak1,606,205,440B**다.

full은 같은 canonical 주변8,388,608평가·joint1,048,576 base·부분공간32,768쌍의 재현이며 새로운 독립 데이터를 추가한 것이 아니다.

초기 수행과 full 재현의80개 solver 조건을 합쳐160개의 서로 다른 조건을 해결했다고 세지 않았다. 3개의 알려진 배정 고정 SAT, 실제 모델/계약 회귀와 국소 UNSAT 대조는 자유 탐색의 신규 SAT/UNSAT0개와 구분한다. not_run은 구조 후보0의 긴 라운드 확인, PAC, 실제 공격, 완전모드 경계의 사용량 역산이다. 완료된 유한 실행 안에 남아 있는 실패·unknown·미해결을 그대로 보존했다.

1/2차에 더해 검증 가능한 좌표 축약, 같은 입력 사건 의존성, 실제 폭 Boolean 공유 제약과 비용 개선, 제한 부분공간 계수, 상관 모드의 조건부 국소 명제·반례, 호환 구현의 사전 기준 확인 채택이라는 연구 성과가 있다. P3의 좁은 정확식·긴 라운드의 유용한 전역 경계·전체 모드 정리는 얻지 못했다. 문헌 비교는 적용 범위를 확인한 1차 자료 중심이며 체계적인 전수 독창성 조사·외부 독립 암호학 검토는 수행하지 않았다. 커밋 수나 코드 분량은 연구 가치의 증거로 쓰지 않는다.

`research/results/phase3/full-{result,checkpoint,component-index}.json`과7개 `full-components/*.json`이 최종 유한 실행의 선정 증거다. `integrated-validation.json`은 실제 검증과 로그 해시, `handoff-validation.json`은 계획·SHA·마감 전 CI, `evidence-index.json`은 선정 JSON의 SHA256 목록이다. 원시 로그·환경별 binary·중간 solver 파일은 build 산출물이며 저장소의 작은 선정 기록과 구분한다. 소비한 역사적 결과를 최신 지문으로 덮어쓰지 않았다.

실제 기본 게임의 완성된 키 복구·위조를 입증하지 못했고 안전성을 보장하지도 못했다. 이번 인계는 완료된 유한 연구와 구현 상태를 닫는다.
