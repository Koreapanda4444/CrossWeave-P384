# 직렬화와 word 연산의 정확성

[Words.lean](../../proofs/CrossWeave/Words.lean)은 다음을 모든 유효 입력에 대해 검증한다. 공개 정리11개와 바이트 추출 보조정리8개이며 유한 테스트 개수가 아니다.

- loadLE(storeLE x)=x: 모든64bit word.
- storeLE(loadLE b)=b: 모든8byte 함수.
- encodeState/decodeState의 양방향 항등성: 모든48byte state와6lane state.
- 좌·우 회전의 양방향 상쇄: 모든64bit word와 모든 자연수 회전량. 회전량은64로 나눈 나머지를 사용한다.
- n AND63=n mod64: C helper의 공개 rotation mask 의미.
- 덧셈의toNat는두word의합 mod2^64.
-0..63으로 정규화한 C 형태의 shift/OR 표현과 rotateLeft/Right의 일치.0회전의 shift64를 실제 C에서 수행하지 않는 masked 식까지 포함한다.

직렬화의 바이트 순서는 little-endian이다. 상태 인덱스는8×lane+byte, 역방향은 quotient/remainder로 정의했고 각 방향의 round-trip을 증명했다. 이는 가역성과 구현 기능에 관한 명제다.

8개 scalar-byte 추출 보조정리는 Std의 bv_decide로 LRAT certificate를 검사한다. 이 경로에는 `Lean.ofReduceBool`에 의한 native checker 평가 신뢰가 포함된다. 나머지 회전·모듈러 의미·표현 교량은 투명한 Lean 정리와 산술 증명이다. [word-correctness.json](../../research/results/validation/word-correctness.json)에 공개 정리별 실제 공리 출력과 소스 hash가 있다. goal을 공리로 선언하거나 미완료 proof hole을 완료로 표시하지 않았다. 전체 transitive proof 감사는115번의 별도 작업이다.

C의8bit byte·unsigned64 정수와 정의된 shift 의미가 모델의 전제다. 실제 C 전체의 포인터·할당·컴파일러 최적화·OpenSSL 또는 모든 바이너리를 형식 검증했다는 뜻은 아니다. 해당 연결 범위는 이후 refinement/계약 검사에서 따로 기록한다.

```sh
cd proofs
lake build CrossWeave
```
