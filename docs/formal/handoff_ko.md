# CrossWeave-P384 연구 인계와 최종 검증

연구 결과 판정은 **COMPLETED_WITH_LIMITATIONS**다. 기능·구현 검증과 확보한 증명은 통과했지만 작은 beta 상계·실제 고정 R로의 환원·전체 적응적 게임 기계화 등이 남아 있다. 최종 전달 완료는 이 문서를 도입한 실제 마감 commit의7개 검증 job이 모두 성공한 뒤 최종 사용자 보고에서 확정한다. 그 gate가 실패하면 전달 상태는 INCOMPLETE다. 확인 전에 성공한 것으로 세지 않는다.

## 기준과 이력

- 저장소: https://github.com/Koreapanda4444/CrossWeave-P384
- 연구 시작/배치 기준: `fe56c880a16901ec0fed3b31a1cfe7fe0ffc0278`; 시작 실제 commit 수112개.
- 원본 source catalog 기준: `717abbd51ea366f1ab729b5e1395286a8947699e`.
- 새 checkout의 최종 검증 대상: `7a657efb6f81f6df266299d65e8fcd0c3a6ee521`.
- 계획28단계·추가 수정3개·최종 수정 포함 실제 추가31개·전체143개. 논리128번 commit까지142개이며 집계 용어 수정 commit1개를 더했다. 마지막 수는 push 뒤 실제 Git으로 확인한다.
- 논리128번의 SHA는 `75c461ff48f7624214ea144bde1723b5f4de59b0`이다. 이 문서를 마지막 수정한 commit의 자기 SHA는 넣지 않는다. `git log -1 --format=%H -- docs/formal/handoff_ko.md`와 최종 사용자 보고의 실제 SHA로 확인한다.
- 매 commit 직후 main을 한 번씩 갱신했다. history rewrite·force push·branch 삭제·archive·임의 release는 수행하지 않았다.

## 실제 최종 검증

- 별도 깨끗한 detached checkout에서 GCC14.2·OpenSSL3.5.10·Python3.12.16·CMake4.5.1·Rust1.85.1·Lean4.19.0으로 실행했다.
- C Release/Debug 각각30/30. 새 Release/Debug ASan·UBSan 각각30/30. 설치·재배치·독립 소비자·library-only의 추가 도구 거부 검사 포함.
- Lean 새 캐시 전체 빌드, 공개229개·private8개, KAT8+2, 전이 공리 및 음성 대조3개 통과.
- C/Python/Rust 경계484사례·전체 복호화4356건(서로 다른 구현2904·자기1452)·수정 tag 거부1452건·구현당 순열520출력. Rust 고정 AEAD146개는 별도 KAT 근거다.
- C/Rust 실제 상한 및 MAX−1의 단독·결합6조합 암복호화 통과. Python 최대 전체 실행은 미완료이며 통과로 세지 않는다.
- 실제 소거 wrapper132경로·선택된 최적화 cleanup/dataflow·원본 bytes·주장·문서·이력 정합성 통과.
- 로컬 LSan은 ptrace 제약으로 미지원이다. 원격은 의도적 누수 대조군을 포함해 실제 누수 검사 활성화로30/30을 통과했다.

상세 원시 기록과 버전은 [마감 검증 JSON](../../research/results/validation/closing-verification.json), [C native](../../research/results/validation/closing-native.json), [메모리](../../research/results/validation/closing-memory.json), [증명](../../research/results/validation/closing-proofs.json), [3언어](../../research/results/validation/closing-interoperability.json), [상한](../../research/results/validation/closing-maximum-inputs.json)에 있다.

## 실제 CI와 미실행의 구분

[초기 통합 성공](https://github.com/Koreapanda4444/CrossWeave-P384/actions/runs/52666623248)과 [검토 후 성공](https://github.com/Koreapanda4444/CrossWeave-P384/actions/runs/52667760572)은 각각7개 job 모두 실제 성공이다. Linux GCC/Clang·ARM64 GCC·macOS ARM64 Clang·Windows MSVC가 Debug/Release와 Rust/interop를 수행했고 formal·sanitizer job도 통과했다. 마지막 commit은 자신의 실제 CI를 추가 확인해야 한다. 원격 job URL과 기록 시점 상태는 마감 JSON에 남긴다.

114~122 중간 commit의 CI 생략과 다음 push로 취소된 중간 실행은 성공으로 세지 않는다. 기존 공격·약점 탐색 캠페인은 재실행하지 않았으며 정의를 수동 workflow로 보존했다. 새 자동 workflow는 기능·형식·메모리·상호운용성 검증이다.

## 작업별 실제 commit

| 번호 | 작업 | 실제 결과 | 검증 | SHA | 원격 |
| --- | --- | --- | --- | --- | --- |
|101|기준선 동결|시작 SHA·이력·원본 연결 기록|source·기준선 대조|`676a3d7f4bc8`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/676a3d7f4bc875573971769cc00edcb1ab7a0b4f)|
|102|기존 검증 재현|공개 Release/Debug 각각28/28|KAT·API·설치 재현|`fae08c0022ba`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/fae08c0022baf4a0ec2bc6f072a371cbfb1b46de)|
|103|주장·증명 의무|주장20개와 분류·의존성 등록|근거·분류 검사|`a764d1f213c9`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/a764d1f213c9c6bdb1a5d548e202b4f7e6c6a061)|
|104|규범 형식 모델|typed Word/Vector·AEAD 모델|Lean 빌드·모델 KAT|`5334992bea2e`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/5334992bea2ed74bf3bd931822c2300c909afe56)|
|105|직렬화·word 정확성|공개11·private8 보조정리|모든 입력 Lean 검증|`e2458cf523ba`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/e2458cf523ba8c4ea42ee7fa334b80d6c6a9233a)|
|106|순열 역관계|공개26개 양방향 정리|P12/P16 전단사 검증|`bf7c83aba047`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/bf7c83aba047c0631472ef10ba845068136d286c)|
|107|고정 round 대응|산술 등식96개·제한 C bridge|Lean·상수272byte·음성 대조|`644c8100c1e4`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/644c8100c1e4cd0c9d6be69494b279d42d20f311)|
|108|입력 전이|길이·위치·tail 정리19개|유한 리스트 전체 검증|`f0bb6c10f994`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/f0bb6c10f994bc7e15dee03ddd4249eb63785140)|
|109|정상 암복호화|feedback·round-trip 정리9개|정상 입력 Lean 검증|`8181cc816e97`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/8181cc816e977f35c2c326594549d44c13406fb2)|
|110|오류·출력 계약|추상 계약 정리15개|실제 C 계약 별도 통과|`12c0e7e65561`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/12c0e7e655611cd822e72bce194ffdf18a888d03)|
|111|보안 게임 모델|공유 P16=Q∘P12·정리6개|모델·예산·replay 정의|`0c403bfe5063`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/0c403bfe5063455c3e068ac536caf846b7776eec)|
|112|문헌·가정 검토|원문5종·적용 범위 구분|원문 해당 절 대조|`fc4764b9db21`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/fc4764b9db210fb01508a7d7dfd422469b866b74)|
|113|조건부 기밀성|수기 정리·counting/refinement|beta·실제R 연결 미해결|`c61f11081aea`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/c61f11081aea7a08dfae5121fc342ddf6997d703)|
|114|조건부 인증|tag fiber 등14정리·수기 보안|반복 검증·CCA 연결 범위 명시|`f28e6ee2cc36`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/f28e6ee2cc364ca5a543a0a10713837401de47c1)|
|115|형식 감사|공개229·private8·허용 공리|새 캐시·KAT10·음성 대조3|`ad57f9d26a4d`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/ad57f9d26a4d61d01ca1f1fd9cdc20445023f757)|
|116|보장 범위 확정|증명·조건·미완료 의무 구분|가정 의존·주장 대조|`d8a8953211a5`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/d8a8953211a51a87aaf05503108eb1a72cfc0daa)|
|117|독립 Rust 참조|safe Rust·외부 crate/FFI 없음|Debug/Release·P8·AEAD146|`c3ab896fe783`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/c3ab896fe783fdb7ba8640a92aa53c88521ac395)|
|118|3언어 상호운용|484사례·전체4356·타구현2904·자기1452·거부1452|C/Rust 실제 상한6조합|`ca36ca170f17`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/ca36ca170f17161c94cf04716474045da7020fd9)|
|119|API·메모리|packed704사례·보존9024건|Release29/29·ASan/UBSan29/29|`2a7461b4fe22`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/2a7461b4fe2273bfdc943d72c1b80592d042afa7)|
|120|비밀 생명주기|실제 wrapper·소거132경로|Release·sanitizer·object 확인|`244f81db8160`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/244f81db81608c5c388528b3ea0c614b3f3fa096)|
|121|상수 시간 계약|source7개·공개 제어 검토|음성 대조3·선택 object 확인|`e2c445c95cea`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/e2c445c95cea6f91d7dcb199f5a3280141a7908a)|
|122|이식성·설치|GCC/Clang Debug/Release|각30/30·재배치·도구 차단|`8dddb77ad66d`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/8dddb77ad66d3ee68cbe1cdac4bef04feb4505ee)|
|123|CI 통합|방어 검증7개 job 성공|Linux/ARM64/macOS/Windows|`2cff003d0ed0`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/2cff003d0ed0edb898881e2bf80b5cc4f9b06972)|
|124|근거 정합성|원본201·불변117·live141 보존|hash·주장·문서·이력 검사|`d1d4367f92b6`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/d1d4367f92b6dcb5b1e86a90e3fcf1cee8e6460f)|
|125|최종 내부 검토|별도 process·수기 범위 재검토|외부 전문가 검토 없음 명시|`0a9e908f2d3e`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/0a9e908f2d3ed2997b8543f702b4cb37bcd34de8)|
|126|양언어 보고서|각17절의 독립 기술 보고서|수치·링크·가정 대조|`aa5978eca3e1`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/aa5978eca3e19f401730c45bf775e40053931c88)|
|127|README·탐색|한영 안내·현재 재현 절차|API·링크·license 사실 확인|`7a657efb6f81`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/7a657efb6f81f6df266299d65e8fcd0c3a6ee521)|
|128|마감 검증|새 checkout 전체 검증 완료|push 뒤 실제 마감CI 확인이 인수 조건|`75c461ff48f7`|[commit](https://github.com/Koreapanda4444/CrossWeave-P384/commit/75c461ff48f7624214ea144bde1723b5f4de59b0)|

추가 수정은 별도 commit/push로 기록했다.
- [`7b154ae10ae6f4dcd59a7461211aed3490f43909`](https://github.com/Koreapanda4444/CrossWeave-P384/commit/7b154ae10ae6f4dcd59a7461211aed3490f43909): fix: preserve the historical baseline when recording new validation
- [`61d0fa78eda2f16ca7d3a9c3112dacd054b6aa4e`](https://github.com/Koreapanda4444/CrossWeave-P384/commit/61d0fa78eda2f16ca7d3a9c3112dacd054b6aa4e): fix: record the actual refinement proof assumptions

첫 수정은 새 baseline record와 역사적 파일의 이름 충돌을 복구하고 원래 bytes를 회복했다. 두 번째는 실제 전이 공리와 누락 record를 정정했다. 오류와 복구 이력을 지우지 않았으며 현재 원본 보존을 다시 검증했다.

## 보장과 미해결

기능 모델의 직렬화·전단사·정상 round-trip·추상 transaction과96개 scalar 식은 MACHINE_CHECKED다. 실제 C의 전체 heap/컴파일러 증명이 아니다. 기밀성·인증·검증 포함 기밀성은 이상 순열과 명시한 beta 가정 아래 CONDITIONAL이다. 실제 R의 유용한 정량 보안·키 수명·물리적 누출 저항성과 외부 전문가 검토는 확보하지 못했다. 독립 언어 구현은 제3자 감사나 학술적 신규성의 증거가 아니다. 상용 사용 적합성을 입증하지 않았다. 별도 요청 없이 다음 연구나 release를 시작하지 않는다.

## 재현과 문서

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON
cmake --build build --config Release --parallel 2
ctest --test-dir build -C Release --output-on-failure
python tests/formal/check_rust.py
python tests/formal/check_interoperability.py --c-runner build/interop_runner --rust-runner reference/rust/target/release/crossweave-reference --maximum
python tests/formal/check_proofs.py
python tests/formal/check_memory.py --build-root build-memory
python tests/formal/check_flow.py
python -m research verify
python tests/formal/check_evidence.py
python tests/formal/check_final_review.py
```

고정 Rust/Lean toolchain을 선택한다. Windows 경로와 로컬 ptrace 예외는 [재현 절차](../validation_ko.md)에 있다.

[한국어 보고서](../reports/CrossWeave-P384_Research_Report.ko.md) · [영어 보고서](../reports/CrossWeave-P384_Research_Report.en.md) · [규범 명세](../spec_ko.md) · [형식 증명 원본](../../proofs/CrossWeave.lean) · [주장 목록](claims.json) · [신뢰 경계](assumptions_ko.md) · [근거 연결](evidence_ko.md) · [CI workflow](../../.github/workflows/assurance.yml)

## 마지막 집계 용어 수정

전체 4356건을 엄밀한 타 구현 간 검사와 자기 검사로 구분했다. 실제 호출은 그대로이며 서로 다른 구현2904건·자기1452건이다. 숫자를 바꾸어 raw 로그를 재작성하지 않고 legacy 필드의 의미와 새 분류 필드를 추가했다. 이 수정은 세 번째 별도 fix commit/push이며, 자신의 실제 CI를 마지막으로 확인한다. [집계 보정 근거](../../research/results/validation/decryption-count-correction.json)에 새로운 기본 matrix 실행을 기록한다.
