# 상수 시간 구현 계약의 방어적 검토

이 결과의 분류는 **REVIEWED**다. 소스와 선택된 object의 정보 흐름·호출 계약을 검토했으며 일반적인 프로그램 비간섭이나 물리적 상수 시간 증명을 완료한 결과가 아니다.

| 정보 | 분류·허용 관측 |
| --- | --- |
| key·평문·keyed state·임시 평문 | 비밀; 내용에 따른 branch/index 금지 |
| nonce·AD·ciphertext·제공된 tag | 공개 protocol 입력 |
| 길이·capacity·주소·overlap·loop/round/lane index | 공개 제어 정보 |
| 암복호화 방향·full/tail·인자/할당 결과 | 공개 제어 정보 |
| 전체 tag 비교 결과 | 의도적으로 공개되는 인증 판정; 성공 뒤 평문 반환 |

생산 순열의 비밀 word는 XOR, AND, unsigned ADD와 회전에 사용된다. rotation·RC·고정 update jump table은 공개 r/i에만 의존한다. GCC14.2 x86-64 Release에서 `cw_local`은 조건 분기 없이 계산하며, 고정 update의 간접 jump는 공개 round index를 선택한다. `cw_permute`의 반복 횟수는 고정12/16과 공개 lane 위치다. AD/message 루프, 남은 길이, 방향 및 full/tail의 조건은 공개 메타데이터다. 컴파일러가 생성한 pointer alias·길이 기반 vectorization 분기도 공개 주소·길이에서 유래한다.

복호화는 정확히16byte를 `CRYPTO_memcmp`로 비교한다. C core에 libc `memcmp`나 byte별 조기 종료 tag 비교가 없다. 반환 status와 성공 시에만 수행하는 평문 copy는 API가 공개하는 인증 결과에 따른 의도적인 분기다. 이를 비밀 tag와 무관한 항상 동일 출력/시간이라는 약속으로 표현하지 않는다. 오류 우선순위·allocation 결과도 별도 공개 API 관측이다.

[정보 분류와 검토 지문](dataflow.json)은 실제7개 생산 source/header의 SHA-256을 고정한다. [검증기](../../tests/formal/check_flow.py)는 지문, 모든 if/for/while/switch 조건 목록, 고정 전체 tag 비교와 제한된 source guard를 검사한다. 비밀 byte 조건·libc tag 비교·비밀 state index의 음성 대조군3개를 거부한다. Linux ELF에서는 선택된 `cw_local` 명령과 외부 tag 비교 참조도 검사한다. 이 guard는 완전한 C parser나 일반 taint 분석기가 아니다. 새 source는 수동 검토 없이 지문만 갱신해 승인해서는 안 된다.

외부 OpenSSL의 `CRYPTO_memcmp`·`OPENSSL_cleanse`, allocator와 memcpy 내부, 실제 CPU·microarchitecture·cache·전력·fault·추측 실행은 별도 신뢰 경계다. 모든 운영체제·compiler·CPU의 물리적 부채널 안전성을 주장하지 않는다. Rust/Python 참조 구현도 생산 상수 시간 구현으로 분류하지 않는다. [실제 object·조건 목록](../../research/results/validation/constant-time-contract.json)을 확인할 수 있다.

```sh
python tests/formal/check_flow.py
python tests/formal/check_flow.py --build build --output /tmp/flow.json
```

첫 명령은 source 검토의 회귀 guard이며 두 번째의 object 검사는 확인한 Linux x86-64 ELF layout용이다. 이 단계에서는 새 timing 공격이나 누출 탐색 실험을 수행하지 않았다.
