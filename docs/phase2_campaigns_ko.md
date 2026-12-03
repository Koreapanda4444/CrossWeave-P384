# 2차 연구43–54: 유한 순열 캠페인

43번에서 실제 C 배치 집계와 SHAKE 입력 직렬화, stable 이항 tail·Wilson99,
manifest/core/tool/binary 지문을 검사하는 셀별 원자적 checkpoint를 구현했다.
chunk는4096이며 상태열을 전체 저장하지 않는다. 프로세스는 chunk당 하나이고
각 worker는 최대4096개 상태쌍만 받는다. Linux full worker는 주소 공간3GiB 제한을
사용하며, 상위 Python과 자식의 RSS 최대값 합을 보수적 메모리 관측으로 남긴다.
비지원 플랫폼은 강제 제한이 없다는 사실을 기록한다. 전체 runner의4GiB/7200초
통합은66번에서 확인한다. sanitizer smoke에는 shadow memory를 막는 RLIMIT를 쓰지 않는다.

`phase2-campaign-check`는 작은 n의 정확 정수 이항계수, 큰 n 대칭·중앙/끝값,
17쌍×384bit의 독립 Python 집계, 중단/재개와 연속 실행의 count 일치,
다른 manifest 재개 거부를 확인했다. 통계 유의성은 CI의 성공 조건이 아니다.

```sh
cmake --build build-continue --target phase2-campaign-check
python research/phase2/run.py --suite fixed --build-dir build-continue --output build-continue/fixed
# 중단된 동일 도구/manifest/core/binary에 한해서 같은 명령에 --resume 추가
```

44번 고정 가설은7라운드×4dataset×262,144쌍, 총7,340,032쌍을
18.005초에 모두 완료했다.28개 검정군의 Bonferroni와 pointwise Wilson99를
저장했다. 새 입력 도메인이며1차 표본을 재사용하지 않았다. P2의 정확확률과 표본 빈도를
구분한다. 전체 결과는 research/results/phase2/fixed-extension.json에 있다.

45번 탐색은406차분×10라운드×4096쌍, 총16,629,760쌍을
49.698초에 완료했다.384bit 전체 집계의 순위와 동률 규칙을
selection.py에 구현했고 각 라운드2개, 총20개 후보 및 솔버용 서로 다른4개 Δ를
확인 실행 전에 동결했다. 선정 hash는4226f9d899846a5235cc24447dc909e109c204ec4c943294c28623e19a35ff8e다.
선정표는 differential-selection.json, 수행 요약은 discovery-summary.json이다.
탐색의 수많은 셀을 확인용 검정군으로 해석하지 않는다. 전체 집계는 build 아래 보존했다.
파일명 정리 전의 선행 탐색과 정리 후의 본 실행은 별개이며 count를 섞지 않았다.

46번은 동결20후보×4개 새 dataset×262,144, 총20,971,520쌍을
50.326초에 완료했다. 탐색과 다른 case_id를 사용하고80개 검정군을 보정했다.
선정표를 손상하면 hash 검사에서 거부한다. 전체 확인 결과는 differential-holdout.json이다.

47번은 실제 XOR 연결 상태쌍에서 전체384bit 출력의 Hamming weight를 제한한다.
동결4Δ×7라운드×4상한=112개 질의를 순서대로 제출하며 출력 순서를 보존한다.
각 자식 프로세스 전체에15초 deadline을 적용하고 솔버에 남은 시간을 준다.
최대2개 동시 자식, Linux 자식별1,536MiB AS/솔버1,280MiB로 제한한다.
SAT는 독립 Python·정상 C 재생과 HW 조건 확인을 거쳐야 인정한다.
P0의 알려진 SAT/UNSAT, 정상 witness, 틀린 HW bound 거부를 실제 실행했다.
전체112질의는 별도 유한 캠페인으로 실행 중이며 최종 상태는 아래 후속 집계에 남긴다.
외부 deadline이 모델 생성/재생 중 도달해도 timeout이며 공격 부재로 해석하지 않는다.
질의 JSON과 재현 명령은 trails.py 및 각 결과에 보존한다.

```sh
python research/phase2/trails.py --selection research/results/phase2/differential-selection.json --build-dir build-continue --output build-continue/trails-new
```

## 48번: 차분 결과와 경계

| 라운드 | 선택 후보 확인 셀 | 보정 후 유의 셀 |
| ---: | ---: | ---: |
| 1 | 8 | 8 |
| 2 | 8 | 8 |
| 3 | 8 | 8 |
| 4 | 8 | 0 |
| 5 | 8 | 0 |
| 6 | 8 | 0 |
| 7 | 8 | 0 |
| 8 | 8 | 0 |
| 12 | 8 | 0 |
| 16 | 8 | 0 |

입력E383→bit1 고정 가설은 P2에서만 이번 표본에서 유의했다. 별도406차분 탐색에서
선정한 P3 후보 E186→bit299와 E187→bit300은 각4개 새 dataset에서도 큰 편향이
반복됐다. 이는 균등 전체 상태의3라운드 투영 차분 구별 신호다. 그 원인의 보편적
정확확률을 이번에 증명한 것은 아니며 P2의 다른 입력·출력 식과 혼동하지 않는다.

4라운드 이상 선택 후보는 이번 family80 확인에서 유의하지 않았다. 이는 후보 pool·
표본 수·탐색 방식에 한정된 음성 관측이다. 보안 라운드 여유나 키 공격 비용으로
환산하지 않는다. 총 차분 표본은44,941,312쌍이다. 확인 검정군28/80은 별도이며
전체 연구 FWER0.01이라는 결론으로 합치지 않는다. 정확 P2 계수, 표본 p-hat,
솔버 SAT 존재, timeout은 각각 다른 증거다.112제약 질의의 종료 결과는 최종 증거표에서
따로 인계한다. 분석을 마치기 위해 timeout을 UNSAT로 바꾸지 않는다.

49번은69×69의 입력·출력 mask pool을10라운드에서 각4096개 입력으로 탐색했다.
표본은40,960개, mask parity 관측은195,010,560개다.69개 mask를 hex로 저장하고
각 라운드 상위2개를 독립 확인 전에 동결했다.13개 입력의 전체4761개 count를
직접 Python parity와 대조했고 P0의 동일 mask 대각선도 확인했다. 이는
E[(-1)^(a·X XOR b·P(X))]이며 투영 XOR 차분과 다른 관측량이다.
결과 linear-discovery.json 및 linear-selection.json은 차분과 다른 생성 도메인이다.

50번은 선형20후보×4개 새dataset×262,144, 총20,971,520개의
입출력 관측을 46.416초에 완료했다.80개 검정군의 부호 있는
correlation·효과 크기·pointwise Wilson99·안정적 log-p를 linear-holdout.json에
저장했다. 차분 확인의 표본·검정군과 합치지 않았다. 탐색 후 후보 변경은 하지 않았다.

51번은6lane×3차원(d4/8/12)×4개 정규화 base×10라운드,720개 cube를
1,048,320회 순열 평가로 완전 열거했다. 작은 cube는 독립 Python의 직접 XOR와
대조했다. 모든 시험 라운드에서12차 cube의 비영 출력이 있었으므로 각 해당
순열의 어떤 출력 좌표의 차수는 적어도12다. 이는 exact 존재 증거이며 차수 상한,
integral 또는 전역 모든 base의 성질은 아니다. 정규화 base72개·요약·선정 출력을
cube-derivatives.json에 저장하고 전체720행은 build 아래 보존했다.

52번은실제 RC를 포함한4회전×10라운드×4096개 입력을 탐색하고, 동결한20개
(회전,출력bit) 후보를4개 새dataset×65,536개 입력에서 확인했다. 확인은5,242,880쌍이며
family80이다.9개 입력×4회전의384bit count를 독립 Python과 대조했다.
상수 제거 순열의 결과를 원래 순열로 대신하지 않았다. rotation-selection/discovery/holdout
JSON에 순위·도메인·hash·모든 실제 확인 count를 저장했다.

## 53번: boomerang·MITM·관련키의 진입 조건

Boomerang 후보 분할은 P4=(r2..3)◦P2로 둔다. 앞쪽 입력E383의 알려진 결과는
출력bit1의 투영이며 완전 중간 차분 β의 분포가 아니다. 뒤쪽에도 동일 β에 대한
역방향 완전 차분과 네 궤적의 연결 제약이 필요하다. 두 투영 확률을 곱해서 quartet
확률을 만들 수 없다. 현재는 공유 u4/carry와 반대쪽 궤적의 결합을 세는 근거가 없어
분할 후보를 실제 boomerang 공격으로 승격하지 않았다. 공개 순열의 임의 상태 quartet을
계산할 수 있다는 사실만으로 숨은 키의 AEAD quartet을 만들 수 있는 것도 아니다.

MITM 후보는 초기 P16과 최종 P16 사이의 숨은 상태를 경계로 한다.128bit 키를
64/64로 나눠도 초기 입력과 최종 주입 모두 전체 키에 의존한다. 각 절반만으로
독립 중간 값을 계산하는 함수나 겹침 제약을 확보하지 못했다. 따라서2^64 시간·메모리
MITM 비용을 발행할 수 없다.2^128 전수 키 시험은 일반적인 상한 경로이며, 이 수치가
이 설계의 증명된 공격 하한이라는 뜻은 아니다. 공개 역순열은 숨은 capacity를 제공하지 않는다.

관련키 후보로 E186/E187을 초기 입력에 넣으면 key 영역의 bit58/59를 뒤집는다.
이는 공격자가 같은 숨은 키에서 nonce를 고르는 기본 모델과 다르다. E383은 IV 영역이고
E0은 nonce 영역이지만1라운드 관측을 실제16라운드 초기화로 옮기는 방법이 없다.
관련키 oracle·결함·상태 노출을 허용하는 별도 모델을 정의하지 않은 상태에서
기본 AEAD 공격의 자료/시간 비용을 추정하지 않는다. 현재 범위에서는 실행할 정당한
연결 후보가 없어 보류하며, 이름만 있는 공격 엔진은 추가하지 않았다.
