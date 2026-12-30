# 보안 정리 원문과 적용 전제

원문에서 확인한 정리·정의만 아래에 연결한다. 서지와 실제 검토 범위, author PDF의 SHA256은 [literature-review.json](../../research/results/validation/literature-review.json)에 있다. 이 검토는 새로운 공격 탐색이 아니라 보안 논증의 전제 확인이다.

| 1차 자료 | 확인한 위치 | CrossWeave에 적용 가능한 범위 |
| --- | --- | --- |
| [Shoup,2006](https://www.shoup.net/papers/games.pdf) | §1.1,Lemma1 Difference Lemma | 같은 확률공간에서 Bad 밖의 두 결과가 같으면 확률 차이가 Bad확률 이하라는 일반 원리. 실제 coupling/Bad의 정의와 상계는 별도 의무. |
| [Bertoni·Daemen·Peeters·Van Assche,SAC2011/2012](https://keccak.team/files/SpongeDuplex.pdf),[DOI](https://doi.org/10.1007/978-3-642-28496-0_19) | Algorithm3,Lemmas3/4/7,§5.2 Theorem1 | 정리의 대상은 명시된 SpongeWrap·duplex와 그 framing이다. CrossWeave로의 직접 대입은 하지 않음. |
| [Rogaway,2002](https://web.cs.ucdavis.edu/~rogaway/papers/ad.pdf) | §3;§7 Theorem6 | IND$-CPA와 새 tuple 인증 정의 비교에 사용. encrypt-then-MAC 구성 정리는 별도 encryption/PRF-MAC 가정을 충족하지 않아 차용하지 않음. |
| [McGrew,RFC5116,2008](https://www.rfc-editor.org/rfc/rfc5116.html) | §2.1/2.2/3.1 | AEAD 인터페이스·실패 관측·nonce 사용 조건. 이 문서가 CrossWeave의 안전성을 인증하지는 않음. |
| [Bozhko 편,RFC9771,2025](https://www.rfc-editor.org/rfc/rfc9771.html) | §3/4.2 | 기밀성·무결성 등 용어의 범위를 구별. Informational 분류와 개별 알고리즘 증명은 별개. |

## 정리별 전제 대응

| 전제 | 현재 대응 | 판정 |
| --- | --- | --- |
| Shoup의 공통 확률공간과 Bad 외 동일 결과 | 유한 weighted experiment/event mass 정의는111번에 있음. 실제 게임의 공동 실행과 동일 관측을113–114번에서 다룸 | 아직 security결론 없음 |
| Duplex Theorem1의 Algorithm3·단일 무작위 f | CrossWeave는 key/nonce/IV 초기화, capacity key XOR, 공유 P와 Q∘P, ciphertext feedback 및 별도 domain을 사용 | 원 논문 알고리즘과 같다는 증명 없음 |
| Duplex Lemma7의 실제 입력 매핑 injectivity |108번은 처리 길이/순서/마지막 padding을 증명. 외부 표기의 유일성을 숨은 P입력 비충돌로 바꾸지 않음 | lemma의 전제를 대신하지 못함 |
| 무작위 permutation 가정 | I-Q/I-PQ의 정의에서만 제공. 실제 고정 R에는 선언하지 않음 | 조건부 모델 한정 |
| Rogaway Theorem6의 구성과 분리된 encryption/PRF-MAC 조건 | CrossWeave의 단일 결합 모드는 해당 generic composition과 다름 | 직접 적용 불가 |
| 적응 검증과 재사용 tag | 원문 정리의 query/forgery 모델을 확인하고, 반복 실패를 새 독립 tag로 바꾸지 않음 | 별도 증명 의무 |

태그가128bits라는 이유로 전체 forge확률을2^-128로 놓거나, capacity256의 수를 기존 sponge 공식에 대입하지 않았다. 현재 사용할 수 있는 일반 논증은 공통 표본공간의 difference lemma와 유한 counting/coupling이다. 남은 실제 연결과 Bad항이 해결되지 않은 동안 수치적 전체 보안 한도는 없다.

기밀성의 기본 정의는 IND$-CPA이고 paired LR은 별도 factor2의 corollary다. 원문 authenticity의 최종 한 번의 시도와 이번 qV개 적응 검증 oracle은 구분한다. 초기 균등 key라는 사실을 AEAD 관측 뒤의 조건부 균등 key라고 사용하지 않는다.

## 변수 대응

이후 N_state=2^384는 상태 공간 크기다. 원 duplex 논문의 N_calls는 primitive 호출 횟수이므로 같은 기호로 혼합하지 않는다. 이번 sigma_data는 AD/message의 tail 포함 P12 수, 기존 sigma_all은 그 수에 초기화/최종화2(qE+qV)를 더한 값이다. 전체 기본 P상한 Q=qP+sigma_all=qP+2(qE+qV)+sigma_data다.

Shoup 원문은 web의 author PDF에서 해당 절을 확인했고 직접 파일 다운로드는 HTTP406으로 실패했다. Rogaway와 duplex는 author PDF를 직접 받아 해당 원문 절을 읽었다. 출판사의 duplex 서지는2012,학회/보고서는2011이라는 차이도 기록했다. 확인하지 못한 논문을 읽었다고 쓰거나 존재하지 않는 정리 번호를 만들지 않았다.
