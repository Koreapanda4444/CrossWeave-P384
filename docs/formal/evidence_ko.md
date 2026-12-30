# 근거 자료의 연결과 보존

[기존 catalog](../../research/evidence/catalog.json)는 원래 source commit `717abbd51ea366f1ab729b5e1395286a8947699e`의 path·size·SHA-256·Git blob과 현재 위치를 연결한다. 현재 프로젝트 배치의4차 시작 기준은 `fe56c880a16901ec0fed3b31a1cfe7fe0ffc0278`이다. 두 SHA의 역할을 혼용하지 않는다.

원래 source201개는 `research/evidence/original-source.tar.gz`에 보존되어 있다. 역사적 evidence117개와 생산 code/reference/KAT를 포함한 live141개를 원래 bytes 또는 허용된 text checkout 개행과 대조한다. [규범 사양](../spec_ko.md)의 원래 정의/API/KAT 절도 보존한다. 원래 결과의 hash를 새 hash로 치환하지 않는다.

| 예전 인계·명세 경로 | 원문 확인 | 현재 문서 탐색 |
| --- | --- | --- |
| docs/phase2_handoff_ko.md | source archive의 같은 path; catalog의 blob/hash | [통합 분석](../cryptanalysis_ko.md) |
| docs/phase3_handoff_ko.md | source archive의 같은 path; catalog의 blob/hash | [통합 분석](../cryptanalysis_ko.md) |
| docs/phase2_spec_ko.md | source archive의 같은 path; catalog의 blob/hash | [방법론](../research-methodology_ko.md) |
| docs/phase3_spec_ko.md | source archive의 같은 path; catalog의 blob/hash | [방법론](../research-methodology_ko.md) |
| research/results/phase2/handoff-validation.json | 이동된 원래 JSON bytes | [현재 위치](../../research/results/validation/handoff-validation.json) |
| research/results/phase3/handoff-validation.json | 이동된 원래 JSON bytes | [현재 위치](../../research/results/validation/structure/handoff-validation.json) |

통합 문서는 탐색용 요약이며 보존된 원문과 동일한 파일이라고 주장하지 않는다. 과거 측정·분석과 새 기능/증명 검증도 별도 출처로 연결한다. 새 연구는 과거 공격·약점 탐색 캠페인을 재실행한 결과가 아니다.

새 [assurance index](../../research/results/validation/assurance-evidence-index.json)는 현재 증명·Rust·테스트·workflow·문서·의존성 pin의 hash를 기록한다. 변경되는 progress와 실행 record는 이 index의 자기 참조 대상에서 제외한다. 과거 원본은 원래 catalog로 별도 검증한다. [감사 결과](../../research/results/validation/assurance-evidence-audit.json)는 주장 파일,229개 공개 정리, 실제 commit subject, 현재 Markdown 경로의 일치를 확인한다.

[실제 원격 실행](../../research/results/validation/assurance-ci-run.json)은 `2cff003d0ed0edb898881e2bf80b5cc4f9b06972`의7개 성공 job과 compiler/OS/아키텍처·실행 집계를 보존한다. Linux x86-64/ARM64, macOS ARM64와 Windows x64에서 각각 Debug/Release30/30 및 Rust/interop가 통과했다. 원격 sanitizer는 LSan backend와 누수 대조군을 통과하고 실제 누수 검사 활성화로30/30을 통과했다. 로컬 ptrace 제한과 혼동하지 않는다. 뒤의 최종 마감 SHA도 별도로 확인한다.

```sh
python -m research verify
python tests/formal/check_evidence.py
```

의도한 변경을 검토한 뒤 `--write`로 새 assurance index를 생성한다. 이 옵션은 역사적 catalog나 원본 bytes를 바꾸지 않는다. CI는 `--write` 없이 대조만 하며, commit 이력 검사를 위해 전체 이력을 checkout한다.
