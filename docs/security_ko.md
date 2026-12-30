# 보안 결과와 적용 범위

CrossWeave-P384는 독자 순열과 AEAD 구성의 연구 자료다. 키·nonce·태그가 128비트이고 capacity가 256비트라는 사실만으로 해당 보안 강도를 입증하지 않는다.

새 [기능 증명](formal/guarantees_ko.md)은 규범 모델의 직렬화·순열 역관계·정상 암복호화와 추상 출력 계약을 확인한다. 전체 실제 C heap·컴파일러나 물리적 부채널의 증명은 아니다. C source bridge와 실행 검증을 각각 REVIEWED·TESTED로 구분한다.

[조건부 기밀성](formal/confidentiality_ko.md)과 [조건부 인증](formal/authenticity_ko.md)은 공유 관계 P16=Q∘P12를 유지한 이상 순열 모델의 결과다. 작은 beta 상계와 실제 고정 R로의 환원은 완성하지 못했다. 전체 보안 비트·실용 키 수명·multi-user 운용 한계를 발행하지 않는다. 전체 적응적 확률 게임의 연결은 수기이며 기계화한 counting·fiber·함수 refinement와 구분한다.

공개 C API는 인자·길이·겹침·오류 시 출력 보존·인증 실패 시 평문 미공개를 검사한다. [메모리](formal/memory_ko.md), [소거](formal/cleanup_ko.md), [정보 흐름](formal/constant-time_ko.md)은 실제 유한 실행과 선택된 source/object의 검토다. 외부 OpenSSL·모든 compiler/CPU·register/cache·물리적 공격까지 안전하다는 결과가 아니다. Rust/Python reference에도 생산 상수 시간·안전한 소거를 보장하지 않는다.

호출자는 같은 키의 암호화 nonce 고유성, 정확한 객체 수명/capacity, 허용된 alias와 replay 방지를 책임진다. 함수는 replay 상태를 저장하지 않는다. 상한 16 MiB는 구현의 입력 제한이며 키당 총량의 안전성 경계가 아니다.

과거 결과는 원래 모델과 bytes를 보존한다. 새 검증은 이를 실제 운영 안전성으로 확대 해석하지 않으며 과거 공격·약점 탐색 캠페인을 재실행하지 않는다. 외부 전문가 검토·동료 심사·학술적 신규성·상용 적합성은 입증하지 않았다. [한국어 보고서](reports/CrossWeave-P384_Research_Report.ko.md)와 [영어 보고서](reports/CrossWeave-P384_Research_Report.en.md)에 가정·근거·미해결 의무를 종합한다.
