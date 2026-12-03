# 2차 연구55–60: AEAD 모델과 증명 의무

## 55번: 공격 게임

하나의 숨은 균등128bit 키 K를 고정한다. 암호화 oracle E_K(N,A,M)은 공격자가
선택한 N/A/M에 대해 C/T를 반환하되 같은 키의 암호화 nonce는 중복하지 않는다.
기밀성은 같은 길이의 M0/M1을 받는 left/right oracle로 정의하고, 숨은 bit b는
게임 전체에서 동일하다. 반대 bit를 맞히는 기준선1/2와의 차이를 구별 이득으로 센다.
복호화 oracle을 더하는 게임에서는 정확한 이전 암호화 응답 (N,A,C,T)의 복호화
질의를 금지한다. 다른 변조 tuple과 그 nonce의 재사용은 허용한다.

인증 게임에서 검증 oracle D_K(N,A,C,T)는 태그 성공 시 평문, 실패 시 오류만 반환한다.
새 위조는 이전 암호화 응답과 정확히 동일한 tuple의 재전송이 아니면서 수락되는 사건이다.
암호화에 사용한 nonce를 가진 변조 암호문·태그도 검증할 수 있다. 검증 nonce의
반복을 금지해서 공격 모델을 약하게 만들지 않는다. 실패 평문은 공개하지 않는다.

키 복구는 K를 정확히 출력하는 별도 목표다. 내부 state 선택/관측, 공격자가 정한 키,
관련키 oracle, nonce 중복 암호화, 결함, 인증 전 평문 공개, 절단 태그는 각각 다른 모델이다.
qE/qV는 암호화/검증 질의 수이며 공개 순열·역순열 계산은 별도의 비용으로 센다.
low-round 투영 관측이나 SAT 존재를 이 세 게임의 성공으로 세지 않는다.

55번 추가 수정: 모델 문서가54번에 함께 포함된 것을 이력에 명시한다. 별도 fix에서
aead_game.py의 실제 LR oracle 경계를 검증했다. 숨은bit0/1 모두 정상 응답을 확인하고
암호화 nonce 중복·길이가 다른 LR 입력·정확한 이전 응답의 복호화는 거부했다.
같은 nonce의 변조 태그 검증은 반복 가능하며 실패는 None뿐이다. fixture 키는 시험
소유자에게 알려져 있으므로 이 회귀를 공격으로 세지 않는다. Python 객체의 private
필드는 프로세스 격리나 안전한 키 소거를 보장하지 않는다.

## 56번: 실제 프레이밍과 ciphertext feedback

완전 블록의 전이는 U_c(S)=P12(c || (S[16:48] XOR D21))이다.
동일 c,D21에서 U_c(S)=U_c(S') iff S[16:48]=S'[16:48]이며, 근거는
P12의 전단사다. 이전 rate 차이는 대입으로 지워질 수 있다. 길이가 같은 m<16 tail은
대입·실제0x80 패딩·D22 뒤 P12를 적용하므로 출력 같음 iff 이전 S[m:48]가 같다.
서로 다른 m에는 이 조건을 확장하지 않는다. 숨은 capacity가 같아지도록 공격자가
상태를 만들 수 있다는 별도 근거 없이는 위조가 아니다.

mode_checks.py는28개 경계/결정적 상태에서 P12/P16 실제 구간 합성 및 full/tail
대입의 일치·불일치를1,512개 검사로 대조했다. 각 상태는 정상 C와 독립 Python에서
비교했다. 기존 실제 프레이밍 전체10,404사례와 서로 다른 인코딩9,801개도 재실행했다.
empty/full/tail0..33·AD/메시지 경계·빈 tail·암호문 feedback을 그대로 사용하며
원래 인코딩에 새로운 phase/length 필드를 추가하지 않았다.

```sh
python research/phase2/mode_checks.py --build-dir build-continue --output build-continue/mode-new.json
python research/framing.py build-continue/framing_runner build-continue/aead_runner --output build-continue/framing-new.json
```
