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
