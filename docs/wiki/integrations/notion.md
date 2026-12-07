# Notion 관찰 공간

Notion은 운영 데이터의 읽기용 투영이다. SQLite 레코드, Git Wiki, 증빙 파일과 산출물의 고유 ID를 브라우저 썸네일이나 임시 URL과 독립적으로 연결한다. 사용자 메모가 필요하면 별도 속성을 지정해 운영 동기화가 덮어쓰지 않게 한다. 업무 지시는 [명령 계약](command.md)을 따른다.

## 공식 API 검토 2026-12-07

공식 버전 문서의 `2026-12-01`을 구현 후보로 고정하고 실제 workspace에서 contract test한다. database는 컨테이너, data source는 schema와 row query, page는 레코드다. 조회는 `POST /v1/data_sources/{data_source_id}/query`와 커서를 사용한다. 페이지 생성은 data source parent 정보를 사용한다. 공식 Views는 table, board, calendar, timeline, gallery, list, chart, dashboard 등을 문서화한다. 적용 버전·플랜·capability를 검증하고 Phase 2의 기본 뷰는 필요 시 초기 UI 설정으로 연결한다. 문서 기반 확인이며 연결 설치·실제 동기화는 Phase 2 검증 항목이다. [버전](https://developers.notion.com/reference/versioning), [Data source query](https://developers.notion.com/reference/query-a-data-source), [Create page](https://developers.notion.com/reference/post-page.md), [Views](https://developers.notion.com/reference/view)

## 스키마와 화면

모든 data source에 제목, `Record ID`(rich text, 원본 ID), `Source Revision`, `Updated KST`, `Canonical Link`를 두고 property ID는 매핑 테이블에 저장한다. 관계 대상 data source도 통합 앱에 공유한다.

| Data source | 주요 추가 속성과 화면 |
| --- | --- |
| Competitions | Region, Sector, Track, Closing precision/KST, Eligibility, Grade, Decision, Official URL. 국내 정부·공공, 국내 민간, 해외, 적격, 자격 확인 필요 필터 |
| Participations | Competition·Idea relation, 내부 work status, 접수 상태, 현재 단계, deadline. 참가 예정/진행, 제출 완료/결과 대기 |
| Ideas / Projects | Maturity, rights/reuse, source project, 기원·출품 이력. 아이디어, 기존 프로젝트 목록 |
| Tasks / Experiments | Participation relation, 상태, 가설/metric, artifact link, due date. 개발/실험 |
| Submissions / Results | Stage, 제출 버전, 접수 상태 및 안전한 증빙 링크; 공식 결과와 발표일. 탈락·미수상·수상 이력 |
| Artifacts / Decisions | 유형, 버전, 검증 상태, 접근제어 보관 링크; 이유·규정/근거 버전. 산출물/결정 |
| Reports / Owner Actions / Usage | period/as-of; next action/마감/상태; 통화/예약/정산/자원. Daily·Weekly·Monthly, 사용자 할 일, 비용과 자원 |

전체 대시보드에서 위 뷰와 마지막 동기화 시각을 제공한다. 공모전 페이지는 공고→자격→Grade→아이디어→작업→제출 manifest→결과→산출물→회고로 연결하고, 아이디어 페이지에서는 원본 앱, 공모전/제출 이력, 파생 아이디어를 조회한다. 페이지에 직접 증빙번호나 민감 파일을 올릴 범위는 Owner가 정한다.

## 동기화

- SQLite outbox는 `notion:record_type:record_id:revision` 유니크 키를 쓰고 data source별 또는 레코드별 쓰기 리스를 둔다. 새 revision은 처리 중인 이전 revision의 상태를 먼저 확인한다.
- `(data_source_id,record_id) → page_id` 매핑에서 조회하고, 매핑이 없으면 Record ID 정확 일치 필터와 커서로 복구한다. 없을 때만 생성한다. 생성 응답 유실은 미확정으로 두고 가시성 지연을 고려한 조회를 반복한다. 복수 페이지 또는 여전히 불확실한 경우 자동 생성 중단 후 확인한다. 복구한 page_id와 최신 revision을 커밋하고 관계가 뒤늦게 생기면 후속 작업을 큐에 둔다.
- API 제한은 연결 요금제, workspace, 조회 endpoint에 각각 걸릴 수 있다. 초기 동기화는 보수적으로 직렬화하고 `Retry-After`(429/529)와 backoff를 적용한다. 403/404는 공유·권한·삭제 가능성, 400은 schema drift를 확인한다. 본문 크기는 batch/block 한도를 적용한다. 파일 임시 URL 대신 접근권한 있는 영속 컨트롤러 링크를 사용한다.
- 장애 기간 동안 원본과 revision은 저장되고 재동기화는 마지막 확인 지점부터 진행한다. 오류는 로컬에서 조회하고 지연 경고에 마지막 성공 시각을 표시한다. 새 매핑, 중복 복구, schema 변경과 승인된 공개 범위를 Phase 2에서 샌드박스로 검증한다. [API 제한](https://developers.notion.com/reference/request-limits), [원본의 책임](../playbooks/knowledge.md)
