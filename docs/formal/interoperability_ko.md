# C·Python·Rust 기능 상호운용성

규범 P12/P16과 one-shot AEAD를 독립 언어 구현으로 대조한다. 채택 C 코어와 기존 Python equation oracle은 그대로 유지한다. Rust는 C를 호출하지 않고 규범 loop를 사용한다. Python oracle은 불변 공개 RC의 SHAKE 도출만 memoize하며 식·프레이밍·직렬화는 바꾸지 않는다. 이 결과는 기능 호환성 검사이고 암호 강도나 부채널 증거가 아니다.

## 실제 실행 범위

| 항목 | 구현·조합 | 실제 수 |
| --- | --- | --- |
| 순열 입력 | 고정4개 및 SHAKE 결정적256개; P12/P16 | 구현당520개 출력 |
| AEAD 경계 | AD와 메시지 각22길이의 전체 교차; C/Python/Rust | 484사례 |
| 정상 복호화 전체 | origin3개 × destination3개 | 4,356건 |
| 서로 다른 구현 간 복호화 | origin/destination이 다른6조합 | 2,904건 |
| 자기 구현 복호화 | 같은 구현3조합 | 1,452건 |
| 수정 tag 거부 | 각 사례에서 세 구현 | 1,452건 |
| 입력 상한 초과 | AD/메시지 각각2^24+1; Python API 및 C/Rust adapter | 구현당2사례 |
| binary adapter 형식 오류 | 잘린 입력·불필요한 꼬리 등 | C/Rust 각각5사례 |
| 실제 지원 상한 | (MAX−1,0), (MAX,0), (0,MAX−1), (0,MAX), (MAX−1,MAX−1), (MAX,MAX) | C/Rust 각6사례 encrypt/decrypt |

기본22길이는 `0,1,7,8,15,16,17,31,32,33,63,64,65,127,128,129,255,256,257,1023,1024,1025`다. MAX=16,777,216byte다. 두 길이는 각각의 AD·message 길이이며 실제 전량을 생성해 처리한다. 상한을 낮춰 검사한 결과가 아니다. 상한 초과 검사는 입력을 읽기 전 거부를 확인한다. C/Rust adapter 자체의 길이 guard와 실제 공개 C API의 검사는 구분하며, 후자는 별도 API 계약 검사에서 수행한다.

Python의 최대 결합 입력 전체 검사는 시도했으나 완료 전에 중단했다. 이 환경에서32KiB 결합 암호화가1.13158초였고, 동일 oracle로 MAX/ MAX 암복호화의 단순 규모 추정은 약2,318초다. 상한 전체의 Python 결과를 통과로 기록하지 않는다. Python의 실제 완료 범위는 위484사례 및 상한 초과 거부다. 상한 전체의 기능 일치는 C/Rust로 확인한다. 선택적인 `--maximum-python`은 긴 실행용이며 본 기록에서 성공한 옵션이 아니다.

## 재현

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON
cmake --build build --target interop_runner --parallel 2
cargo build --manifest-path reference/rust/Cargo.toml --release --locked --offline
python tests/formal/check_interoperability.py \
  --c-runner build/interop_runner \
  --rust-runner reference/rust/target/release/crossweave-reference \
  --maximum --output /tmp/interop.json
```

Rust1.85.1을 PATH에 둔다. Windows runner는 `.exe` 파일을 지정한다. CI 기본 matrix는 짧은 경계 검증이고 Linux의 별도 상한 단계가 C/Rust 실제 MAX를 검사한다. [원시 집계](../../research/results/validation/three-language-interoperability.json)는 결정적 도메인, 출력 해시, 사례별 실제 실행 구현과 경과 시간을 기록한다. 고정 KAT 검사는 [별도 기록](../../research/results/validation/independent-rust-reference.json)에 있으며 새로 생성하거나 덮어쓰지 않는다.

## 집계 용어 보정

기존 `cross_implementation_decryptions=4356`은 9개 origin/destination 조합 전체를 뜻하는 legacy 필드다. 자기 구현 3조합도 포함했다. 값과 원래 로그는 보존하고 `legacy_cross_count_includes_self=true`, `total_origin_destination_decryptions=4356`, `distinct_implementation_decryptions=2904`, `same_implementation_decryptions=1452`로 구분한다. 서로 다른 구현 간 검증 수는 484×6=2904이며 총 484×9=4356과 구별한다. 새로운 검사 수를 추가한 결과가 아니라 기존 실제 실행의 용어·분류 보정이다.
