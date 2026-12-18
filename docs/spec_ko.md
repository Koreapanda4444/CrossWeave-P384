# CrossWeave-P384 규범 사양

수학적 정의·직렬화·공개 API·고정 벡터가 이 문서의 규범 범위입니다. 절 식별자는 기존 참조와 일치하도록 유지합니다. 구현과 실행 방법은 [구현](implementation_ko.md)과 [검증](validation_ko.md)에 있습니다.

## 3. 규범 순열 P384

### 3.1 상태와 연산

입출력은 48바이트다. 각 8바이트를 little-endian으로 해석해 `(s0,s1,s2,s3,s4,s5)`의 6개 64비트 lane으로 만든다. 직렬화도 같은 순서의 LE64다.

`ROL64(x,n)`은 64비트 순환좌회전, `ROR64`는 역회전이다. 덧셈은 `mod 2^64`, `^`는 XOR, `&`는 AND다. C의 signed overflow, 64 이상 shift, 정렬이 맞지 않는 포인터 캐스팅에 의존하지 않는다.

각 라운드 인덱스 `r=0..15`, lane 인덱스 `i=0..5`에 대해:

```text
alpha = ((7*i + 3*r) mod 63) + 1
beta  = ((13*i + 5*r) mod 63) + 1

f(a,b,r,i) = ROL64(a,alpha)
           ^ ROL64(b,beta)
           ^ (a & ROL64(b,11))
           ^ ((a+b) mod 2^64)
```

### 3.2 공개 상수

`SHAKE256(input,n)`은 입력 바이트열에 대한 SHAKE256 출력의 첫 `n`바이트다. 각 `r`에서 `j=0,3`의 두 상수를 다음과 같이 정한다.

```text
text = "cw-p384/round-" + decimal(r) + "/lane-" + decimal(j)
RC[r][j] = LE64(SHAKE256(ASCII(text), 8))
IV = SHAKE256(ASCII("CrossWeave/IV"), 16)
```

십진수 문자열에 선행 0, 공백, 개행을 넣지 않는다. 두 도메인 모두 뒤에 NUL을 붙이지 않는다. C 배열을 `RC[16][2]`로 저장하면 두 번째 첨자 0은 규범 `j=0`, 두 번째 첨자 1은 규범 `j=3`이다.

상수 생성 확인값:

- `RC[0][0]`의 64비트 정수값: `0xcab26712b1223857`.
- `RC[0][3]`의 64비트 정수값: `0x52cf70dd96cd3c07`.
- IV 바이트열: `8d65b4d7917d81bbd9803c03a1164043`.

### 3.3 순차 lane 갱신과 재배열

각 라운드는 다음을 순서대로 수행한다. XOR 갱신을 동시에 계산하면 다른 순열이 된다.

```text
for i in (0,2,4,1,3,5):
    s[i] = s[i] ^ f(s[(i+1)%6], s[(i+3)%6], r, i)

s[0] = s[0] ^ RC[r][0]
s[3] = s[3] ^ RC[r][3]

PERM = (2,5,1,4,0,3)
ROT  = (1,7,19,31,43,57)
new_s[i] = ROL64(s[PERM[i]], ROT[i]) for all i
s = new_s
```

마지막 재배열·회전은 마지막 라운드까지 매번 수행한다. `new_s` 계산은 갱신 전 `s` 전체를 사용한다.

- P12: `r=0..11`.
- P16: `r=0..15`.
- 연구용 `P_n`: `r=0..n-1`, `n=0..16`. `P_0`는 항등이다. 상수·라운드 인덱스를 다시 시작하거나 별도 도메인을 쓰지 않는다.

연구용 역라운드는 `old_s[PERM[i]]=ROR64(new_s[i],ROT[i])`로 재배열을 취소하고 상수 XOR를 제거한 뒤 `(5,3,1,4,2,0)` 순서로 같은 XOR 갱신을 취소한다. 여러 라운드를 되돌릴 때는 라운드 인덱스도 역순이다.

## 4. 규범 AEAD

### 4.1 입력과 초기화

| 항목 | 크기·규칙 |
| --- | --- |
| 비밀키 | 정확히 16바이트 |
| Nonce | 정확히 16바이트; 같은 키 아래 암호화 호출마다 고유 |
| 인증 태그 | 정확히 16바이트; 절단 태그 미지원 |
| state / rate / capacity | 48 / 16 / 32바이트 |
| AD, 평문 또는 암호문 | 각각 0 이상 `2^24`바이트 이하 |
| 암호문 길이 | 평문 길이와 동일; 태그는 별도 버퍼 |

```text
S = P16(nonce[16] || key[16] || IV[16])
S[16:32] ^= key[16]
```

이하 `S`는 48바이트 배열이다. 배열 구간은 시작 포함·끝 제외이며 XOR는 바이트별 연산이다. 순열 호출 시에는 3절의 LE64 규칙으로 변환한다. `S[47]`은 마지막 바이트다.

`2^24`는 초기 구현의 입력 상한이지, 키당 총 처리량이나 안전한 호출 수에 대한 보안 한계가 아니다. 고유 nonce 생성·수명 관리·중복 방지는 호출자 책임이다. 복호화 API는 같은 패킷을 다시 받았는지 검사하지 않으며 재전송 방지 기능을 제공하지 않는다.

### 4.2 AD 흡수

각 16바이트 완전 AD 블록마다:

```text
S[0:16] ^= ad_block
S[47] ^= 0x11
S = P12(S)
```

완전 블록을 모두 처리한 뒤 잔여 `tail` 길이를 `a`라 하면 `0 <= a < 16`이며:

```text
S[0:a] ^= tail[0:a]
S[a] ^= 0x80
S[47] ^= 0x12
S = P12(S)
```

AD가 비어 있거나 길이가 16의 배수여도 `a=0`인 마지막 단계를 반드시 한 번 수행한다. **잔여 바이트 XOR를 패딩 전에 수행한다.** 이를 빼는 선택지는 공식 코어에 없다.

### 4.3 메시지 처리

각 16바이트 완전 평문 블록마다:

```text
c = p ^ S[0:16]
S[0:16] = c
S[47] ^= 0x21
S = P12(S)
```

마지막 잔여 평문 길이를 `m`이라 하면 `0 <= m < 16`이며:

```text
c[0:m] = p[0:m] ^ S[0:m]
S[0:m] = c[0:m]
S[m] ^= 0x80
S[47] ^= 0x22
S = P12(S)
```

평문이 비어 있거나 길이가 16의 배수여도 `m=0`인 마지막 단계를 반드시 수행한다.

복호화에서는 `p=c XOR S[0:n]`을 계산한 후 state rate에 **입력 암호문**을 저장한다. 평문을 state에 저장하면 안 된다. 블록별 도메인·패딩·순열 호출은 암호화와 동일하다.

### 4.4 최종화와 인증

```text
S[16:32] ^= key[16]
S[47] ^= 0x31
S = P16(S)
tag[0:16] = S[0:16] ^ key[0:16]
```

복호화는 16바이트 태그 전체를 `CRYPTO_memcmp`로 비교한다. 검증 전에 호출자에게 평문을 쓰거나 콜백·로그로 내보내지 않는다. 내부 임시 결과에만 보관하고 인증 성공 후 한 번에 호출자 출력으로 복사한다. 실패하면 임시 평문과 state를 소거한 뒤 반환한다. 소거가 레지스터·캐시·외부 메모리 복사본까지 완전히 제거한다고 주장하지 않는다.

## 5. 확정 공개 API와 버퍼 계약

### 5.1 헤더

공개 헤더는 `<stddef.h>`, `<stdint.h>`를 포함한다. C++ 호출용 `extern "C"` 가드를 제공하되 C++ 구현을 추가하지 않는다.

```c
#define CROSSWEAVE_KEY_BYTES 16u
#define CROSSWEAVE_NONCE_BYTES 16u
#define CROSSWEAVE_TAG_BYTES 16u
#define CROSSWEAVE_RATE_BYTES 16u
#define CROSSWEAVE_STATE_BYTES 48u
#define CROSSWEAVE_MAX_INPUT_BYTES ((size_t)16777216)

typedef enum {
    CROSSWEAVE_OK = 0,
    CROSSWEAVE_EINVAL = 1,
    CROSSWEAVE_ELENGTH = 2,
    CROSSWEAVE_ECAPACITY = 3,
    CROSSWEAVE_EOVERLAP = 4,
    CROSSWEAVE_ENOMEM = 5,
    CROSSWEAVE_EAUTH = 7
} crossweave_status;

crossweave_status crossweave_p384_12(uint8_t *out, size_t out_capacity,
                     const uint8_t *in, size_t in_len);
crossweave_status crossweave_p384_16(uint8_t *out, size_t out_capacity,
                     const uint8_t *in, size_t in_len);

crossweave_status crossweave_encrypt(
    uint8_t *ciphertext, size_t ciphertext_capacity,
    uint8_t *tag, size_t tag_capacity,
    const uint8_t *plaintext, size_t plaintext_len,
    const uint8_t *ad, size_t ad_len,
    const uint8_t *nonce, size_t nonce_len,
    const uint8_t *key, size_t key_len);

crossweave_status crossweave_decrypt(
    uint8_t *plaintext, size_t plaintext_capacity,
    const uint8_t *ciphertext, size_t ciphertext_len,
    const uint8_t *tag, size_t tag_len,
    const uint8_t *ad, size_t ad_len,
    const uint8_t *nonce, size_t nonce_len,
    const uint8_t *key, size_t key_len);
```

AEAD는 one-shot API로 고정하며 영구 컨텍스트나 streaming API를 추가하지 않는다. P12/P16의 공개 함수는 고정된 완전 호출만 제공한다. 공개 API에는 임의 `rounds`, 중간 state callback, `omit_ad_tail` 같은 옵션이 없다.

### 5.2 인자·길이·오류

1. 정수 길이부터 검사한다. key/nonce 길이는 각각 16, 복호화 tag 길이는 16, 순열 입력 길이는 48이어야 한다. AD와 메시지 길이는 각각 상한 이하여야 한다. 위반은 `CROSSWEAVE_ELENGTH`다.
2. 필요한 출력 길이보다 capacity가 작으면 `CROSSWEAVE_ECAPACITY`다. 순열은 48바이트, 암호화 태그는 16바이트, 데이터 출력은 입력 데이터 길이만 필요하다.
3. key/nonce/tag/순열 입출력 포인터는 NULL일 수 없다. AD는 길이 0일 때 NULL을 허용한다. 메시지 입력은 길이 0일 때 NULL을 허용한다. 데이터 출력 NULL은 필요한 데이터 길이와 capacity가 모두 0일 때만 허용한다. 그 밖의 NULL은 `CROSSWEAVE_EINVAL`다.
4. 아래 overlap 정책을 검사한다. 지원 플랫폼의 `uintptr_t`로 주소 구간을 표현하고 주소+길이 overflow를 먼저 확인한다. 주소범위 표현 불가는 `CROSSWEAVE_EINVAL`, 금지된 겹침은 `CROSSWEAVE_EOVERLAP`이다. 서로 무관한 포인터를 C의 `<`나 포인터 뺄셈으로 비교하지 않는다.
5. 필요한 임시 메모리를 할당한다. 실패는 `CROSSWEAVE_ENOMEM`이며 출력은 그대로 둔다. 길이 0인 메시지는 `malloc(0)`의 구현별 동작에 의존하지 않는다.
6. 유효한 복호화 인자의 태그 불일치는 `CROSSWEAVE_EAUTH`다. 오류 우선순위는 이 순서로 고정하고 여러 오류가 동시에 있는 입력의 테스트도 그 순서를 따른다.

호출자는 길이·capacity에 맞는 살아 있는 객체를 제공해야 한다. 임의의 dangling pointer, 거짓 capacity, 해제된 메모리, 동시에 변경되는 입력의 유효성을 C 라이브러리가 알아낼 수 있다고 약속하지 않는다. 인자 검사로 거부되는 길이에 대해서는 해당 버퍼 내용을 읽지 않는다.

### 5.3 Alias와 출력 원자성

겹침은 capacity 전체가 아니라 **실제 읽거나 쓰는 길이의 구간**으로 판단한다. 길이 0인 구간은 겹침에 포함하지 않는다. 읽기 전용 입력끼리의 겹침은 허용한다.

| 호출 | 허용 | 거부 |
| --- | --- | --- |
| P12/P16 | `out == in`인 정확한 in-place, 또는 비중첩 | 서로 다른 시작 주소의 부분 중첩 |
| 암호화 데이터 | `ciphertext == plaintext`인 정확한 in-place, 또는 비중첩 | 부분 중첩; ciphertext 쓰기 구간과 key·nonce·AD의 겹침 |
| 암호화 태그 | 다른 모든 입력·출력 구간과 비중첩 | tag 16바이트와 plaintext·ciphertext·key·nonce·AD의 모든 겹침 |
| 복호화 데이터 | `plaintext == ciphertext`인 정확한 in-place, 또는 비중첩 | 부분 중첩; plaintext 쓰기 구간과 tag·key·nonce·AD의 겹침 |

예를 들어 데이터 끝 다음 주소에 별도 태그 16바이트를 두는 배치는 두 구간이 겹치지 않으면 허용한다. 데이터 입력이 AD와 겹친 상태에서 in-place 출력을 요청하면 출력과 AD의 겹침 규칙 때문에 거부한다.

모든 API에서 실패 시 호출자 데이터 출력은 바이트 단위로 불변이다. 암호화 실패 시 ciphertext와 tag **둘 다** 불변이어야 한다. 성공 시에도 실제 결과 길이 밖의 여유 capacity는 변경하지 않는다.

순열은 48바이트 지역 버퍼에서 계산한 뒤 출력한다. 암호화·복호화는 모든 입력 검사를 끝낸 후 메시지 길이의 임시 결과 버퍼와 지역 tag/state를 사용한다. 계산 중 실패가 없는 상태까지 끝낸 다음에만 출력에 복사한다. 복호화의 출력 복사는 태그 검증 이후다. 메시지 크기에 비례한 임시 할당 비용은 성능 측정에 포함한다. 키·nonce·AD 등 입력을 저장하거나 소유권을 가져가지 않는다.

## 6. 고정 기준 벡터와 독립 검증

아래 값은 명세 재현용으로 대조한 값이지 외부 인증 벡터가 아니다. 이미 존재하는 감사 결과를 새 저장소 구현의 통과 결과로 보고하지 않는다. 새 C/Python 구현이 이 값과 일치하는지 다시 실행해 확인한다.

### 6.1 SHAKE와 순열

SHAKE256의 빈 입력 64바이트 출력:

```text
46b9dd2b0ba88d13233b3feb743eeb243fcd52ea62b81b82b50c27646ed5762f
d75dc4ddd8c0f200cb05019d67b592f6fc821c49479ab48640292eacb3b7c4be
```

위 두 줄은 개행 없이 연결한 128자리 hex다.

| 항목 | Hex |
| --- | --- |
| P12/P16 입력 | 48바이트 모두 `00` |
| P12 출력 | `f98e26352d066afa483b96a5fad30f0963895e163d529708102e9e8728393b8bb113373987dbf0066981e2fb0ffc2630` |
| P16 출력 | `59e853991a8c3b868074ee51104a750d54ca24a15315468d72233a7ed2126b5110b0ef086692e1cc7ba01d0648b15c8f` |

### 6.2 빈 AD·메시지

| 항목 | Hex |
| --- | --- |
| key | `f38f855b4280efb6c827a2361a03979e` |
| nonce | `00000000000000000000000000000000` |
| AD, plaintext, ciphertext | 모두 빈 바이트열 |
| tag | `7c7d20f684fe8f6d80ae7d20c78cc3cf` |

### 6.3 완전 블록과 잔여 블록을 함께 지나는 벡터

| 항목 | Hex |
| --- | --- |
| key | `00000000000000000000000000000000` |
| nonce | `000102030405060708090a0b0c0d0e0f` |
| AD | `000102030405060708090a0b0c0d0e0f10` |
| plaintext | `000102030405060708090a0b0c0d0e0f10` |
| ciphertext | `d9284e96da9b49763c268a2abc39abf2c0` |
| tag | `c1157d9abecbade2ca62f2611adc0c4a` |

### 6.4 테스트 구성

- `tests/vectors.json`은 고정 기대값을 추적한다. 테스트 실행 때 C 코어 출력으로 기대값을 덮어쓰지 않는다.
- 독립 oracle은 임의 48바이트 상태의 prefix 0..16, 역변환, AEAD를 제공한다. 테스트 전용 API에서 C 중간값과 대조한다.
- 순열 대조: 고정 4개 상태(`00`, `ff`, 증가 바이트, 반복 `80`)와 결정적 1,000개 상태에서 P12/P16을 대조하고 양방향 역변환을 확인한다. 별도 80개 상태에서 17개 prefix를 대조한다.
- AEAD 대조: AD/메시지 길이 집합 `{0,1,15,16,17,31,32,33,255,256,257,1024}`의 144개 조합과 결정적 256개 추가 사례를 확인한다. 실제 최대 길이 `2^24`의 유효 입력도 별도 C 테스트로 처리한다. 대형 입력을 Python oracle로 전부 처리하는 것을 기본 CI 조건으로 삼지 않는다.
- 테스트 입력 생성은 `SHAKE256(ASCII("CrossWeave/tests/") || ASCII(label) || 0x00 || LE64(index), n)`의 앞 `n`바이트로 고정한다. label은 `permutation`, `prefix`, `key`, `ad`, `message`, `lengths`로 분리한다. AEAD nonce는 사례 index의 LE128이며 같은 fixture 생성에서 중복하지 않는다.
- 추가 길이 사례의 `lengths` 출력 첫 두 LE32 값을 각각 `mod 513`, `mod 1025`로 매핑한다. 키·AD·메시지의 label/index는 결과 JSON에 남긴다.
- 변조 fixture는 key `00..0f`, nonce `10..1f`, AD 길이 33의 증가 바이트, 메시지 길이 65의 증가 바이트다. key·nonce·AD·ciphertext·tag의 각 비트를 단독 반전하고 인증 실패 및 출력 불변을 확인한다. 이 한 fixture의 통과를 모든 위조에 대한 증명으로 쓰지 않는다.
- 부정 테스트는 짧거나 긴 key/nonce/tag, 상한 초과, 작은 출력 용량, NULL, 정확한 in-place, 양방향 부분 overlap, 출력 간·비밀 입력과의 alias, 할당 실패를 포함한다. 테스트용 내부 할당 실패 주입을 사용하며 이를 공개 사용자 hook으로 노출하지 않는다.

`check-differential`은 여기서 **독립 C/Python 구현 결과 대조**를 뜻한다. 7절의 차분 암호분석과 다른 작업이다.

## 12. 표준과 라이브러리 참고

- [NIST FIPS 202](https://csrc.nist.gov/pubs/fips/202/final): SHAKE256의 표준 정의.
- [OpenSSL 3 EVP digest API](https://docs.openssl.org/3.0/man3/EVP_DigestInit/): SHAKE256과 XOF 출력 호출 방식.
- [RFC 5116](https://www.rfc-editor.org/rfc/rfc5116): AEAD 인터페이스와 nonce·인증 실패의 기본 개념.

이 자료들은 표준 부품과 인터페이스를 위한 참고다. CrossWeave 순열·모드의 보안 증명이나 RFC에 등록된 알고리즘이라는 근거가 아니다.
