# 독립 실행 형식 명세

Lean4.19.0의 기본 Std만 사용한다. 외부 proof 패키지는 없다. [Spec.lean](../../proofs/CrossWeave/Spec.lean)은 규범 문서의 수식을 바이트·고정 폭 word·고정 길이 Vector로 옮긴 함수 정의다. `BitVec8/64`로 모듈러 연산의 폭을 고정하고 state는 정확히48bytes/6lanes다. 벡터로 중간 값을 저장하여 함수 상태를 읽을 때 반복 계산하는 실행 비용을 피했다.

| 규범 | 형식 정의 |
| --- | --- |
|3.1 LE64·word | Byte, Word, Bytes8, ByteState, Lanes, loadLE, storeLE, decodeState, encodeState |
|3.2 상수 | roundConstants, initialVector; 규범 ASCII/SHAKE256 도메인에서 독립 산출 |
|3.3 순차 갱신·재배열·고정 순열 | localF, laneStep, laneOrder, updates, addConstants, round, permuteBytes, p12, p16 |
|4.1 초기화 | initializeState |
|4.2 AD | adStep, advance, walk, finishTail, absorbAD |
|4.3 메시지 | encStep, decStep, feedback, walk, finishMessage |
|4.4 최종화·정상 인증 | finalizeState, makeTag, encryptCore, decryptCore |
|입력 한도·오류 의미 | validLengths, Error, errorCode, encryptChecked, decryptChecked |

바이트별 Cursor는 다음 rate 위치0..15와48byte state를 갖는다. 완전 블록의16번째 바이트 직후에 full domain으로 P12를 수행하고, 입력이 끝나면 길이0인 tail까지 반드시 별도 padding/domain/P12를 수행한다. 이 정의가 규범의 블록 루프와 맞는 불변식·전칭 정확성은108–109번에서 증명한다. 현재는 정의의 빌드와 기존 KAT의 실제 대조를 완료한 단계다.

helper의 round index/count는 Nat로 전체 정의돼 있다. table 바깥 상수 읽기는0으로 정의했지만 규범 모델의 공개 순열은12/16을 고정하므로0..15밖의 라운드를 호출하지 않는다. 바이트열 읽기의 getD0도 함수의 전체 정의를 위한 것이며 checked 진입점은 key/nonce16bytes 및 AD/message각≤2^24bytes를 검사한다. 실제 C 포인터·capacity·alias·할당·소거는 순수 명세 밖이고 별도 계약 검증 대상이다. 기본 C 라이브러리는 Lean/Rust에 의존하지 않는다.

```sh
cd proofs
lake build
lake exe spec-check
```

실제 Lean4.19.0에서 빌드 후 독립 permutation KAT8개와 규범 AEAD KAT2개가 일치했다. [검증 기록](../../research/results/validation/normative-model.json)에 실행 명령·원본 파일 해시와 한계를 기록했다. 이 유한 대조를 전칭 증명으로 표시하지 않았다. 도구 배포본의 버전·다운로드 출처·SHA256은 [도구 출처](../../research/results/validation/toolchain-provenance.json)에 있다. 선택한 고정 버전은 [Lean 공식 배포](https://github.com/leanprover/lean4/releases/tag/v4.19.0)이며 버전 자체를 검증 결과로 대신하지 않는다.
