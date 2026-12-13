# 최종 진행 상태와 재현 근거

1차 계획1–36 구현·검증·인계 기준선 완료. 24번 이식성 수정1개와31번 연구 도구
이식성 수정2개를 별도 fix 커밋으로 기록했다. 1차 종료 당시 main은 새 루트부터39개 실제
커밋으로 구성되며 계획 번호와 총 Git 커밋 수는 다르다. 추가 브랜치는 만들지 않는다.
초기 기존16개 main 이력은 사용자 승인으로 새 이력에서 제외했다.

## 검증 범위

- 기능: 고정 순열/AEAD 벡터, 순열13472개 대조, AEAD400사례,1168비트 변조,
  인자799개,할당실패·실제 AD/메시지 각2^24B·guard·비정렬·동시4스레드800왕복.
- 전체 옵션의 CTest29개. Linux GCC14.2/OpenSSL3.5.7/Python3.12.14에서 Release와
  ASan/UBSan 각29/29 통과. 지역 LSan은 ptrace 제한으로 제외했고 CI의 default LSan과 구분한다.
- 원격 Linux GCC/Clang·Windows MSVC·macOS AppleClang·Linux sanitizer의5개 job을
  실행했다. 24번의 C4996/runner image 문제와31번의 OpenSSL include·Windows binary
  stdin 문제를 실제 실패 로그에서 찾아 수정했다. 수정 후5개 job 통과 기록은
  873f7e6 및9c86cc6의 Actions에 있다. 35번310a05c의5개 CI job에서 benchmark compile/smoke와 전체 회귀가 모두 성공했다.
  최종36번 commit도 동일 workflow의 실제 결과로 확인한다.
- 코드 검토:4개 public API 계약 대조, 생산 전역 mutable state 부재, GCC x86_64의
  소스/생성 코드에서 공개 길이/라운드 분기와 인증 후 memcpy 확인. 다른 CPU/컴파일러의
  전체 상수시간 증명, OpenSSL 내부 기계어/물리 부채널 분석은 미완료다.
- 유한 연구: 국소96위치×256쌍·동시MSB16384쌍,고정40검정,discovery330실험,
  holdout12검정,프레이밍10404쌍,AD누락/nonce중복 대조 완료. 목표 실행량·완료 수·
  생성 입력·core SHA·보정 검정군을 JSON에 남겼다. 전체 trail/hull·모드 보안 증명 등은 미탐색이다.
- 성능: 동일 Release 호스트5표본, P12/P16 및18작업×3알고리즘 전체 암복호화/인증실패,
  임시 payload 상한/객체 크기,키·nonce·가속·분산 차이를 기록했다. 다른 CPU/OS 성능은 미측정이다.
- 34번 LE64 후보는 정확성/연구/sanitizer를 통과했으나 대표 작업이 느려서 규범 대체 절차로
  생산 bytewise 코어를 유지했다. 실제 제목과 재현 도구/소스 지문은 최적화 문서에 있다.

## 재현과 Git 상태 확인

README의 clean configure/build, CTest, check-differential, research-smoke/full,
bench 및 sanitizer 명령을 Git 없는 새 소스 디렉터리에서 실행해 확인했다.
새 디렉터리 Release29/29·ASan/UBSan29/29, 독립대조·smoke/full·56행 benchmark가
모두 완료됐고 Git identity null에서도 core fingerprint와 결과가 일치했다.
예산0/키보드 중단은 이전 complete 파일을 incomplete로 교체하며, 각 연구의
완료 수와 중간 checkpoint를 보존하도록 확인했다. Git 없는 소스
복사본에서는 Git identity가 null이며 실제 C source fingerprint는 계속 기록한다.
최종 로컬/푸시 SHA는 자기참조 문자열을 문서에 고정하지 않고 아래 명령으로 확인한다.

```sh
git rev-parse HEAD
git rev-parse origin/main
git rev-list --count main
git log --reverse --format='%H %s'
```

최종 commit의 실제 원격 CI 상태는
[Actions](https://github.com/Koreapanda4444/CrossWeave-P384/actions/workflows/ci.yml)의
동일 SHA에서 확인한다. 과거 실패·중간 취소를 성공으로 바꾸지 않는다.
36번 완료는 구현·유한 연구·문서 인계 완료이며 암호학적 안전성 승인/상용 인증이 아니다.
후속 작업은 보안 문서의 미탐색과 외부 검토 질문이며 이번 계획의 미구현 기능은 없다.

## 계획과 실제 커밋

각 행은 해당 변경의 로컬 검증과 원격 커밋을 연결한다. 마지막 행은 그 행이
포함된 commit 제목으로 식별하며 나머지 SHA는 다음 변경에서 확정했다.

| 계획 | 원격 SHA | 검증 |
| ---: | --- | --- |
| 1 | `c8eb5d82b167d1b065057f27614ac780d3cdfaae` | 명세 계획 1..36 연속·고정 대상·범위 확인; 빌드 미구현; 기존 원격 보존 |
| 2 | `c16aaf73ccb5b0c647d684417d0c41357fa2f975` | Release clean configure/build; CTest 환경 smoke 1/1; GCC 14.2·OpenSSL 3.5.7·8bit byte·uint64 확인 |
| 3 | `87cee07f693f015f56efb09c87ade55ce0a2ad01` | CTest 2/2; 비정렬 LE64·회전0/1/63/64·주소 overflow·경계 overlap·소거 메모리 확인 |
| 4 | `f1c390502540a3ce7f1a662df7143e9ecb50cd37` | CTest 3/3; SHAKE 빈입력 KAT·15개 Python/OpenSSL 대조; 실제 EVP 초기화/비XOF 종료 실패 경로 확인 |
| 5 | `60b7b82636c09cf94d7e86816fac905832c7beb4` | CTest 5/5; RC32개+IV 272B 전체 배열·생성기·Python/OpenSSL 일치; NUL·잘못된 IV 도메인 음성 대조 |
| 6 | `e1ba9ef06e7e20eab6c161b553a11a5824e03f88` | CTest 6/6; C와 독립된 수식 oracle; P12/P16 고정 KAT·32상태×17prefix 양방향 역변환 1088회 |
| 7 | `1c20ff18a33c981865e6c2cc4d4b96fcea55cbb0` | CTest 7/7; 216개 lane 중간값 C/Python 일치·overflow 입력·동시 갱신 음성 대조 |
| 8 | `b596494af96c801ecd7c3b8f6afc1a0805104885` | CTest 8/8; r0/11/15 중간 상태12개·P12/P16 8개 독립 대조·규범 zero KAT 일치 |
| 9 | `cc15ed4e2ba9c4df49577764d567e1f500e61024` | CTest 9/9; 8상태×17prefix C/Python 정·역변환과 양방향 복원; 역순열은 테스트 target에만 연결 |
| 10 | `944b07e9778b2cd5ce67fcbc2c9ae09211dacf57` | CTest 10/10; zero/ff/증가/80 상태8개 고정 KAT; C·독립 oracle 일치; 테스트 전후 vectors.json 불변 |
| 11 | `3be2a695119bfd8c419f7c65056f9bae772f956a` | CTest 11/11; 공개 P12/P16 KAT·정확한 in-place·양방향 부분 overlap·길이/capacity/NULL/주소overflow·실패/여유영역 불변 |
| 12 | `a3fc25cd335f41097267e402727d25cceaa754cf` | CTest 12/12; 1004상태 P12/P16+80상태×17prefix; C/Python 정·역변환 및 양방향 복원 총13472개 대조 |
| 13 | `6d693d7011a9557fb1a45a250e7a080c7c363e94` | 독립 Python AEAD: 명세 빈/17B KAT·태그 거부·정/역 trace 일치·0/16/32B 빈 최종 블록; 순열 oracle 재통과 |
| 14 | `684b4eba82382d148f0d3e14b4429d7453253e58` | C 초기화·key XOR·AD 0/1/15/16/17/31/32/33B 모든 단계 state 독립 대조; NULL/0 AD 경로·oracle/KAT 회귀 |
| 15 | `18300f00894266659b8c86bd29351e54e532183e` | 64개 AD/메시지 경계쌍 ciphertext·tag·모든 message/final state 독립 대조; C block/whole 복호화 feedback 동등 |
| 16 | `20b0c843cea205bd81a5e8f3d221e4aadfee4ae7` | 공개 encrypt: 빈/17B KAT·비중첩/정확한 in-place·capacity/NULL/overlap 실패의 ciphertext/tag 불변·여유 capacity 보존 |
| 17 | `4d13d70a76a6b3abed8442c38033a3bb99828bdb` | 공개 decrypt: 빈/17B KAT·정확한 in-place·틀린 태그의 평문 미공개와 입력 ciphertext/여유영역 보존; CRYPTO_memcmp 16B 비교 |
| 18 | `bf48c588c9e9dfe3c4c2f40460bb5b0211053999` | 고정 AEAD 146개=경계144+규범2; C/Python 암복호화·in-place·여유 capacity·빈/정배수 tail trace 일치; fixture label/index·nonce 중복없음 |
| 19 | `8691e861fe975280cbde7a3dd12483b336272109` | API 계약799개: 길이/capacity/NULL/주소overflow 우선순위·양방향 partial overlap·모든 output/input alias·읽기 alias 허용·실제 구간 경계·실패시 arena 전체 불변 |
| 20 | `006148f85944d9a57be152fbad4f1c55fbeb2635` | 할당/인증 실패·0/1/16/17/65B·in-place 실패 원자성·malloc(0) 회피·임시/tag/state 소거·할당해제 균형; Release20/20·ASan/UBSan20/20(LSan 환경제약 별도 기록) |
| 21 | `3d6d848a43f997a70d09033fd738d94ff8d1f415` | 고정 fixture1168개 단일 비트 변조; 분리/in-place 출력 불변; tag길이0/15/17 거부 |
| 22 | `c57a92d0da41f243742527996891554cb27787e2` | check-differential: 순열13472대조+AEAD400사례(경계144/추가256); fixture label/index·nonce·길이 JSON 기록·실패 최초차이 진단 |
| 23 | `aa011e4f5d59d6c570b06a3fd5f5aae9a2242b78` | Release23/23·ASan/UBSan23/23(LSan 제외); 실제 AD/메시지 각각2^24B 왕복·guard·비정렬100회·상한초과 접근전거부 |
| 24 | `1219bae0642663899981f68599231e7dfcad495b` | CI YAML 검증; 실제 공식 action v4/v5 SHA와 Windows OpenSSL 경로 확인; 원격 4플랫폼+sanitizer 결과는 게시 후 확인 |
| 24-fix | `873f7e6ef89678287a7f768976847c33915a1704` | Windows C4996은 bounded sscanf 테스트 target에만 표준 CRT 허용; macos15·검증된 Node24 action v6 SHA로 갱신; 이전 CI 실패/취소 보존 |
| 25 | `9d8a4edb06d1d6ace5526a078ace17cfa86fbc21` | CI수정 후 LinuxGCC/Clang·WindowsMSVC·macOSAppleClang·LSan포함sanitizer 5job 성공; API소유권/alias/부채널 문서·GCC x86_64 기계어 검토·4스레드800왕복 |
| 26 | `ce277f795b0072219562b640cc2afd5d2e481b0d` | 의도적 tail XOR 단일누락: AD00→01 치환 수락과 정상코어거부; 1/15/17/31/33B 회귀·각 독립대조1질의·정상/결함 태그분리 |
| 27 | `1dfb414c1fa63833ea7f542c51e71737444fb524` | 96개(r,i) 각256쌍의 두 MSB항등식 C/Python대조; r0/i0 동시MSB16384쌍 지원집합·빈도확인; 독립가정/조건부확률 범위 기록 |
| 28 | `d1309cc2ee820e689b41383004deb6badd7be17b` | 55개 차분·384bit 집계·discovery/holdout 분리·동률규칙·30분상한·중단JSON 구현; C/Python counts·정확이항/Wilson/logp 경계·예산0 재현 검증 |
| 29 | `f0b585096fecb8681af14791baf3f85b0d67cdfa` | 입력bit383→출력bit1 고정가설: rounds2/4/8/12/16×8dataset×16384쌍40검정 완료; Wilson99·정확양측이항·Bonferroni40·underflow logp 기록; 과거11회 강제없음 |
| 30 | `bb9fb443668e5db9a1431443bc31d232565c496f` | AD/M길이0..33 및 독립3×3패턴10404쌍 실제 흡수전/후 state·domain·빈tail 전부대조; 프레임역해독/중복검사·정상코어 nonce재사용 첫블록XOR 대조 |
| 31 | `e0938149d0b8514e33ad69b4f42caadbf54b586c` | research-smoke/full complete(전체예산1800초 중13.30초); 국소96위치·고정40·discovery330·holdout12·프레이밍10404 전량완료; 소스/실행파일지문·가정/범위/미탐색·선정JSON 기록; testingOFF 연구build 확인 |
| 31-fix | `c0892348c650200dbd961a98692cdcc4e7fbc8e5` | 연구 target에서 OpenSSL 헤더를 직접 사용하는 omitted_ad에 명시 OpenSSL::Crypto 연결; Linux 기본 include가 숨긴 macOS/Windows CI 실패 수정 |
| 31-fix2 | `9c86cc61192ec2ae4da9acdb079d8b958f20affc` | Windows CRT text stdin의 CRLF/0x1a 변환으로 raw 연구 stream 단축 발견; 두 binary worker에만 O_BINARY 적용·0..255 byte 회귀 추가 |
| 32 | `c96ef7aecdfc4bf63f188cac53d2fc774afc3fce` | 단조시계·API포함지연·P12/P16·AD0/32/1024×메시지6크기; warmup후5표본·checksum·freshkey/카운터nonce·인증실패시간/출력불변·환경/메모리/객체크기 JSON 실측 |
| 33 | `95452ef18e204302072b5024333d03574824d226` | OpenSSL AES128GCM/ChaCha20Poly1305 전체 AEAD wrapper·KAT/왕복/변조불변/EVP정수상한 통과; 동일18작업×3알고리즘+P12/P16의5표본56행 실측; key/nonce·가속/EVP context 비용 구분 |
| 34 | `f9ae8fd71a30a445eaa911017036228e689b08f9` | LE64후보 Release29/29·ASan/UBSan29/29·full연구 통과했으나 AD32 대표3작업0.94~0.98배로 느림; 명세 대체절차로 bytewise코어 유지·복원후sanitizer29/29·정확후보지문 재현 도구/JSON 기록 |
| 35 | `310a05c54947cff74e147f1085baaea161afadd5` | 동일호스트 최종56행×5표본·중앙값/minmax·CPU/OS/compiler/OpenSSL/가속한계·전체API비용·GNUsize/heap상한 문서화; 과거참고값 분리·최적화거부 원표본 보존; 실제warmup 수 메타데이터 명시·CI benchmark compile/smoke 추가 |
| 36 | `827f068d9854af0bffabc0e515dd632d35449d0b` | 새 Git없는 소스디렉터리에서 configure/build·Release29/29·ASan/UBSan29/29·독립대조·smoke/full·56행bench 재현; Git없는지문·예산0/중단incomplete체크포인트 회귀; README/API/연구/성능/진행표 최종정리; 35번CI5job성공·최종SHA CI 별도확인 |

## 2차 연구 — 현재 실행 범위37–42

기존39개 이력과 규범 사양·공개 API·고정 벡터를 유지한다. 2차 전체 계획은37–68이며
첫 구간은37–42였으며 이번 연속 작업은43–68까지 구현·유한 실행·인계를 완료했다. 원격 HEAD는1차 출발 SHA와 일치했다.
1차 관측 인용과 새 실행·정확식 인증을 구분한다. 아직 완료되지 않은 계획은 완료로 세지 않는다.

| 계획 | 원격 SHA | 검증 |
| ---: | --- | --- |
| 37 | `651f43064812a3d29821683b71ff4004b1396b80` | 출발827f068·기존39개 이력 확인;37–68 연속성·규범/공개헤더/벡터/코어지문 보존·현재범위37–42 기록 |
| 38 | `dcc74eebde2f4318a838434f562dbbee45d9ed26` | Release·ASan/UBSan 각각29/29; 순열13,472·AEAD400 대조, 연구/벤치 smoke; LSan ptrace 제한 별도 기록 |
| 39 | `8b32139587a508d153868c2965346a02c55e97a7` | 정확 BV64 모델·원래 구간/역변환·private C runner; C/Python/Z3 1,176건과 RC32개 대조, 기본 옵션 OFF |
| 40 | `2ccbfc622f841a3350247d3a86b673d1aeb29bb0` | 96개 공유 BV64 항등식 UNSAT; 경계3,456쌍; carry8조건×32,768 완전 열거와 DP 일치·독립 곱 반례 |
| 41 | `51a2fc1ed3b759067f790bb5e085879642f0b41d` | 실제 상태쌍5질의: SAT3·UNSAT1·P16 timeout1; SMT-LIB와 witness 보존, C/Python 재생·손상5종 거부 |
| 41-수정 | `eb437acf85e7d7d11426fd52117071383769fa82` | SMT-LIB 미지원 메모리 옵션 수정; 저장파일 파싱·4질의 독립 재실행 및 전체 witness 재검증 |
| 42 | `def8671f94d66e53643405e080a17a91fe2f4f05` | P2 비트 경로4개 UNSAT·8 carry 조건 동일 정확 분수·희귀2경로 C/Python/Z3 재생; 최종Release33/33·새 sanitizer4/4·smoke·원본 보존 |
| 43 | `027e8f06822aeb52c79b9f95b224ba786ab4a241` | 배치 C 집계·SHAKE/LE 생성·stable 통계·지문/checkpoint/예산 구현; 독립384bit 집계·정확 작은n·중단재개 동등성 통과 |
| 44 | `953aa7b658ab1fb5ee63db7ccd350267dce4b115` | 7라운드×4dataset×262,144=7,340,032쌍 완료; family28·Wilson99·log-p/보정 및 실제 수행량 보존 |
| 45 | `7b1988035b0132aa137eef967e20b2eb2318fac3` | 406차분×10라운드×4096=16,629,760쌍 완료; 384bit 순위/동률·20후보·4Δ·선정hash 동결 |
| 46 | `4e3bd2787d3bedd95327caaed90ce25548577496` | 20후보×4dataset×262,144=20,971,520쌍 확인 완료; family80·선정hash 검사·탐색 표본 비재사용 |
| 47 | `26307ebb2be227116257286bbcf0cb992a9fa45f` | 실제 384bit HW 제약·112질의 유한 실행기·자식 hard deadline/메모리·SAT C/Python 재생; P0 SAT/UNSAT·잘못된 bound 거부 확인 |
| 48 | `ac6f546ec81a25a1f6b9f835d4c21f0e1922da22` | 차분44,941,312쌍·family28/80·P3 독립 재현·P4이상 제한된 음성 관측과 solver 진행 상태/미해결 구분 |
| 49 | `2d021a3ebf88832052012b1b36ba6590f534e068` | 69×69 mask·10라운드 선형 탐색/20후보 동결; 40,960표본·직접 parity/대각선 대조; 차분 통계와 분리 |
| 50 | `ba35ea5b7469110100a960385ab5c0d541ea261c` | 선형20후보×4dataset×262,144=20,971,520관측 완료; family80·부호/효과크기·새 입력도메인·선정hash 보존 |
| 51 | `5ee654e13ba78cbdae0b9993f7e47bfeb74a4523` | 720cube·1,048,320평가 완전 열거; active좌표 정규화·독립 XOR 대조·비영12차 미분의 차수 하한 해석 |
| 52 | `66d129c46e00b846af3add2e23ae67b3b2f27df9` | 고정RC 회전4개·10라운드 탐색 및 20후보×4×65,536 확인 완료; family80·독립384bit count·선정hash 보존 |
| 53 | `d419e089836872c7ca101c52a047d6f89f67f7c5` | P4 2+2 분할·완전 중간 차분/quartet 제약, 키64/64 분리 실패, E186/E187 관련키 모델과 비용 장벽 구체화 |
| 54 | `3d81402ee490908ab38c22f2f4d72b1ef6a3edf6` | 차분/선형/cube/회전/정확제약 증거표·미해결·공격모델별 해석; 근거 없는 라운드 여유/보안비트 제외 |
| 55 | `e68c7ec52a1341c8de34907258723af689cd248d` | 단일숨은키·nonce-respecting LR 기밀성·새 tuple 위조·키복구 게임, 검증 nonce 반복·실패 평문 비공개 명시 |
| 55-수정 | `cb28ef3d0807995a111c5655493ee692b16684a4` | 55번 모델 문서의54번 동반 반영 명시; LR oracle 실제 경계12검사·nonce/길이/정확응답 거부·실패/검증반복 확인 |
| 56 | `38610ffee4dc8da357aa893f17712867b22957ee` | 실제 full/tail 대입·capacity 합류 iff·P12/P16 구간1,512검사; 프레이밍10,404/인코딩9,801 재현·C/Python 일치 |
| 57 | `11c01cabb62fd6a016371b4a7e2a3362741b63e1` | 실제 P16=Q◦P12·Q r12..15; SpongeDuplex Algorithm3/Lemma7/Theorem1 PDF10–12쪽 직접 대조·가정/변수 대응·불일치 명시 |
| 58 | `73be2efaee5a401c277cf3d3a6248b78fda190a5` | 조건부 장벽평가: IV/키-capacity/합류3가설 평가완료·실행가능0·공격 not_run/질의0 명시; stub 없음 |
| 59 | `26f34c2631ac01730727608ec2ec5e44c03a3f6b` | qE/qV/σ/u·실제 호출수·16MiB/키수명 분리; union bound의 미증명 단일사용자 경계와 추가속성 한계 명시 |
| 60 | `1d33a74a7f058cb8c9ff5f25de13def1b3e585d3` | 실제 합류/prefix/프레이밍·oracle 계약과 공격 성과 구분; 환원/도달분포/상관순열/키수명 증명 의무 인계 |
| 61 | `3eb2456ae5bb9ad902ad8870cac2968ccec7c4d7` | Linux GCC14.2/Clang22.1.8 Release 실제 object/disassembly·옵션/hash·key/tag/출력/정리 경로 검토; public분기·외부감사 한계 명시 |
| 62 | `d7db0f9530aea5826cbeaa39d47da679e181959e` | 고정 공개 입력 timing2×2^20 완료·Welch/관측수/환경·binary hash·음성관측 한계; 정확제약112개 모두timeout으로 종료 보존 |
| 63 | `491b73d3cfb6afbdd5dcd0a2fe016c8508e7027b` | 전체AEAD8조건 실제 P12/P16·할당/검증/정리 횟수와 inclusive 비용 계측; serialization/clean 중첩·계측 overhead 한계 명시 |
| 64 | `de8444a21db33073c137bd5a438406bed6c81090` | 공개 r/i 회전schedule scalar 후보1개·기본OFF·1,176 대조/799계약 통과; 9ABBA/8조건/99%구간/채택규칙 사전 동결 |
| 65 | `28ae9160abe266ac2ad3ef0e43731a65feed9603` | 후보 Release/ASan-UBSan34/34·독립대조 통과; 9ABBA 새 확인99%하한1.019<1.05로 기각·원래코어 유지·원시 측정/비교 보존 |
| 66 | `02079573ebcb8e803424b8f90ebdacdfb1befdec` | 실제 full/smoke CLI·7200초/자식/RSS감시·누적예산/재개·최종Release/ASan-UBSan35/35·기본library무솔버·6개CI/수동full 통합 |
| 47-자료수정 | `5adea94ec615fb708ca2816b8ba068ef65aadb91` | 음성 bound가 alias로 섞인 P0 smoke 저장사본을 검증된 원본으로 복원; deep-copy 음성거부·정상witness6개 C/Python 재생 |
| 67 | `33af9905a217b98254edf42015fbe6dd63ec4723` | full9component/1083.7초 재현·수치 일치; 최종784쌍 직접 배정3건 C/Python/BV 확인·109미해결; 기술 기여/문헌/성능·연구보존 판단 |
| 68 | `c169ca5ce5260137916f04a8d0d0c9385b7d6be7` | 6묶음 최종인계·기본코어 보존·full/closing/검증 지문·실제 수행량/한계·witness9건 질의연결회귀·재현명령/CI상태 기록 |

## 3차 연구 — 69–100

기준 `b6cd6826ca6ac03bb0b5f14c3a1937ee0573defa`의 76개 이력을 보존한다. 각 단계는 검증 뒤 main에 한 커밋씩 즉시 푸시한다. 마지막 행의 SHA는 그 행을 포함한 커밋이다.

| 계획 | 커밋 | 검증 근거 |
| --- | --- | --- |
| 69 | `f521c55d934cffab8be0569bc39c2b6fd2265adc` | 기준 main 76개 이력·69개 규범/코어/벡터/설치/2차 증거 파일 SHA256 확인, 명세 원문 보관; 검증 실행은 70번에서 수행 |
| 70 | `292e5b945c4003574b82b9fe6184426f861120b5` | 새 GCC14.2/OpenSSL3.5.10 Release·ASan/UBSan37/37, 순열13472/AEAD400/보관witness9, 설치·Python없이library검사 통과; 기준원격CI6success |
| 70 | `2aa69b902eb684636c60a1724ac1a470b5dd0ee3` | 70번 검증로그 SHA256·도구버전·LSan ptrace실패와 실제 완료량 기록 복구; 기록작성 경로오류를 별도 수정 |
| 71 | `cf1fd36683b15ef95ad20b4b5ab42ea6e2ed812d` | 옵션OFF 기본빌드 유지·전용 CMake smoke, 원자 checkpoint/identity·동일manifest 재개·불일치거부·예산0·자식deadline 회귀 통과; 실행 전 RSS상한4GiB 동결 |
| 72 | `f868b295484a041164af57c6e72cfd8c0bcde38b` | 공유 입력 Boolean SSA·역cone; 70입력×P0–P3/Q 350건 C/Python/BV/DAG 일치, 병렬 갱신·RC 생략 음성 대조 거부 |
| 73 | `3d45fc7d046b9f3bc6eefd3fca1617b45eba6394` | 12개 자유 비트 완전열거와 CNF 투영·정수 인자 제거 일치; 공유 carry 8×4096 완전열거 및 실제 폭 P2 기존 정수 8조건 일치 |
| 74 | `1b28556e66c2ead79b830d437d8b5cd7864479a5` | 첫 even 갱신 뒤의 전단사 좌표로 두 사건을 2997/3020노드·376/378개 좌표까지 축약; BV 좌표교량3개UNSAT와 268건 대조, 같은X의 A≠B 반례 보존 |
| 75 | `87d25883acabb5c1a5c1d54fb24c1a60667bfbd7` | 6개 주변/결합 사건의 투영계수 각1000모델로 미완료, 16분할과 고정좌표 부분공간을 C/Python으로 검증; 유효하지만 거의[0,1]인 경계와 미분류 질량 보존, PAC 미실행 |
| 76 | `82f2b0239a55c1c0b08470582f021f913485236d` | 새 도메인 8,388,608쌍·공동base1,048,576개 완료; 주변 family8·결합 Fisher family1 사전동결, 4셀[1021416,14091,10208,2861] 및 입력digest 보존 |
| 77 | `4d9c3f9642a170eb104ad8cf41097286e47883c5` | 실제 좌표변환·두 사건 반례·넓은 부분경계·새 주변/결합 통계와 계수 실패 범위 보고, 정확성/표본/미해결 구분 및 재현 명령 연결 |
| 78 | `5232960f67872f2a737642acef7278e754224af8` | 공유 a/b·회전AND·carry를 보존한 CNF 관계, 축소 폭6에서12,288쌍 완전열거 및 실제64bit MSB96조건UNSAT; 독립곱 음성대조와 기존P2 회귀 통과 |
| 79 | `3f79acf83a29b62b5847a8738df2acaf17076c8a` | 실제384bit paired CNF·전체출력HW totalizer와 가정기반 tightening/loosening; 알려진P0/P1 SAT/UNSAT8조건 BV일치, 모든 중간상태 C/Python 재생 통과 |
| 80 | `e0bef0a3cd171b08689ae1e04ca2314e7f86f65c` | 실제 역순열과 두 중간상태를 연결, 32쌍 P3/중간구간/P12/P16 C·Python·CNF 대조; 잘못된 차분만의 연결·RC 재시작 거부, XOR폭 제한과 관련 회귀 재검증 |
| 81 | `915e1da0fd760fc074419d36c1fba7f2c57a4069` | 동일24조건×BV/Boolean=48회·전체15초·동일호스트·2worker 비교 완료, SAT/UNSAT0; 빌드/탐색/메모리/외부timeout·내부unknown과 별도기존witness재생을 구분 |
| 82 | `2914e767a42209175b4817c5543d84ddd59a5fb8` | 별도P3/P6/P12 24조건·P16 8조건 각전체60초, 동시2worker 32회 완료; 모두시간내미해결, 내부timer와외부실행상태 분리 및 동일도구지문 검증 |
| 83 | `4a5b691979095598f5298978ab155407309f1a35` | P12/P16×4Δ의 원래입력 low12bit 부분공간32,768쌍을 C/Python 모두 완전열거; 조건부최소HW156–161·HW≤64 0건, 전체영역은거의1인 약한상한만 보존 |
| 84 | `b88a78915ef45a3a9fa017bea761d78e1b35a496` | 구조관계·검증중간조건만 허용하는 선정 규칙과 source해시 동결; 실제후보0개/가족0셀, P3를 긴라운드로 임의연장하거나 임의후보를 채우지 않음 |
| 85 | `dc3533800c7e0fa24b0cc25d465b00e18ddbb654` | 동결후보0에 따라 추가장기통계 not_run·계획/완료0·family없음 명시; 선정순서/라운드별상한/개별SAT·미검증근거거부 회귀 통과 |
| 86 | `b2069d56a145068ac3522a9f9595a8cdc100a169` | 새CNF 메모리/생성성공 개선과 해결0개를 구분; 80질의·부분공간32,768쌍·매우약한범위경계·후보0/not_run 및 P12/P16 전역보장 미확보 보고 |
| 87 | `455d070c739cd0501babad1a819c4e85966f51d6` | R/I-Q/I-PQ의 공유table·합성역순서·LR/INT·nonce/반복검증/재생제외·다중사용자 규칙과 qE/qV/qP/qQ/sigma/u 동결; 공개고정순열의 이상화환원 한계 명시 |
| 88 | `9e6e450fcaa6346cd2c069e65d0800c4ab0532cf` | 384bit 단일P sparse lazy table·실제Q/독립Q·합성역순서와 실제AEAD전이 모델;108경계조건·R C/Python36건·Q64건·toy512건·LR/nonce/재생제외 통과 |
| 89 | `6bfd866d82f7786cbb84cc5fb7aa36040064e29a` | 프레이밍961개·독립전이147,456조건·실제384bit256건 검증, 길이다른 단일전이의 자유상태 합류반례 C/Python 보존; 숨은K 도달·완성경로·위조와 구분 |
| 90 | `43cc23bc382527a08ed1656b72205a47467044d1` | 상관P/Q의 fresh-output tag fiber·TV·관측전key-hit 국소정리 도출; 실패검증반복/적응이력/합류·공유table Bad항 미상계로 완전privacy/auth 경계 미해결 명시 |
| 91 | `6b372a89c1355937c1f6bb574ef3386067f8a3df` | 새toy P64/Q32표·16,384짧은조합·49,152오류tag·독립전이147,456조건 검증; 재사용tag의 실패조건화 반례 보존, 내부교차검토와 외부검토/실제폭증명을 구분 |
| 92 | `33ed93787b77f56d767ed47f3ddb0953941f4d8f` | 공유table qP/sigma·독립사용자 key충돌의 정확유리수 회계 검증; 완전모드경계 부재로 2^-32/48/64 사용량역산 not_run·실제키수명한도 미발행 |
| 93 | `de0985104149b88045c5e8b370cee777308d88e9` | H1–H5의 nonce/IV/key/capacity·관측·전체경로 장벽 평가; P3의존성/부분공간/자유전이 반례를 기본게임공격으로 세지 않고 0질의·not_run 및 R경계 미확보 보존 |
| 94 | `88e53112a0d813d10c3e3a951d708847600c93b7` | GCC/Clang 실제Release 생성코드·8전체API profile·분리micro5×5 비용 측정; 단일상수회전 후보A·9ABBA×2·99%/10%하한·코드크기2배 기준을 구현전 동결 |
| 95 | `8a8772acdbf326b5cd16a45599b7486b158b7379` | portableC11 상수라운드 후보A 격리·생성기일치 검증; 순열13,472/AEAD400/인자799·private1176·보관witness9 통과, baseline4905B/candidate9785B 및 binary/source동결; 생산코어 유지 |
| 96 | `2a91b02d88d1f943f64331b3b3845fffddc1ed48` | 격리후보 Release/ASan-UBSan38/38·설치·대조·witness·GCC/Clang·정리횟수·새timing2×2^20 통과; 별도9ABBA확인1.712배/99%[1.677,1.751]·9785/4905B로 사전기준 충족 |
| 97 | `3173c81932faef638ad40a3fc63d8f6a21354c04` | 사전확인기준 충족 후보A 생산반영·새core da64374·수식/API호환 보존; 반영후38/38·독립대조·witness/부분공간 재생과 새동일host OpenSSL API12조건 완료 |
| 98 | `2060d34bd582e84e832499f77b656726e7a2105b` | 새Git없는소스 Release/ASan-UBSan43/43·실제SIGINT/별도session자식/RSS·resume식별자·archive 통과; full7/7 1361.705초·peak1,606,205,440B·80질의미해결과7메모리unknown 보존; Linux3차CI 추가 |
| 99 | `41c7e783c98f64dcea160fe49310cdf9c2d862da` | 1/2차 대비 새 구조·동시사건·CNF 비용·범위계수·조건부모드·1.712배 구현 개선을 증거별 평가; 실제R안전성/정확P3/긴라운드경계 미해결과 문헌·외부검토 한계 명시 |
| 99 | `6deb6eccd13ce7ba4b90fa110738c5bf74eadf50` | CI 실행 블록에 섞인 보관 기간 설정을 upload-artifact 위치로 복구; 원격43/43·9/9 통과 로그 및 수정 블록 실제 실행 보존 |
| 100 | 이 행을 포함한 커밋 | 69–100↔SHA·별도수정2개·실제110개 이력 인계; 7개 자동CI 성공/수동skipped·새소스43/43·full7/7·증거52개 해시·한영README 검증; 최종 SHA는 문서 commit으로 해소 |
