# 비밀정보의 생명주기와 소거

| 객체 | 소유·유효 기간 | 종료 시 처리 |
| --- | --- | --- |
| 호출자의 key·nonce·AD·입력·출력 | 호출자 소유; 호출 중 유효 객체 | 라이브러리가 호출자 key를 지우지 않음; 호출자가 수명 관리 |
| AEAD state48byte | validation/할당 성공 후 생성 | 정상·인증 실패의 공통 반환 경로에서 `cw_clean` |
| 지역 tag16byte | final 계산부터 출력/비교까지 | 공통 반환 경로에서 `cw_clean` |
| 임시 결과 nbyte | 메시지 n>0일 때 private heap | 인증 성공 뒤에만 평문 commit; 모든 완료 경로에서 cleanse 후 free |
| 순열 lane·재배열 scratch | private 계산 중 | 규범 C 경로의 `cw_clean` 호출 유지 |
| CPU register·cache·swap·덤프·외부 복사본 | 별도 시스템 경계 | 완전 소거 검증 안 됨 |

새 `secret_lifecycle`은 기존 모의 allocator 구현만 검사하지 않는다. **생산 `cw_alloc`, `cw_free`, `cw_clean`의 소스 그대로**를 별도 테스트 target에 컴파일한다. 강제 include header로 libc/OpenSSL 선언을 먼저 읽은 뒤 호출 지점만 관측 함수로 연결한다. 실제 `OPENSSL_cleanse`를 호출한 후 volatile byte 관측으로0을 확인하고, 실제 free 직전의 임시 heap 전체도0인지 확인한다. 생산 라이브러리는 이 header·hook·별도 archive를 사용하지 않으며 설치하지 않는다.

22길이에서 정상 encrypt/decrypt, 인증 실패, encrypt/decrypt 할당 실패 및 validation 실패의132경로를 검사했다. 메시지0은 할당을 요청하지 않는다. 정상·인증 실패는 임시 결과 해제와 지역 tag/state의 마지막16/48byte wipe를 확인한다. validation/할당 실패는 비밀 state를 만들기 전에 반환하므로 할당 실패 뒤 가짜 wipe 횟수를 요구하지 않는다. 호출자 key·nonce와 실패 출력의 불변성도 대조한다. Release와 Debug ASan/UBSan에서 이 테스트가 통과했다. 로컬 누수 실행 제한은 [메모리 기록](memory_ko.md)과 같다.

GCC14.2 Linux x86-64의 실제 Release `-O3 -DNDEBUG` 생산 object에서 `cw_free`의 `cw_clean` 호출이 `free`보다 앞서고, `cw_clean`의 외부 `OPENSSL_cleanse` 호출이 남아 있음을 objdump로 확인했다. AEAD의 `CRYPTO_memcmp`, `cw_free`, `cw_clean` 참조도 확인했다. 생산 source에서 실제 비밀 key/state/평문을 로그·callback·오류 메시지로 출력하는 경로를 발견하지 않았다. [검증기](../../tests/formal/check_cleanup.py)와 [근거](../../research/results/validation/secret-lifecycle-assurance.json)는 object call-site와 원본 source hash를 기록한다.

이는 관측한 유한 경로와 선택된 최적화 object의 검증이다. 모든 컴파일러·CPU의 소거나 register/cache 제거를 증명하지 않는다. OpenSSL cleanse 자체와 실행 시스템은 신뢰 경계다. Rust/Python 참조 구현의 임시 객체 소거는 보장하지 않는다. 테스트 입력과 키는 합성 fixture만 사용했다.

```sh
cmake --build build --target secret_lifecycle
ctest --test-dir build -R '^secret_lifecycle$' --output-on-failure
python tests/formal/check_cleanup.py --build build
```

마지막 명령의 object 검사는 GNU objdump와 ELF object layout을 확인한 Linux 빌드용이다. 다른 플랫폼에서 실행하지 않은 object 감사를 통과로 세지 않는다.
