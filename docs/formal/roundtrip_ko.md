# AEAD 암복호화의 전칭 정확성

[RoundTrip.lean](../../proofs/CrossWeave/RoundTrip.lean)의 authenticated_roundtrip은 다음을 기계 검증한다.

모든 규범상 유효한 K,N,A,M에 대해 encryptChecked(K,N,A,M)=ok(C,T)이면 decryptChecked(K,N,A,C,T)=ok(M)이다. key/nonce는16bytes이고 AD/message는각0..2^24bytes다. 빈 입력·빈 AD·완전 블록·부분 블록 모두 같은 정리의 대상이다.

한 바이트의 암호화 c=m XOR pad를 복호화하면 m으로 돌아간다. 암복호화 모두 state에 같은 ciphertext를 feedback하므로 각 단계 뒤 Cursor와 state가 일치한다. 이 명제를 임의 길이 list의 walk로 귀납하고, 같은 AD 처리·마지막 padding·최종화·태그를 연결했다.108번의 출력 길이/tag16bytes 정리를 사용해 checked 진입점의 길이 검사까지 포함한다.

핵심은 같은 정방향 상태 전이를 공유하는 불변식이다. 이 기능적 round-trip 정리에는 기밀성·위조 저항성 가정이나 순열 가역성이 필요하지 않다. 호출 간 nonce 고유성도 이 per-call 정확성 정리의 전제가 아니며, nonce의 보안상 사용 조건은 별도다.

모델은 순수 바이트열이며 C의 할당 실패를 없앴다고 주장하지 않는다. 실제 C가 정상 성공하려면 살아 있는 유효 버퍼·허용된 alias·충분한 capacity·할당 성공 같은 구현 전제가 필요하다. 이 전제 및 출력 원자성은 별도 계약 단계에서 검사한다. 정상 암복호화 정리를 변조 입력에 대한 인증 안전성으로 확대하지 않는다.

[검증 기록](../../research/results/validation/aead-roundtrip-correctness.json)에9개 실제 정리·공리 감사·소스 hash·제한을 두었다.

```sh
cd proofs
lake build CrossWeave
```
