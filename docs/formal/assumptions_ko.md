# 형식 검증의 신뢰 경계

`lean-toolchain`은 Lean4.19.0으로 고정되어 있다. 외부 Lean 패키지는 없고 배포본의 Init/Std를 사용한다. `tests/formal/check_proofs.py`는 `.lake`를 제외한 소스를 임시 디렉터리에 복사하여 전체 빌드, 모델 KAT 실행, 모든 공개 정리의 `#print axioms`를 다시 수행한다. 프로젝트의 미완성 증명과 추가 공리·unsafe trust extension을 거부한다. 누락된 정리나 허용 목록 밖의 전이 공리가 있으면 실패한다.

허용된 전이 신뢰 집합은 `propext`, `Classical.choice`, `Quot.sound`, `Lean.ofReduceBool`다. 앞의 세 항목은 Lean 표준 논리다. `Lean.ofReduceBool`은 Std의 `bv_decide`가 생성한 LRAT 인증서를 native boolean checker로 검증하는 경로에서 사용된다. 따라서 모든 정리가 오직 커널의 일반 reduction만으로 검증되었다고 표현하지 않는다. serialization 보조정리의 해당 의존성은 이후 정리에도 전이한다. 96개 고정 round scalar 정리 자체의 신뢰 집합은 표준 논리 `propext, Quot.sound`다.

8개 private byte 추출 보조정리는 공개 serialization 정리의 의존성을 통해 검사된다. 공개 정리 수와 private helper 수를 합치거나, KAT 개수를 정리 개수로 더하지 않는다. 공개 정리의 전체 이름·파일 해시·전이 공리·빌드 로그는 [감사 기록](../../research/results/validation/formal-assumption-audit.json)에 있다. 미완성 증명, 목표 공리와 unsafe 정의를 의도적으로 삽입하는 세 가지 음성 대조군이 거부되는지도 확인한다.

조건부 기밀성/인증의 전체 adaptive probability game, ghost history와 공통 table coupling은 수기 증명이다. Lean으로 검증한 counting·fiber·함수 refinement와 구분한다. restricted C source bridge, 실제 포인터/heap 및 컴파일러 대응도 전체 Lean 정리가 아니다. 문헌 정리는 해당 문헌의 가정이 이 구조에 적용되는지 검토한 기록이며, 외부 결과를 추가 공리로 가져오지 않았다. 실제 고정 R의 보안, 작은 β 상계와 물리적 부채널 안전성은 이 빌드가 증명하지 않는다.

```sh
python tests/formal/check_refinement.py
python tests/formal/check_proofs.py --output /tmp/formal-audit.json
```

두 번째 명령은 PATH의 `lake`를 사용한다. 설치 경로가 별도라면 `--lake /absolute/path/to/lake`를 지정한다. 실제 검증된 toolchain 배포와 해시는 [출처 기록](../../research/results/validation/toolchain-provenance.json)에서 확인할 수 있다.
