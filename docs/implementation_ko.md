# 구현과 책임 경계

`src/crossweave_p384.c`는 채택된 공개 고정 라운드 P12/P16과 내부 범용 라운드 경로를 구현한다. `crossweave_aead.c`는 프레이밍·흡수·ciphertext feedback·인증을, 나머지 `crossweave_*.c`는 상수·SHAKE·메모리·공개 유틸리티를 담당한다. 작은 메모리·범위 검사 파일은 비밀 소거와 실패 주입의 경계를 공유하므로 유지한다.

설치 헤더는 `include/crossweave.h` 하나다. 공개 순열은 고정 P12/P16이며 연구용 start/count·내부 전이 함수는 내부 헤더와 별도 worker에만 있다. 공개 AEAD의 인자·중첩·원자성은 [API](api_ko.md)에 명시한다. 전역 가변 scratch나 실험 결과를 제품 연산의 상태로 사용하지 않는다.

연구 코드는 `structural`(정확 BV/DAG/CNF·계수·경계), `differential`(입력 후보·독립 확인), `algebraic`(carry·고차 관계), `aead`(게임·프레이밍·전이), `performance`(동결 후보·비용·측정)로 배치한다. `common`은 결정적 입력·통계·출처·실행 예산, `experiments`는 등록을 선택하는 실행기, `evidence`는 저장 자료의 독립 재생과 무결성 확인을 담당한다.

정확 모델과 구조 모델은 같은 permutation/campaign worker를 재사용한다. qualified Python import를 사용해 서로 다른 모델이 같은 이름의 `model`/`evidence` 모듈로 충돌하지 않는다. 상위 연구 실행기는 이전처럼 module 이름 충돌을 피하기 위한 별도 Python 프로세스를 만들 필요 없이 저장된 순열 결과를 직접 읽는다. solver의 자원 격리용 자식 프로세스는 유지한다.

기본 `crossweave`에는 연구 candidate나 Z3가 링크되지 않는다. `CRYPTO_BUILD_EXACT_RESEARCH`와 `CRYPTO_BUILD_STRUCTURAL_RESEARCH`는 각각 opt-in이다. `CRYPTO_BUILD_SCALAR_CANDIDATE`는 기각된 scalar 비교본, `CRYPTO_BUILD_FIXED_ROUND_REFERENCE`는 채택본과 동결된 이전 구현을 비교하는 전용 target이다. 어떤 옵션도 생산 target의 소스를 교체하지 않는다.

C11·OpenSSL 3·CMake 3.20 이상을 사용한다. install/export는 `CrossWeaveP384::crossweave`를 제공하고 외부 소비자는 Python·solver 없이 OpenSSL 의존성을 찾는다. 기존 include/lib 경로 지정도 지원한다. [검증](validation_ko.md)에 기본/연구/설치 경계를 확인하는 명령을 둔다.
