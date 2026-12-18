# 보안 평가와 적용 범위

CrossWeave-P384는 독자 순열 및 AEAD 모드의 구현·연구 자료다. 128비트 키·nonce·tag의 폭만으로 보안 비트를 입증하지 않는다.

정확 P2 확률과 P3 표본은 균등 전체 상태의 저라운드 투영 사건이다. 초기 상태·nonce·키·도달 가능성 조건을 거치지 않고 실제 AEAD 공격으로 해석할 수 없다. timeout은 안전성이나 불가능 차분 증명이 아니다. 부분공간의 완전열거는 그 공간에 대한 정확한 사실이다.

실제 P12/P16은 공통 순열 관계를 공유한다. 조건부 fresh-output·table·key-hit 보조경계는 확보했지만 전체 bad-event를 제한하지 못했다. 전체 LR/INT 안전성, 운용 키 수명, multi-user 보안 수치는 입증하지 않았다. 자유 pre-state의 전이 반례는 실제 nonce-respecting 위조가 아니다.

공개 API는 길이·중첩·오류 시 출력 보존·인증 실패 시 평문 미공개를 검사한다. 공개 라운드에 따른 고정 상수 구현은 기존 KAT·독립 대조·sanitizer로 검증한 채택본을 유지한다. 유한 timing 음성 결과와 소스·특정 생성 코드 검토는 외부 OpenSSL·다른 CPU·물리 부채널까지 포함한 constant-time 증명이 아니다.

[암호분석](cryptanalysis_ko.md), [AEAD 조건](cryptanalysis_ko.md), [검증](validation_ko.md)에 각 결과의 모델과 근거를 연결한다.
