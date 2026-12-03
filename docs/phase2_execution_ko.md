# 66번: 통합 실행과 재개

기본 C 라이브러리와 원래29개 CTest는 유지한다. 최종 설치 정비에서 소비자 검사2개를 추가해 1차 전체 구성은31개다. phase2 옵션은 기본OFF이며 ON일 때만
Z3를 명시적으로 요구한다. 여섯 개의 결정적 phase2 CTest를 포함한 현재 전체 구성은37개다.
확률적 유의성·timing t·성능 gate는 일반 CI의 무작위 pass/fail로 넣지 않았다.

`phase2-model-check`, `phase2-smoke`, `phase2-full`은 실제 구현만 호출한다.
기본 full manifest는7,200초, 명세의 표본·112제약·component별 예산을 고정한다.
순열/모드 측정은 full, timing/성능은 별도 사전 계획을 사용한다. 작은 smoke manifest의
17개 표본을 full의 예정 표본을 채운 결과라고 표시하지 않는다. full/sample 완료와
solver 질문의 해결도 다르다.

Linux에서는100ms를 목표로 전체 프로세스 tree의 RSS를 합산 감시하고4GiB 초과나
deadline에 process group을 종료한다. sandbox가 task/*/children을 제공하지 않아
PPid 기반 /proc status 스캔으로 바꾸고 실제64MiB 자식 및 동기화된32MiB 회귀로 확인했다.
첫 monitor 버전의 smoke peak는 tree 측정으로 사용하지 않는다. 샘플 사이 초과/스캔 지연,
RSS 공유 페이지의 중복 합산 한계가 있으며 kernel cgroup 강제 상한이라고 주장하지 않는다.
C worker의3GiB AS 및 solver 자식별 제한을 함께 사용한다. sanitizer shadow 주소 공간을
막지 않도록 계측 worker 재생은 binary의 ASan 심볼을 확인해 AS 제한을 생략하고 기록한다.
비지원 플랫폼의 RSS는 null이고 해당 감시/강제 제한이 없다는 사실을 남긴다.

각 cell은 count/다음 chunk를 원자적으로 저장한다. 재개는 manifest/core/tool/binary가
같을 때만 허용한다. 실행 시간도 누적하며 in-flight chunk의 crash는 예약 시간을 보수적으로
차감한다. 중단 후 실제로 처리한 고유 표본을 두 번 세지 않는다. 이미 종료된 solver 질의는
다시 시도하지 않으며 중단된 in-flight 질의는 timeout으로 남긴다. component 완료 기록을
재사용하고, 예산을 소진한 component는 새 실행 ID 없이 한도를 늘려 다시 시도하지 않는다.

CLI smoke를 chunk1개 뒤 중단했을 때 fixed17/476·전체 incomplete와 뒤 component not_run을
확인했고, 동일 지문에서 재개해9개 component를 완료했다. 별도로 변경 manifest 거부와
8,193개 연속/중단재개 count 동등성을 검사했다. full 실행의 최종 결과는 [최종 인계](phase2_handoff_ko.md)에 기록했다.

```sh
python -m pip install -r research/phase2/requirements.txt
cmake -S . -B build-phase2 -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_BENCHMARKS=ON -DCRYPTO_BUILD_PHASE2_RESEARCH=ON
cmake --build build-phase2 --parallel 2
ctest --test-dir build-phase2 --output-on-failure
cmake --build build-phase2 --target phase2-smoke
python research/phase2/run.py --suite full --build-dir build-phase2 --config Release --manifest research/phase2/default_manifest.json --output build-phase2/phase2-full
# 동일 출력/지문에 한정:
python research/phase2/run.py --suite full --build-dir build-phase2 --config Release --manifest research/phase2/default_manifest.json --output build-phase2/phase2-full --resume
```

GitHub CI는 기존4플랫폼/컴파일러+sanitizer와 별도 Linux phase2 job을 실행한다.
full은 workflow_dispatch의 run_full_research=true에서만 실행하고 원시 결과를 artifact로
보존한다. 원격 full job을 실행했다고 로컬 결과를 대신해 표시하지 않는다.

기본 라이브러리만 설치하는 구성과 외부 소비자는 [API·설치](api_ko.md)에 있다. 설치 구성을 추가한 정비에서는 기존 full 캠페인 대신 결정적 회귀·checkpoint 계약·저장 witness 재생을 검사했다. CMake도 도구 지문의 일부이므로 과거 실행 checkpoint는 기록된 소스/도구/바이너리와 함께 사용한다.
