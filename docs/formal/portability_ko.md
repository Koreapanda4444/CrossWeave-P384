# 이식성과 외부 소비자

이 단계는 Linux x86-64의 실제 local 실행과 이후 원격 CI 결과를 구분한다. C11 공개 헤더를 다른 헤더 없이 사용해 compiler가 해석하는지 검사하고, Debug/Release 전체 CTest에서 KAT·독립 reference·API·메모리·동시 호출·설치 소비자를 확인한다.

설치 검사는 생성한 prefix를 이동한 뒤 원본 source/build 경로 밖의 별도 소비자에서 `find_package(CrossWeaveP384 CONFIG REQUIRED)`와 `CrossWeaveP384::crossweave`를 사용한다. 설치 파일은 공개 header 하나, archive 하나와 CMake package 파일뿐인지 검사한다. 실패 주입·lifecycle observer·interop adapter·Rust·Lean·연구 도구가 설치에 섞이면 거부한다.

라이브러리 전용 빌드는 Python 탐색을 차단하고 Python·Cargo·Rust·Lean·Lake 실행을 exit99 shim으로 막는다. 연구 관련 실제 CMake 옵션을 모두 OFF로 지정한다. 그래도 C 라이브러리 빌드·설치·재배치 소비자가 동작해야 한다. 따라서 추가 참조 구현과 형식 증명 도구는 공개 설치의 의존성이 아니다. 검증 harness 자체에서 사용하는 Python과 설치물의 의존성을 구분한다.

Clang local 실행은 Zig0.13.0 배포의 Clang18.1.6을 x86_64-linux-gnu로 사용한다. 원래 있던 오래된 compiler wrapper는 실행 파일이 없어 사용할 수 없었다. 새 배포의 실제 version과 binary hash를 기록했다. GNU target, multiarch OpenSSL include와 CMake의 지원되지 않는 linker 진단 flag를 조정한 외부 adapter만 사용하며 생산 C를 바꾸지 않았다. 이 준비 중의 실패는 라이브러리의 기능 실패나 통과로 세지 않는다.

[실행 matrix](../../research/results/validation/platform-consumer-validation.json)는 실제 compiler/profile별 test 수와 로그를 제공한다. Windows MSVC, macOS Clang 및 다른 아키텍처는 local에서 실행하지 않았다. 이들의 실제 검증은 별도 GitHub Actions 실행과 job 결과로 연결하며, 실행 전에는 지원 검증 완료로 표시하지 않는다. GitHub의 [runner 목록](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)에서 제공되는 Linux ARM64를 후속 CI에 포함한다.

```sh
python tests/formal/check_portability.py \
  --compiler GCC=/path/to/gcc --compiler Clang=/path/to/clang \
  --build-root build-portability --output /tmp/platforms.json
```

이 local matrix 검증기는 Unix compiler flag를 사용한다. Windows는 CMake/MSVC 경로의 같은 CTest·설치 소비자 검사를 사용한다. compiler와 OpenSSL version이 다른 결과를 동일한 machine-code 검토나 과거 성능 측정으로 혼합하지 않는다.
