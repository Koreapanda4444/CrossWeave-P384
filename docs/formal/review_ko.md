# 최종 내부 검토

작성된 결론부터 원시 근거를 역순으로 읽고, 별도 Python process에서 저장 record·원본 source hash·수치·CI를 대조했다. [검증기](../../tests/formal/check_final_review.py)와 [결과](../../research/results/validation/final-assurance-review.json)가 그 자동 대조 범위다. 내부 수기 검토와 실제 제3자 전문 검토를 구분한다.

| 검토 | 상태·실제 범위 |
| --- | --- |
| 내부 수기 검토 | 정리 전제·tag fiber·공통 P table·nonce/replay·수기/기계 범위·구현 연결 재검토 |
| 자동화 검토 |229개 정리의 source 지문·공리 집합,146 KAT·484사례·전체4356복호화(서로 다른 구현2904·자기1452),CI7개 실제 성공 및 source/문서 참조 대조 |
| 별도 언어 구현 | C/Python/Rust 기능 일치; 작성 과정과 명세는 공유, 제3자 감사 아님 |
| 실제 외부 전문가 | 수행하지 않음 |
| 동료 심사·논문 게재·학술적 신규성 | 입증하지 않음 |

수기 검토에서는 P16=Q∘P12의 공유 관계, 이상 P의 가정과 실제 고정 R의 차이, init/final을 포함한 q, 전체 상태 N과 태그 공간 T, 고정 target tag memoization과 실패 뒤 줄어드는 support를 대조했다. V=0/V>T의 자명한 경우를 따로 두며, retry kernel은 fresh draw에서 d<N인 경우만 사용한다. B(q)≥1이면 제시한 capped 경계는 자명하므로 거기서 양의 남은 공간을 근거 없이 가정하지 않는다. 공개 table과 real table은 처음 분리 사건 전까지 공유한 공개 edge가 같으며, 재시도 kernel의 실패 비용은 실제 사용 점 수 d/N으로 제한한다. 이러한 adaptive 게임 연결은 여전히 수기 증명이다.

실제 규범 함수 refinement와 tag projection 연결은 Lean 정리지만 전체 C heap/컴파일러 증명이 아니다. normalized transaction 모델의 MACHINE_CHECKED 표시를 실제 C 전체 증명으로 확대하지 않는다. 실제 C API·sanitize·정리 경로·선택된 object 검토는 별도 TESTED/REVIEWED 근거로 연결했다. Python/Rust의 기능 일치를 메모리 소거나 물리적 부채널 보장으로 바꾸지 않는다.

기준 공개 CTest28개와 현재30개의 차이는 새 packed-layout/lifecycle 검사2개다. 기존 옵션 ON의44개 연구 suite와 서로 바꿔 쓰지 않는다. 로컬 LSan 실패는 환경 미지원이고 원격의 backend/의도적 누수 대조군 및 실제 leak-enabled30/30 통과는 별도 실제 결과다. 최대 입력 C/Rust6조합과 완료하지 못한 Python 최대 전체 검사도 분리했다. 과거1.712114배 성능 수치를 새로 측정한 결과로 표시하지 않는다.

완료한 수학·구현 결과는 실질적인 보강이지만 β의 유용한 정량 상계, 실제 R로의 환원, 전체 adaptive 게임 기계화, 전체 C/compiler 증명 및 물리적 부채널 검증은 남아 있다. 외부 전문가가 특히 조건부 게임 연결과 source bridge를 검토해야 한다. 운영 환경의 상용 암호 안전성 인증이나 실용 키 수명은 제공하지 않는다. 최종 연구 종료 판정은 마지막 clean 검증과 최종 push의 실제 CI 뒤에 내린다.
