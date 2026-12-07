# Mac mini 운영과 복구

## 구현 초안과 대안

Python 3 + 로컬 SQLite + launchd + 경량 worker를 기본안으로 둔다. 단일 호스트의 디스크에 WAL과 짧은 트랜잭션, foreign keys, busy timeout을 적용한다. 한 컨트롤러가 정책 전환과 효과 예약을 담당한다. 파일 경로와 PII/토큰은 공개 Git 밖에서 소유자 권한으로 관리한다. SQLite online backup을 사용하거나 정지 백업 절차를 따른다. [SQLite WAL](https://sqlite.org/wal.html), [Online Backup API](https://sqlite.org/backup.html)

| 대안 | 적용 범위 |
| --- | --- |
| launchd + SQLite/worker | 재부팅, 멱등성, 비용, Slack/Notion 지연, 상태 복구를 한 매체에서 검증할 초기안 |
| Orca automations와 Runs | 스케줄 또는 개발 위임의 선별적 재사용 후보. 전체 공모전, 제출, 비용을 담는 운영 DB는 별도 |
| 분산 PostgreSQL/queue | 다중 호스트나 동시 쓰기 증가가 확인되면 검토. Phase 1은 단일 Mac |

Phase 1 초안은 국내 공공 영업일 09:00 KST, 민간·지역 주 2회, 중요 마감과 개정은 공식 기한에 맞춰 짧은 주기로 재확인한다. 해외 시작 후 주 1회부터 관찰한다. 마지막 성공 시각과 일정 슬롯에 UNIQUE를 두고 절전·재부팅 후 놓친 구간을 한 번 보충한다. 초기 동시 참가 1건과 개발 1건, 탐색·알림 위임 2개 수준으로 시작한다. 활동/세션은 비용 예약을 먼저 하고 초안 상한은 월 ₩50,000, 건당 ₩20,000 및 Owner 활동 주 3시간이다. 수치는 제안이며 유료 실행은 별도 승인된 한도가 있어야 활성화된다. 토큰·Wall time·빌드·디스크·실제 청구를 구분하고 무료/정액 모델도 사용량을 기록한다.

## 실행, 복구, 계측

1. 수신 시 한 트랜잭션에서 원천 ID로 중복을 확인하고 Event/Task와 필요 Outbox를 추가한다. 정책에 따른 우선순위는 중단·권한 변경, 임박 마감, 이미 승인된 실행, 국내 공공 탐색, 그 외 조사다. 큐는 oldest age와 per-lane 예약으로 회복한다.
2. worker는 `lease_owner`, `lease_until`, `generation`을 원자적으로 받는다. 제안값 heartbeat 15초, lease 60초, 탐색 요청 timeout 30초, 개발 검토 heartbeat와 최대 수행 시간은 작업별 지정. 늦은 worker의 갱신을 generation으로 막는다.
3. 안전한 내부 작업은 지수 backoff+jitter로 한정 재시도한다. 전송 결과가 불명확한 외부 작업은 `RECONCILING`에 두고 플랫폼을 먼저 읽는다. 포화 또는 API 장애 시 채널별 circuit과 DLQ/Owner 조치를 제공한다.
4. 취소는 새 실행과 외부 effect 예약을 즉시 차단하고 worker/어댑터에 범위와 세대를 전달한다. 외부 정지 확인 뒤 `PAUSED`/ `CANCELLED`에 둔다. 재개는 최신 규정, 이전 중단 지점, git/산출물 상태를 검사한 후 새 리스다.
5. 재부팅 이후 DB 무결성 → 만료 리스 → 외부 Run/접수/Notion 전송 대조 → 안전한 작업만 재개한다. 영속 로그에는 ID, 시각, 진전/오류 코드, 정책/모델/비용을 남기고 민감 문구는 제한한다.
6. DB/위키/아티팩트 매일 증분 백업, 주 단위 다른 저장소 확인, 월 1회 격리 복원 드릴을 제안한다. RPO 24시간/RTO 4시간 초안과 실제 접수 증빙 즉시 별도 복제는 Phase 3에서 검증한다.

최초 1건 완주에 필요한 운영 신호는 이벤트 원본에서 계산한다. 탐색 정밀도(공식 후보/검토), 자격 미확인 체류 시간, 결정·제출 리드타임, 접수 확인 건수, 만료 리스와 미복구 아티팩트, 토큰/실비/Owner 시간, Notion 동기화 지연을 본다. 조회는 `Event`, `Eligibility`, `Submission`, `Usage`, `Outbox`를 각각 ID/시각 기준 집계한다. Phase 0은 정의 상태이며 첫 운영 주간과 첫 결과 발표 후 기준점을 확인한다. [보고 집계](../playbooks/knowledge.md)

## 모델 통제

Head에는 검증한 Codex 경로를 사용한다. 보조 조사·정리는 Owner가 지정한 OpenCode Go의 DeepSeek V4.1 Flash가 기본 후보이고, Muse Spark 1.3 Contributor는 학습 조건에 맞는 공개·합성 자료의 교차 검토 후보로 둔다. Antigravity는 UI 검토 필요 시 확인한다. 실제 provider·model·variant·endpoint·maintenance 모델·도구·하위 워커·fallback 체인을 allowlist와 비교하고 허용 여부를 호출 전에 강제한다. 모호한 경로는 큐를 보류하고 검증된 Codex 복귀 또는 Owner에 보고한다. 비공개 자료 경로는 운영 소유자가 승인한 처리 위치만 쓰고, 외부 모델에는 전달 범위를 제한한다. 모델 사용량은 provider 영수증과 정산 내역을 대조하고 취소 비용도 반영한다. [Go 정책](https://opencode.ai/docs/console/go/#privacy), [모델 스모크](../research/phase1-trial.md), [Orca 연동](../integrations/orca.md)
