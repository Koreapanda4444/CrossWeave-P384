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

## 62번: 고정 공개 입력의 유한 timing 관측

측정 전에 timing_manifest.json에 두 class 실험, 각2^20관측·150초, 전체300초,
seed·512warmup·비절삭 Welch/Welford·단일 실행·CPU 선택 규칙을 동결했다.
고정 nonce/AD32/message16에서 zero-vs-random key를 비교하고, 별도 실험은 모두 실패하는
태그의 첫byte와 마지막byte 불일치를 비교했다. 유효/무효 응답 시간 차이를 비밀 누출로
세지 않았다. class 준비는 timed call 밖이며 준비 경로의 history 영향도 제한이다.

각각1,048,576관측, 총2,097,152개를6.924초에 완료했다. Welch t는 각각
-1.101985594, -1.036932172로 사전 진단 임계 |t|>4.5의 신호를 찾지 못했다.
원시 시간 대신 class n/mean/variance를 저장했다. 이 한 번의 공유 가상 호스트 관측은
상수시간 증명이 아니다. scheduler/cache/frequency 제어 한계와 실제 CPU affinity·
governor·binary hash를 timing-baseline.json에 남겼다. 성공을 위해 다시 측정하지 않았다.

방법 비교는 Reparaz 등 [S7]의 fixed-vs-random 및 저자 도구의 Welch 접근을 참조했다.
이번 코드는 자체 작성한 비절삭 online 측정이며 dudect 실행/전체 통계 구현과 동등하다고
주장하지 않는다. 논문 PDF 직접 열기는 이 환경에서 실패했고 검색 인덱스의 첫 방법 설명과
저자 저장소를 대조했다. 외부 dudect 코드·binary는 포함하거나 실행하지 않았다.

```sh
cmake --build build-continue --target phase2_timing
python research/phase2/timing_run.py --build-dir build-continue --output build-continue/timing-new.json
```

[S7]: https://eprint.iacr.org/2016/1123
[S7-code]: https://github.com/oreparaz/dudect

## 63번: 전체 AEAD 호출 비용

GNU linker의 전용 wrapper target에서 실제 공개 AEAD 호출을 계측했다. AD32와
메시지16/1024/16384/1048576B의 암호화·정상 복호화8조건 모두
P12=floor(a/16)+floor(m/16)+2, P16=2와 일치했다.1MiB의 P12는65,540회다.
각 호출의 allocation1회·validation1회, 정리/free 호출과 정상 출력도 확인했다.

inclusive 순열 구간은 총 계측 시간의 약84–98%였다. 이 구간은 word 직렬화·round·
내부 정리를 포함한다. cw_clean timer는 순열 timer 안에도 포함되므로 합산 비율로
해석하지 않는다. 계측 clock 자체의 큰 overhead 때문에 이 비율을 원래 성능의 정확한
profiler 비율로 발행하지 않는다. 흡수/feedback·출력 복사와 검증·할당은 전체 API에
포함했고, inlined byte↔word/흡수/복사의 개별 원가까지 분리하지 못한 한계를 명시한다.

생성 코드에서 확인한 공개 r,i 회전량의 반복 modulo 계산을 scalar 후보의 근거로
선택한다. 다음 단계에서는 의미를 유지한 공개 schedule table 후보 하나만 검토한다.
기존에 기각한 LE64 블록 경로를 다시 채택 후보로 사용하지 않는다.

```sh
cmake --build build-continue --target phase2_profile
python research/phase2/profile_run.py --build-dir build-continue --output build-continue/profile-new.json
```

## 64번: 공개 회전 schedule 후보

후보 하나는 cw_local의 alpha/beta를 동일한 (r,i) 공식으로 미리 계산한16×6의
공개 uint8 schedule로 대체한다. 상태/key 값은 table index에 쓰지 않는다.
AND·modulo add·rotate·순차 갱신·RC·API·정리/오류 원자성은 그대로다.
scalar_candidate.c는 연구 전용이며 CRYPTO_BUILD_SCALAR_CANDIDATE 기본값 OFF다.
기본 생산 경로는 아직 변경하지 않았다. candidate worker의1,176개 상태/구간/역변환을
C/Python/Z3와 대조했고799개 인자/overlap/우선순위/실패 불변성 검사도 통과했다.

측정 전에 performance_manifest.json에9 ABBA block·8조건·20,000회 paired bootstrap99,
같은 block index를 조건 전체에 재표집하는 방식·seed·timer/warmup/nonce/checksum을
동결했다. 전체 throughput 비율 기하평균99% 하한≥1.05, 모든 조건 하한≥0.97,
객체 text 비율≤2를 검토한다. 최종 정확성·sanitizer와 새 측정이 끝나기 전에는
후보를 기본 경로로 승격하지 않는다. 불확실하면 기존 코어를 유지한다.

## 65번: 전체 검증·새 확인 측정·기각

후보를 격리된 source 사본의 실제 p384 코어로 교체해 전체 Release34/34와
ASan/UBSan34/34, 순열13,472·AEAD400 대조를 통과했다. 기본 LSan은 이 환경의
ptrace 제한으로 제외했다. 원래 저장소의 코어·벡터·공개 API는 수정하지 않았다.

첫9 ABBA block은 마지막 sanitizer 검증 부하와 잠깐 겹쳐 예비 기록으로 보존했다.
측정값을 열기 전에 같은 후보·규칙의 확인 실행1회를 결정했고 선택 근거를
performance_confirmation_note.md에 남겼다. 이후 부하가 종료된 새9 ABBA block만
채택 판단에 사용했다. 둘 중 더 좋은 값을 고르지 않았고 합계 측정은
386.742초로 후보900초 한도 안이다.

확인 기하평균 비율은 1.067009, paired-bootstrap99% 구간은
[1.019138, 1.105638]였다. 하한이
1.05에 못 미쳐 사전 규칙에 따라 기각하고 기존 생산 코어를 유지했다. 일부 표본의
속도 향상을 무시한 것이 아니라 불확실성 때문에5% 이상의 확실한 개선을 주장하지
않는 결정이다.8조건의 block 비율/분산/구간·전체144회 원시 invocation·객체 크기를
확인 JSON에 보존했다. 후보는 기본OFF 연구 target으로 남긴다.

같은 AD32·4크기의 OpenSSL AES-128-GCM/ChaCha20-Poly1305 전체 API8조건도
실제로 측정했다. 키/nonce 길이·가속/dispatch·provider 최적화 차이가 있으므로
순수 수식의 상대 우수성이나 다른 CPU의 성능으로 해석하지 않는다.
