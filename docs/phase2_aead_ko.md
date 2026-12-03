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

## 57번: prefix 관계와 기존 정리의 가정

Q=R15◦R14◦R13◦R12라 하면 P16=Q◦P12와 Q=P16◦inverse(P12)가 정확하다.
56번에서 실제 r12..15의 RC·회전으로 정상 C/독립 Python 합성을 확인했다.
두 순열을 독립 랜덤 순열로 놓은 정리를 이 관계 위에 그대로 적용할 수 없다.
공개 Q 자체가 키 공격이라는 결론도 나오지 않는다.

읽은 1차 자료는 Bertoni 등, *Duplexing the sponge* [S3]의 §4 Lemma3,
§5.1 Algorithm3(PDF10쪽), §5.2 Lemma7(11쪽)·Theorem1(12쪽)과 해당 증명 구간이다.
Theorem1은 균등 키와 랜덤 순열의 Algorithm3에 대해 privacy/authenticity 경계를 준다.
그 q는 원문의 공개 primitive 질의 수, N은 permutation 호출 수이며 qE/qV와 같다고
놓지 않는다. 이 문서는 해당 증명 구간을 대조했으며 논문의 모든 보조 증명이나
참고문헌 전체를 검증했다고 주장하지 않는다.

| 원문 구성/가정 | CrossWeave 대응 | 필요한 판단 |
| --- | --- | --- |
| 단일 랜덤 순열 f | 고정 P12/P16, 공유 prefix·공개 Q | 가정 불일치; 구조적 순열 평가와 새 모델 필요 |
| key-prefix duplex 흡수 | N∥K∥IV 초기 P16·capacity 키 XOR | 키 배치와 시뮬레이션 대응 보조명제 필요 |
| rate의 pad·frame bit와 injective mapping | 0x80 tail·capacity 마지막 byte 도메인 XOR | 실제 전이의 인코딩/도메인 대응 증명 필요 |
| plaintext block XOR 후 permutation | 완전 ciphertext rate 대입 | 정상 경로에서 rate XOR M과 동치; 전체 framing 대응 별도 |
| 하나의 duplex로 tag 생성 | 최종 capacity 키 XOR·P16·tag XOR K | 최종 처리의 별도 증명 의무 |
| nonce 요구와 새 forgery | 55번의 두 oracle 게임 | 정의 차이를 표시하고 암호화/검증 nonce 구별 |
| q,N,k,c,t 경계 | qE,qV,σ,u 및128bit 키/태그·256bit capacity | 숫자 대입만으로 운용 경계를 발행하지 않음 |

공통 rate/capacity 형태는 비교 근거이고, 위 불일치는 CrossWeave가 깨졌다는 증명이
아니다.56번의 유한 프레이밍 대조는 Lemma7의 전역 injectivity 증명을 대신하지 않는다.
[S3]의 경계를 이 모드의 보안 증명으로 복사하지 않는다.

[S3]: https://keccak.team/files/SpongeDuplex.pdf

## 58번: 세 가설의 도달·관찰 장벽

| 고정 가설 | 만들 조건 | 관측 조건 | 판단/비용 |
| --- | --- | --- | --- |
| H1: 초기 E383→P2 bit1 | 초기 입력의 고정 IV bit383 반전 | P16 내부2라운드 이후 bit1 | nonce로 만들 수 없고 중간 출력 없음; 원본 공격 재현 불가 |
| H2: E186/E187→P3 bit299/300 | 초기 key bit58/59 또는 숨은 capacity의 지정 차분 | capacity bit299/300을3라운드 뒤 관측 | 단일 숨은 키·rate 입력만으로 조건/관측을 확보하지 못함 |
| H3: 동일 capacity의 feedback 합류 | 서로 다른 이력의 같은 surviving capacity | 합류 후 tag 수락의 새 tuple | 합류 iff는 정확하나 숨은 capacity를 맞추는 방법/자료 비용 미확립 |

원본 (r_init,r_body,r_final)은 (16,12,16)이며 기존 C/Python 대조와56번 전이에 그대로
사용했다. 자유 상태로 만든 H3 사례는 oracle 공격이 아니다. 무작위256bit capacity의
birthday 직관을 실제 keyed 분포의 보장된 비용으로 발행하지 않는다.

현재 기본 모델에서 실행 가능한 공격 가설은0개다. 따라서 조건부58번은 장벽 평가로
마쳤고 축소 AEAD 공격 엔진이나 성공 반환 target을 만들지 않았다. 가설3개는 평가 완료,
공격 실행은 not_run/blocked preconditions, 실제 공격 oracle 질의는0이다. 이를 공격을
시험해서 실패한 결과나 공격이 존재하지 않는다는 증명으로 바꾸지 않는다.

## 59번: 키 수명·다중 사용자·추가 속성

qE는 키별 암호화 질의, qV는 검증 질의, σ는 실제 처리한 순열 호출/블록 수를 나타낸다.
well-formed AD aB·메시지 mB의 한-shot 호출은 P12를 floor(a/16)+floor(m/16)+2회,
P16을2회 사용한다. 실패 태그 검증도 인증 판단 이전의 전체 계산을 수행한다.
입력 형식에서 거부된 질의는 qV에 셀 수 있지만 실제 순열 작업량은0이다.
호출별16MiB API 길이 제한은 키당 총 질의·총 데이터의 보안 한도가 아니다.

사용자 i의 break 사건 E_i에는 union bound Pr(∪E_i)≤ΣPr(E_i)가 성립한다.
독립 사건 가정은 필요하지 않다. 그러나 CrossWeave의 단일 사용자 수치 경계
B(qE_i,qV_i,σ_i)를 증명하지 않았으므로 ΣB의 값을 운용 권고로 계산할 수 없다.
사용자 수 u와 키 생성·동일 키 재사용 조건을 함께 정해야 하며, 근거 없이
“태그128bit니까 항상 위조 확률2^-128”, “키당2^64회 안전”이라고 쓰지 않는다.

키 commitment는 다른 키에서 동일 tuple의 수락을 다루는 별도 목표이며 미증명이다.
nonce misuse resistance는 기본 목표가 아니며, 실제 nonce 중복 대조에서 첫 블록
평문 XOR 노출을 확인했다. 현재 C API가 인증 전 평문을 반환하지 않는 것은 메모리/출력
계약 검증이고, 평문 선공개를 허용하는 RUP 게임 전체의 보안 증명이 아니다.
양자 질의·양자 키 복구도 연구하지 않았다. 이 추가 속성의 미증명이 기본 모델의
공격 증거는 아니며, 기본 회귀 통과도 이 속성들을 증명하지 않는다.

## 60번: 모드 결론과 남은 증명 의무

이번 모드 결과는 (1) 실제 ciphertext 대입 후 합류 iff, (2) 같은 길이 tail의 surviving
좌표 조건, (3) P16=Q◦P12 공유 prefix, (4) oracle 경계 회귀와 유한 프레이밍 대조다.
이들은 정상 구현의 수학적/유한 사실이며 기본 게임의 새 위조·기밀성 구별·키 복구
witness를 얻은 것은 아니다. H1/H2/H3는 현재 제어·관측·비용 장벽에서 멈췄다.

남은 의무는 실제 프레이밍의 전역 환원, capacity 도메인 조작과 키 주입의 게임 대응,
상관된 P12/P16 모델의 전체 분석, 공격자가 도달하는 상태 분포, key lifetime/u 경계다.
입력 상태를 자유롭게 선택하는 SMT나 test-owner가 아는 키를 oracle의 권한으로
혼동하지 않는다. 현재 결과로 설계 변경이나 상용 사용을 승인할 근거는 없다.
좁은 후속 질문은 P3 신호의 정확 메커니즘과 숨은 상태 경계이며, 범용 제품이나
무제한 공격 엔진 제작을 이 연구의 결론으로 삼지 않는다.
