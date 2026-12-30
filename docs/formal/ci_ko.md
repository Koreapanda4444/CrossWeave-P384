# 검증 CI

[CrossWeave assurance](../../.github/workflows/assurance.yml)는 push/PR/수동 실행에서 새 checkout을 사용한다. 모든 주요 검증 job은 실제 성공을 확인한 뒤 결과로 집계한다. cancelled/skipped는 성공으로 치환하지 않는다.

| job | 대상·검사 |
| --- | --- |
| native5개 | Linux GCC·Clang, Linux ARM64 GCC, macOS Clang, Windows MSVC; Debug/Release 전체 CTest·설치 소비자·Rust KAT·3언어 matrix |
| sanitizers | Release·Debug ASan/UBSan 전체 CTest, 실제 MAX, LSan backend와 의도적 누수 대조군, 실제 누수 검사 활성화 |
| formal | 고정 Lean4.19.0 배포의 SHA-256 확인, fresh-cache 전체 증명·axiom audit·모델 KAT·원본 증거 무결성 |

Linux GCC native의 별도 긴 단계는 C/Rust 상한6조합만 실행해 기본 matrix를 중복 실행하지 않는다. Python 상한 전체 실행은 기본 CI에 포함하지 않고 완료 여부를 별도로 기록한다. Rust1.85.1과 Lean4.19.0을 고정하고, 모든 사용 action은 commit SHA로 고정했다. compiler·CMake·OS·아키텍처와 실제 실행 수는 job 로그와 artifact에서 확인한다.

기존 [연구 workflow](../../.github/workflows/ci.yml)의 job 정의는 수동 dispatch용으로 보존했다. 기존 약점 탐색/공격 캠페인은 이번 기능·방어 검증에서 재실행하지 않는다. 그 job을 이번 CI 통과 수에 포함하지 않는다. 114~122의 중간 push는 이 구분을 준비하며 CI를 생략했으므로, 해당 commit의 실행이 없다는 사실을 성공으로 표시하지 않는다.

이 commit을 만들기 전에는 원격 결과가 존재하지 않는다. 실제 실행 SHA·URL·job 상태는 후속 증거 감사와 최종 마감 기록에서 확인한다. 로컬에서는 새 native harness의 Release suite와 reference/interop, workflow 구조와 pin, 긴 최대 입력 전용 경로를 실행해 확인했다. 로컬 LSan 제한과 원격의 실제 활성화 요구는 [메모리 문서](memory_ko.md)에 있다.

```sh
rustup toolchain install 1.85.1 --profile minimal
rustup default 1.85.1
python tests/formal/ci_native.py
python tests/formal/check_proofs.py --output /tmp/proofs.json
python tests/formal/check_memory.py --build-root build-memory --output /tmp/memory.json
```

Lean4.19.0의 lake/lean을 PATH에 둔다. public C 라이브러리 설치는 이 추가 도구를 요구하지 않는다. CI artifact는 raw 검사 결과와 도구 출처를 위한 것이며 암호 안전성 인증이나 외부 동료 심사를 의미하지 않는다.
