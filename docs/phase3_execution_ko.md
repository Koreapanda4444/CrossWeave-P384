# 3차 유한 실행과 재현

## 빌드 경계

`CRYPTO_BUILD_PHASE3_RESEARCH`는 기본 OFF다. 공개 라이브러리는 C11/CMake3.20+/OpenSSL3.x만 사용하며 BUILD_TESTING=OFF에서 Python 탐색을 하지 않는다. 연구에서는 `requirements.txt`의 Z3 5.4.1.0·python-sat1.8.dev24·six1.17.0을 사용했다. PySAT/MiniSat2.2의 MIT 라이선스와 실제 API를 확인했고 optional solver를 공개 설치물에 넣지 않았다. [PySAT API](https://pysathq.github.io/docs/html/api/solvers.html), [MiniSat 라이선스](https://github.com/niklasso/minisat/blob/master/LICENSE).

```sh
python -m pip install -r research/phase2/requirements.txt -r research/phase3/requirements.txt
cmake -S . -B build-phase3 -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_PHASE2_RESEARCH=ON -DCRYPTO_BUILD_PHASE3_RESEARCH=ON -DCRYPTO_BUILD_BENCHMARKS=ON
cmake --build build-phase3 --parallel 2
ctest --test-dir build-phase3 --output-on-failure
cmake --build build-phase3 --target phase3-smoke phase3-archive-check
python research/phase3/run.py --suite full --build-dir build-phase3 --config Release --manifest research/phase3/manifests/full.json --output build-phase3/phase3-full
```

smoke/CTest는 결정적 기능·수식·이력/재생/자원회귀이며 무작위 통계 유의성이나 긴 solver 성공을 통과 기준에 넣지 않는다. archive는 P2 witness9개, P3 고정-support 대표192개, 제한 부분공간 trajectory8개와 query binding/음성 대조를 검증한다. 새 ciphertext-feedback 반례를 실제 C에서 재생하고 기록된 성능 규칙/paired bootstrap을 다시 계산한다.

## full의 실제 범위

| 묶음 | 상한(초) | 작업 |
| --- | ---: | --- |
| baseline | 600 | 모델·계수·중간 연결·실제 SIGINT/자식 RSS/식별자 회귀 |
| counts | 2400 | P3 주변·결합6사건의 제한 투영계수/부분공간 경계 |
| constraints | 3600 | 같은24조건×2모델+추가32조건, 부분공간 완전열거 |
| statistics | 1800 | 동결한8주변셀과 공동base2^20의 재생 |
| mode | 1800 | 실제384bit 모델·자유전이·독립 toy/조건부 정리 검산 |
| performance | 1800 | 이미 끝난96번 측정과 채택 규칙의 archive 재생 |
| replay | 1200 | 과거/신규 witness·manifest·음성 대조 |

합계13200초와 overhead1200초로 전체14400초다. full의 performance는 새 측정이 아니고 이미 수행한 한 번의 pilot/별도 확인을 검증한다. 낮은 성능 때문에 확인을 다시 뽑지 않는다. 같은 case/seed/chunk의 통계 반복도 새로운 독립 증거가 아니다.

새 소스 사본의 실제 full7/7은 1361.705초에 완료됐고 관측 전체 트리 peak는 1606205440B였다. 설정 예산14400초·4GiB 이내다.

| 묶음 | 바깥 실행 상태 | 초 | 관측 peakRSS(B) |
| --- | --- | ---: | ---: |
| baseline | complete | 9.338 | 330465280 |
| counts | complete | 28.926 | 96452608 |
| constraints | complete | 1308.861 | 1606205440 |
| statistics | complete | 6.251 | 19804160 |
| mode | complete | 1.125 | 18599936 |
| performance | complete | 0.467 | 26443776 |
| replay | complete | 6.715 | 43634688 |

동일조건 비교48회는 timeout41개와 solver의 out-of-memory unknown7개였다. 추가32회는 timer timeout32개였다. 새 SAT/UNSAT는0개다. 메모리 unknown을 시간초과·UNSAT로 바꾸지 않았다. 주변8,388,608쌍·jointbase1,048,576개 및 부분공간32,768쌍은 초기 기록과 일치했고 P3 경계의 정수도 일치했다. 전체 성능 group은 과거288회 측정의 규칙 재생이며 새 측정이 아니다.

실행 완료는 이 유한 작업을 마쳤다는 뜻이며 질문 해결과 다르다. 질의 timer timeout·unknown·not_run·환경 오류·부분 완료를 구분한다. 바깥 group의 실행이 실패하거나 미완료면 full CLI는 partial과 nonzero exit를 반환한다. 정상 종료한 group 안에서도 실제 연구 질문은 timeout일 수 있다.

## 입력·예산·중단

새 표본은 명세의 ASCII case_id+NUL, LE64 seed0x4357504833303236, LE32 round start/count/dataset, LE64 chunk를 SHAKE256에 넣고4096상태 단위로 생성한다. 실제 상태는48바이트 LE다. timing key/order와 성능 test key는 별도 case_id·폭·직렬화를 기록했다. C/Python timing prefix도 대조했다.

장기 solver는 실제 원본384bit 입력 관계와 전체 출력 HW를 유지한다. 비교 각15초·추가 각60초는 생성부터 재생까지 포함한 외부 한도다. 동시에 실제 query worker는 최대2개다. 실행 전에8GiB 상한을4GiB 관측 target으로 낮춘 manifest를 보관했다. Linux는 /proc의 PPid 관계를50ms 간격으로 읽어 전체 하위 트리 RSS를 관측한다. 종료할 때는 별도 process group/session의 자식도 추적·정지 후 종료한다. cgroup hard ceiling이 아니므로 관측 간격의 overshoot는 가능하다. solver 자식의1536MiB address-space limit과 Z3 내부1024MiB limit은 RSS 관측과 다르며 ASan shadow에 주소 공간 제한을 적용하지 않는다. 자원 제어가 없는 OS에 같은 보장을 주장하지 않는다. full 연구는 Linux에서만 실행했다.

atomic JSON checkpoint는 canonical/resolved manifest, source/core/model/tool, Git와 실행파일 및 소비하는 저장 증거 해시를 결합한다. 경로·도구·바이너리·manifest·저장 입력 등이 다르면 resume를 거부한다. 같은 identity의 중단 실행에 한해서 위 명령에 `--resume`를 추가한다. 식별자가 바뀌면 다른 출력 경로를 쓴다. 중단된 in-flight dispatch는 예약 예산을 보수적으로 소비한 unknown으로 남기며 이미 완료한 작업을 다시 수행한 것으로 세지 않는다. 그 결과 일부 group이 미완료이면 full 결과도 partial이다.

budget0에서는 새 작업을 시작하지 않는다. 잘못된 manifest/실행파일의 재개, 실제 SIGINT 뒤 별도 session의 자식 종료·다음 작업 재개,80MiB 자식에 대한32MiB RSS 관측 한도를 회귀로 확인했다. 단순 timeout 테스트를 전체 OS 메모리 격리 증명이라고 쓰지 않는다. 개별 Record에 peak RSS가 없으면 그 레코드 자체에서는 메모리를 측정하지 않은 것이며, 외부 execution의 명시적 peak 값만 관측치로 사용한다.

## 독립 소스 사본과 기록

고정된 Git tree를 archive한 새 소스 사본은 Git 정보 없이 core/tool fingerprint를 유지했다. 공개·과거·새 결정적 회귀는 Release43/43·ASan/UBSan43/43을 통과했고 실제13,472/400대조와 archive/smoke를 확인했다. 로컬 LSan은 실제 ptrace 실패로 제외했으며 원격 default LSan과 구분한다. 라이브러리 설치·이동 consumer·Python없는 구성도 포함된다.

처음 통합 archive 검사에서 과거 phase2와 같은 이름의 Python module이 선택되는 import 충돌을 발견했다. 로컬 모듈을 고유 이름으로 불러오도록 수정한 뒤 개별 archive, 한 process의 전체 smoke, 새 소스의43개 회귀를 모두 재검증했다. 암호 계산 결과를 바꾼 수정은 아니다. 고정 소스 tree는 `a3603143cae4309c86d20ccd37eb02128b913bd6`, core는 `da64374d64d7478f5ecbbe4ef7dacdf22d25d0664f72d2ae4ad3951938a9daf7`, tool은 `9e99c68c95976afe34ee7aa773759b0c633555b231653f682363bb3bd46bb999`다. source Git SHA는 없는 사본에서 null이며 파일 지문은 보존된다. 처음 통합 import 실패와 수정 후 로그의 해시는 검증 기록에 남겼다. 기존6개 자동CI를 유지하고 Linux third-phase 회귀 job을 추가했다. 원격의 마지막 실제 결과는 최종 인계에서 확인한다.

선정 증거는 `research/results/phase3/`에, 대용량 raw log·중간 checkpoint·build 산출물은 선택한 build 아래에 남는다. 기존2차/초기3차 결과를 현재 fingerprint로 덮어쓰거나 재개하지 않았다. 마지막 문서 정리와 Git 이력 대응은 최종 인계에 있다.
