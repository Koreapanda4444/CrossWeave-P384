# 입력 길이와 상태 전이의 정확성

[Transitions.lean](../../proofs/CrossWeave/Transitions.lean)은 모든 유한 바이트열에 대해 walk의 출력 길이, append에 대한 합성, AD 출력의 항등성, Cursor 위치와 완전 블록 개수를 증명한다. 처리 함수의 구조적 재귀는 매번 입력의 head 하나를 처리하고 tail에 재귀한다. Lean의 종료 검사는 유한 입력 전체에 적용되며 유한 경계 테스트와 구분한다.

시작 위치0에서 n바이트 뒤의 위치는 n mod16이고 완전 블록 수는 floor(n/16)이다. 위치는 항상0..15여서 padding 위치가 유효하고 마지막 domain byte47과 다르다. 완전 블록의16번째 바이트에서 해당 full domain으로 P12를 수행하고 입력 종료 뒤에는 길이0인 경우까지 finishTail을 한 번 호출한다. 초기화는 key/nonce/IV의 규범 연결이며 최종화는 key XOR·domain31·P16·tag XOR다. 실제 상수와 수식 연결은107번 검증을 유지한다.

암호문 길이는 평문 길이와 같고 tag는16bytes임을 별도로 증명했다. 입력각≤2^24bytes이면 완전 블록은각≤1,048,576개, AD와message의 tail을 포함한 data P12 호출 합계는≤2,097,154다. 이는 실행량 상한이며 키 수명이나 안전한 호출 수라는 보안 경계가 아니다. 초기화/최종화의 P16 두 호출은 별도다.

[기록](../../research/results/validation/input-transition-correctness.json)에 실제 정리 이름·공리·소스 hash를 두었다. 분류는 순수 규범 모델의 MACHINE_CHECKED다. 실제 C 루프의 모든 메모리 접근이나 compiled binary를 증명했다고 확대하지 않는다. C/Python의 기존 AD/message stage와 경계 검사 결과는102번의 TESTED 근거다.

```sh
cd proofs
lake build CrossWeave
```
