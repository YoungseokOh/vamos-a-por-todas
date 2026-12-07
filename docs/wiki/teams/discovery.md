# 국내팀·해외팀과 출처

## 국내 우선 전략

중앙부처·산하기관과 공공데이터 공식 공고부터 확인한다. 지자체·지역기관, 민간기업·재단·협회, 일반인에게 열려 있는 대학·연구기관으로 확대한다. AI 모델·데이터 분석, 생성형 AI, AI 서비스, 공공데이터, 사회문제·공공서비스, 아이디어·기획, 앱·웹·소프트웨어, 해커톤과 제품 개선을 탐색한다. AI가 제출물이나 심사에서 기여하는 기회를 선별한다. 지원사업·입찰·R&D·일반 행사, 법인/컨소시엄 전용은 탐색 기록에 유형을 붙여 제외한다.

2027년 정부기관 기회 증가 예상은 Owner의 탐색 가설이다. `OPEN`은 공식 모집 중, `ANNOUNCED`는 공식 예고, `WATCHLIST`는 개최 이력 관찰, `POTENTIAL`은 정책·계획 신호다. 관찰에는 과거 공고만 연결하고 새 연도 competition_id는 새로운 공식 근거가 나올 때 생성한다.

### 국내 출처 확인 2026-12-07

| 출처 | 접근과 초기 활용 |
| --- | --- |
| [NIA 공지](https://www.nia.or.kr/site/nia_kor/ex/bbs/List.do?cbIdx=99835), [NIPA 사업공고](https://www.nipa.kr/home/2-2) | 기관 HTML 목록 확인. 상세와 별도 첨부, 대회형 여부 선별 |
| [공공데이터포털 대회](https://www.data.go.kr/suc/startup.do), [소통24 통합공고](https://modu.go.kr/front/epilogue/epilogueBbsViewPage.do?bbs_id=cbe021e3590a4ae5967359fb8525b196) | 기관별 예선은 통합공고가 안내하는 경로. 예선 주최 페이지와 후속 본선 규정 확인. 포털 자동 접근은 교차 확인 필요 |
| [서울특별시 공고](https://www.seoul.go.kr/news/news_notice.do?nttNo=453937), [열린데이터광장 경진대회](https://data.seoul.go.kr/together/cpthb/cpthbNoti.do) | 상세·공지·FAQ 확인. 타 지자체 및 산하 기관은 개별 공식 게시판 등록 |
| [K-Startup](https://www.k-startup.go.kr/web) | 공식 사업 검색 입구. 개인 참가 대회와 창업 지원사업 구별 |
| [DACON](https://dacon.io/competitions) | 목록 확인 시 JS 검증 안내. 공식 상세·주최 공지 또는 수동 확인. 자동 접근 가능성 보류 |
| [삼성리서치 SCPC](https://research.samsung.com/scpc), [국립중앙과학관 공고](https://www.science.go.kr/mps/1112/bbs/215/moveBbsNttDetail.do?nttSn=48960) | 기업·연구기관의 직접 게시 사례. SCPC는 학생 조건을 검토할 사례로, 과학관은 참여 유형과 팀 편성 조건을 대회별로 확인 |
| [위비티](https://www.wevity.com/), [링커리어](https://linkareer.com/) | 민간·학교 발견 보조. 직접 주최 공고를 역추적하고 학교 자격 검토. 수집 조건 별도 확인 |

과거 사례로 서울시 2026 공고의 개인 또는 팀 조건과 창업·분석·시각화 부문을 확인했다. 창업 부문에는 AI와 지정 데이터 조건이 있고, 기관 예선과 범정부 본선이 연결된다. 서울 공고와 홍보 페이지는 동일 공고의 별칭이고, 창업 트랙과 전국 본선은 관계를 가진 별도 단위다. 연결된 HWPX의 `Contents/section0.xml`에서 인원·창업 요건·접수 시각(5월 13일 18시)을 대조했다. SHA-256은 `291abdfafb9d72cbcae33b272b922f1fac5cdd2bd3585e6b428f979ec6a39129`다. [서울시 원문](https://www.seoul.go.kr/news/news_notice.do?nttNo=453937), [공식 FAQ](https://data.seoul.go.kr/together/cpthb/cpthbQna.do)

행정안전부의 2026년 7월 수정 공고는 예선 기관 수를 45개에서 44개로 정정했다. 연결된 PDF에서 개정 시점과 44개 표기를 확인했다. SHA-256은 `04fdfed7a8cdec4014530cf0df539d7153699ddef175d8b2bdb7aad60b73094e`다. 같은 대회의 규정 스냅샷을 갱신하고 기관 관계를 대조하는 사례다. 개인 신청 후 팀 배정이 필요한 과학관 과거 대회는 단계별 1인 조건을 검사하는 별도 사례다. [행정안전부 수정 공고](https://www.mois.go.kr/frt/bbs/type013/commonSelectBoardArticle.do?bbsId=BBSMSTR_000000000006&nttId=127805), [과학관 과거 공고](https://science.go.kr/mps/0/bbs/208/moveBbsNttDetail.do?nttSn=47521)

## 해외팀

Phase 0에서는 데이터 계약과 출처 목록을 정한다. 국내 흐름을 만든 뒤 Phase 4에 정기 운영한다. 자원이 허용되면 초기에는 소규모 수동 탐색만 수행한다. 주 단위로 국내 마감·업무량과 토큰/시간 한도를 보고 배분한다.

| 출처 | 접근 및 검증 |
| --- | --- |
| [Kaggle](https://www.kaggle.com/competitions), [공식 CLI](https://github.com/Kaggle/kaggle-cli) | 공개 목록의 텍스트 수집 제약. 공식 CLI의 목록 지원을 구현 시 확인, 개별 Rules/데이터 약관과 계정 조건 확인 |
| [AIcrowd](https://www.aicrowd.com/challenges), [DrivenData](https://www.drivendata.org/competitions/) | 공개 목록 읽기 확인. 활성·과거·연습을 구분하고 개별 규정 확보 |
| [Zindi](https://zindi.world/competitions), [Devpost](https://devpost.com/hackathons) | Zindi는 JS 필요, Devpost는 목록 접근 확인. 주최 규정과 원격·지역·연령·팀·기존 개발 조건 확인 |
| 학회·연구기관·기업 공식 챌린지 | 해당 대회가 발견되면 주최 페이지, 트랙별 평가·현장 요건·자료 라이선스 연결 |

한국 거주 개인 기준 국적·거주지, 원격/현장, 언어·발표 부담, 상금 수령과 이후 협약, 외부 API·모델·기존 작업 규정을 기록한다. 마감 원래 시간대와 KST를 함께 표시하고 날짜 정밀도를 보존한다.

## 수집 계약

`Source`에는 `url`, `region`, `tier`, `access_mode`, `source_status`, `last_success_at`, `last_checked_at`, `etag/last_modified`, `cursor`, `retry_at`을 둔다. 1차 자료(주최 공고·규정·정정·서면 답변), 공공 중계, 플랫폼, 홍보 집계의 우선순위를 기록한다. 가장 최신의 해당 단계 주최 자료를 근거로 삼고 상충은 확인 과제로 올린다.

목록은 조건부 요청을 지원하는 경우 사용하고, cursor 직전 범위를 겹쳐 확인하며 이전 공고의 정정을 놓치지 않는다. 주최 공식 키 → 정규화한 주최+제목+연도+회차+트랙 순으로 비교하고 유사 이름은 연결 후보로만 제안한다. 출처마다 원래 ID/URL 및 정규 URL을 보존한다. 상위 대회·기관 예선·별도 트랙은 관계로 보존한다. 상태 및 마감 변경은 새 Evidence, 정규화 스냅샷 diff, 영향 대상 재검증 작업을 함께 기록한다.

PDF는 텍스트와 표/이미지 근거를 페이지 단위로 확인하고 스캔 PDF는 허용된 로컬 OCR을 검토한다. HWPX는 제한된 압축 해제와 XML 본문/표를 읽고 원문과 대조한다. HWP는 확인된 뷰어·변환기를 별도 샘플로 검증한다. 첨부의 SHA-256, 추출 상태 `FETCHED`, `PARSED`, `UNREADABLE`, 문서 위치를 보존한다. 실패한 추출을 발견 성공으로 표시할 수 있지만 충족 요건으로 사용하지 않는다.

일시 장애와 제한은 backoff/Retry-After, 지속 오류는 수동 검토, 폐지된 출처는 상태와 대체 경로를 남긴다. 공식 API와 허용된 웹 읽기를 사용하고 인증·접근 제한은 수동 채널로 처리한다. 초안 주기와 복구는 [운영](../architecture/operations.md), 판정은 [자격 정책](../policies/entry.md)을 따른다.
