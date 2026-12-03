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
