# 주장과 증명 의무

[주장 목록](claims.json)은 고유ID·규범 버전·범위·의존성·분류·가정·근거·재현법·제한을 관리한다. 103번에서20개 목표를 NOT_EVALUATED로 등록했다. 현재 결과 분류와 근거는 claims.json에 갱신한다. target_classification은 완료 결과가 아니다. 실제 작업 후에만 분류를 갱신한다.

| ID | 담당 단계 | 정확한 목표 | 의존 주장 |
| --- | ---: | --- | --- |
| SER-01 | 105 | LE64 encode/decode are mutual inverses on8bytes and64bits | — |
| SER-02 | 105 | rotate left/right and fixed-width word semantics | — |
| SER-03 | 105 | six-lane state representation preserves48bytes | SER-01 |
| PER-01 | 106 | lane shears, round and P12/P16 are bidirectional inverses | SER-02 |
| REF-01 | 107 | adopted fixed-round arithmetic refines normative rounds | SER-02 |
| AEAD-01 | 108 | AD/message processing consumes each byte once, terminates and always pads one final tail | — |
| AEAD-02 | 109 | valid ciphertext/tag decrypt to their originating plaintext | AEAD-01, SER-03 |
| API-01 | 110 | invalid input/allocation/authentication failures preserve caller outputs | — |
| API-02 | 110 | plaintext output commit is reachable only after full tag success | API-01 |
| SEC-PRIV | 113 | conditional confidentiality with explicit model assumptions and unresolved obligations | PER-01 |
| SEC-AUTH | 114 | conditional authenticity with explicit adaptive verification history | PER-01 |
| FORM-01 | 115 | formal theorems have audited assumptions and reproducible kernel checks | — |
| INT-01 | 118 | independent C/Python/Rust implementations agree | — |
| MEM-01 | 119 | public API, overlap and memory-safety contracts pass assurance tests | API-01 |
| CLEAN-01 | 120 | temporary secrets follow cleanup-before-free and authentication-before-release | API-02 |
| CT-01 | 121 | public/secret dataflow follows documented constant-time implementation rules | — |
| PORT-01 | 122 | public installation and package work across tested platforms | — |
| CI-01 | 123 | formal and interoperability checks run without changing public dependencies | FORM-01, INT-01 |
| EVID-01 | 124 | historical bytes and claimed evidence remain consistent | — |
| REPORT-01 | 126 | bilingual reports correctly connect claims, results and limitations | SEC-PRIV, SEC-AUTH, FORM-01, INT-01, EVID-01 |

## 완료 기준과 신뢰 경계

기능 명세의 기계 검증은 Lean kernel이 확인한 전칭 명제와 실제 소스의 의미 연결을 별개로 적는다. 수학적 모델에 대한 정리를 실제 C 전체·컴파일러·OpenSSL·운영체제·모든 CPU의 보장으로 확대하지 않는다. 기존의 유한 C/Python 정역변환 및 KAT 일치는 모델 정리와 다른 근거다. 새 Rust 구현도 외부 암호학 전문가 검토라는 뜻이 아니다.

round-trip은 동일한 ciphertext feedback 상태를 암복호화가 공유한다는 불변식으로 증명한다. 순열 가역성을 인증 안전성의 전제로 오용하지 않으며, round-trip 정리에 필요하지 않은 보안 가정도 추가하지 않는다. C 메모리·할당·살아 있는 객체·지원되는 alias 조건은 기능적 바이트열 명제의 외부 전제다.

조건부 기밀성과 무결성은 실제 R, 단일 이상 순열과 고정 Q의 I-Q, 독립 P/Q의 I-PQ를 구별한다. P16=Q∘P12의 공통 P를 독립 table로 취급하지 않는다. 새로운 정리가 정확히 요구하는 fresh-call/관측 이력/Bad 사건의 의미와 미상계 항을 남긴다. 기밀성과 인증의 가정을 자동 공유하거나 tag 폭으로 결론을 대체하지 않는다. 전체 정리를 완성하지 못하면 시도한 논증·완성된 보조정리·막힌 증명 의무와 분류 OPEN을 기록한다.

증명은 임시 공리로 목표를 가정하지 않는다. sorry/admit 같은 hole, kernel 외부 계산·solver의 신뢰, imported axioms와 완료된 선언의 의존성을115번에서 검사한다. 새 전칭 증명, 기존 역사적 결과, 이번 실행의 시험을 구분한다. 주장 ID의 참조 존재와 의존 DAG를 검사했고 순환은 없었다.
