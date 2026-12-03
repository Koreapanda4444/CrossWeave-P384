# 2차 연구61–65: 생성 코드·시간·전체 API 비용

## 61번: 실제 생성 코드 검토

Linux x86-64 Release GCC14.2와 Zig0.17.1 번들의 Clang22.1.8로 실제 archive를 빌드하고
objdump -dr를 수집했다. Clang은 해당 번들의 기본 host target이며 자동 SIMD 명령도
관측됐다. 두 compiler의 코드나 성능을 동일 target 최적화라고 가정하지 않는다.
compiler launcher·옵션·archive/assembly hash·선정 함수의 branch/call relocation은
compiled-code.json에, 전체 disassembly는 각 build/phase2-disassembly.txt에 있다.

cw_local의 a,b 연산은 레지스터의 add/xor/and/rotate였고 조건분기나 a,b 기반 주소가
없었다. GCC의 회전량 계산에는 공개 r,i의 상수 나눗셈용 곱셈이 남아 있었다.
round의 RC 주소·lane 재배열은 공개 r/index에 의존했다. 초기/최종 key XOR는 고정
위치이며 AEAD의 길이·경계·alias·할당 검사 분기는 공개 metadata다.
복호화의 CRYPTO_memcmp 호출 후 분기는 공개된 인증 성공 여부에 해당하며, 평문
복사는 성공 때만 수행한다. 실패 경로도 tmp/local_tag/state의 정리 호출을 유지했다.
OPENSSL_cleanse·CRYPTO_memcmp의 실제 외부 심볼 참조를 두 빌드에서 확인했다.

검토는 선정 함수와 호출 경계에 한정한다. 외부 libcrypto 내부·OS·microarchitecture·
Windows/macOS 생성 코드는 형식 검증하지 않았다. 소스에 if가 적다는 사실이나
이번 branch/address 검토를 전체 구현의 상수시간 증명으로 표현하지 않는다.

```sh
python research/phase2/compiled_review.py --builds build-continue build-clang --output build-continue/review-new.json
```
