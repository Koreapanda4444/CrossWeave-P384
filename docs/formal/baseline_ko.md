# 연구 기준선과 보존 경계

4차 연구의 시작은 `fe56c880a16901ec0fed3b31a1cfe7fe0ffc0278`의 main, 실제112개 커밋이다. 3차 마감 이후 `f262c8a`의 기술 주제별 통합과 `fe56c88`의 캐시 이후 live archive 재검증 수정을 포함한다. 최신 원격 SHA를 GitHub API로 확인하고 기존110개 이력에서 fast-forward했다. 작업 폴더의 기존 변경은 없었다.

규범은 [알고리즘 명세](../spec_ko.md)의3–6절이다. P384는6×64bit/48byte LE 상태, P12/P16은12/16라운드다. AEAD는 key/nonce/tag/rate 각각16byte, capacity32byte, AD·message 각각최대2^24byte다. 공개4API와 반환 코드·오류 우선순위·부분 중첩 거부·정확한 in-place·출력 원자성 계약을 보존한다.

| 규범 | 현재 구현 | 기존 독립 검증 |
| --- | --- | --- |
| 상태·LE64·회전 | src/crossweave_internal.h | tests/utilities.c, tests/reference.py |
| 상수·순차 라운드·고정 P12/P16 | src/crossweave_constants.c, src/crossweave_p384.c | constants/KAT/round/prefix/permutation corpus |
| 초기화·AD·메시지·최종화 | src/crossweave_aead.c | tests/reference.py와각stage/AEAD vectors |
| 길이·포인터·용량·중첩 | src/crossweave_validate.c | argument_contracts, boundaries |
| 소거·할당·실패 출력 | src/crossweave_util.c, src/crossweave_memory.c, src/crossweave_aead.c | allocation_failures, encryption/decryption API |

`research/evidence/catalog.json`의 원본 경로→현 위치 대응, Git blob·SHA256·size, 원래 소스 archive와 규범 절을 실제 검사했다. 결과 수와 기준 파일 해시는 [fourth-phase-baseline.json](../../research/results/validation/fourth-phase-baseline.json)에 있다. 기존 생산 코어·C/Python KAT·기존 연구 결과의 바이트는 바뀌지 않았다. 과거 단계별 인계는 삭제된 활성 경로를 새로 만들지 않고 검증된 source archive의 역사적 자료로 식별한다.

기존 CI 실행50245069559는 성공이다. 이는 시작 SHA의 원격 결과이며 이번 로컬 재검증은102번에서 별도 기록한다. 기존44/44 기록을 새 실행으로 표현하지 않는다. 도구 버전은 실행 환경에 기록하고 새 형식 증명·Rust는 기본 라이브러리 의존성으로 넣지 않는다.

[전체 실행 지시](research-plan_ko.md)의101–128을 순서대로 검증·커밋·즉시푸시한다. 본 차수는 기능적 정의·형식 증명·명시적 가정의 보안 정리·독립 구현·방어적 구현 검증이다. 기존의 축소 라운드 분석과 원시 실험은 보존하며 새 기능 정확성 정리와 구분한다. 모든 주장을 PROVED/MACHINE_CHECKED/CONDITIONAL/TESTED/REVIEWED/OPEN/NOT_EVALUATED로 분류하고 근거·가정·의존성을 연결한다. 결과 분류는 실제 작업 후 결정한다.

## 공개 구현 기준선 재현

수정 커밋 `7b154ae10ae6f4dcd59a7461211aed3490f43909`의 새 Git 없는 source archive에서 GCC14.2·OpenSSL3.5.10·Python3.12.16으로 Release **28/28**, Debug **28/28**을 통과했다. 설치·이동한 외부 consumer와 Python 탐색을 차단한 library-only 구성을 포함한다. 공개 순열13,472대조, AEAD400사례, KAT·중간전이·오류/중첩/출력 원자성·실제16MiB 경계를 기존 검사로 재현했다. 이 단계는 sanitizer/누수 검사 결과가 아니다.

기존 전체 옵션44개와의 차이16개는 이번 공개 기준선에서 연구·벤치마크 옵션을 OFF로 했기 때문이다. 기존 연구 검사를 삭제하지 않았다. [public-baseline-reproduction.json](../../research/results/validation/public-baseline-reproduction.json)에 정확한 명령·source archive hash·실행 시간·로그 hash가 있다. 초기27/28 실패와 원본 복원은 [정정 기록](../../research/results/validation/baseline-record-repair.json)에 남겼다.
