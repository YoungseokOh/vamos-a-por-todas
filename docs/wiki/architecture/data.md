# 데이터 계약과 상태 전환

UUID를 내부 ID로 사용한다. 외부 ID와 원문 경로는 별도 매핑을 둔다. 원본, 판정, 버전, 증빙 ID를 통한 재현이 가능한 관계형 모델을 제안한다. 모든 레코드는 `created_at`, `updated_at`, 필요 시 `revision`을 가진다. 판단과 외부 효과 이벤트는 추가 기록 방식으로 남긴다.

| 엔티티와 키 | 관계 및 필수 내용 |
| --- | --- |
| Source `source_id` / Evidence `evidence_id` | 수집 위치·종류·신뢰도·cursor·건강. Evidence는 source_id, 원문 URL/해시, 체크 시각, 첨부 위치와 읽기 상태 |
| Competition `competition_id` / Stage `stage_id` / RuleSnapshot `rule_snapshot_id` | 주최 ID·모집 연도·회차·트랙·지역·상위 대회·외부 키, 별칭과 등록 상태. 단계별 접수/본선/시상 일정 및 evidence_id 목록. 규정 스냅샷은 개정마다 새 ID |
| Eligibility `eligibility_id` / Evaluation `evaluation_id` / Decision `decision_id` | 공모전과 단계, 근거·규정 스냅샷·정책 버전. Evaluation은 idea_id, eligibility_id, 점수 범위/Grade/루브릭 버전. Decision은 최신 평가 또는 평가 불가 사유, 행동·이유·재평가 조건과 supersedes_id |
| SourceProject `project_id` / Idea `idea_id` / IdeaMatch | 원본 저장소와 버전·권리, 아이디어 독립 성숙도·출품 이력. IdeaMatch는 competition_id+idea_id, 적합성·변형과 재사용 항목별 판정 |
| Participation `participation_id` | competition_id, 선택 idea_id, decision_id, 단일 Owner, workspace_ref, current_stage_id, 접수 상태와 작업 상태. 아이디어 바뀌면 승인된 변경 이벤트 |
| Submission `submission_id` / SubmissionAttempt `attempt_id` | participation_id, stage_id, entry_slot, file_version, manifest artifact, 고정한 규정·루브릭 버전. 시도별 외부 요청 ID/시각/응답/증빙과 접수번호. 접수 슬롯의 미해결 시도는 1개 |
| Result `result_id` | participation_id, stage_id, submission_id 선택, 공식 등수·상격·발표 및 발견 시각·근거·개정 이력 |
| Artifact `artifact_id` / ArtifactVersion | 산출물 유형, 버전, SHA-256·크기·보관 URI·권리·배포 등급, 재현 정보, 생성 작업/실험/제출 참조 |
| Task `task_id` / Experiment `experiment_id` | 부모 업무·참가/공모전/아이디어·상태·attempt·lease generation·외부 Run/Dispatch. 실험은 가설, 기준선, 환경, 데이터/seed, metric, 결과와 아티팩트 |
| Command `request_id` / Event `event_id` / Outbox `delivery_id` | 채널의 원천 키, 범위, 사용자 ID, 멱등성 키, 결과 참조. Event는 actor, 대상 ID, from/to, occurred_at, recorded_at, evidence_refs, correlation ID. Outbox는 대상 채널과 원본 revision, next_attempt_at |
| ExternalEffect `effect_id` | command와 승인·실행 대상으로부터 계산한 유니크 `effect_key`, adapter, 상태, attempt ref, 조회 방법과 결과 증빙. 키는 해당 효과의 업무상 동일성에 따라 결정 |
| Usage `usage_id` / Approval `approval_id` | 명령·작업·모델 호출별 사용량/예약/실비/통화·근거, 승인 범위/버전/금액/만료/행위자 |

공식 마감은 `local_value`, `source_timezone` (IANA), `precision`, UTC instant, KST 변환, evidence_id를 둔다. 날짜만 있으면 instant와 KST 시각은 null이다. 실제로 확정된 일정만 마감 실행 타이머에 사용한다.

| 대상 | 상태 전환 | 조건·주체·증빙 / 실패와 복구 |
| --- | --- | --- |
| Competition | `POTENTIAL`·`WATCHLIST`·`ANNOUNCED` → `OPEN` → `CLOSED` / `CANCELED` | 탐색팀의 공식 게시·일정 근거. 접근 실패는 Source 상태에 기록하고 공모전은 유지. 정정 시 스냅샷 추가 후 재평가 |
| Eligibility | `NEEDS_VERIFICATION` → `ELIGIBLE` / `INELIGIBLE` | Head 정책 검사와 근거. 서로 다른 규정 충돌은 미확인, 개정됐으면 새 판정 |
| Evaluation / Decision | `DRAFT` → `SCORED` / `INSUFFICIENT_EVIDENCE`. 결정 `PURSUE`, `INVESTIGATE`, `WATCH`, `HOLD`, `DECLINE` | Head·적격 판정·버전/이유. 미참가 결정만으로 등록/심사 이력을 만들지 않는다. 재결정은 이전 기록을 계승 |
| Participation 작업 | `PLANNED` → `ACTIVE` ↔ `PAUSED` → `CLOSED`; 비종료 상태 → `STOPPED` | Head, 결정/범위/종료 사유. 기술 실패는 Task에 남김. 중단 후 외부 철회 필요 여부 별도로 추적 |
| Participation 접수 | `NOT_REQUESTED` → `PENDING` → `CONFIRMED` / `REGISTRATION_REJECTED` / `UNKNOWN`; `CONFIRMED` → `WITHDRAWN` | 승인·Owner 행위/공식 접수 증빙/반려 메시지. 불명확하면 조회·수동 대조 뒤 갱신. 신청과 제출이 동일한 대회는 한 접수 증빙을 양쪽에 참조 |
| Submission | `DRAFT` → `PACKAGE_READY` → `UPLOAD_ATTEMPTED` → `TRANSMITTED` → `RECEIPT_CONFIRMED` | 준비는 검수와 manifest. 업로드/전송에 시도·응답 기록. 명시적 반려는 `SUBMISSION_REJECTED`, 불확실한 전송·접수는 `RECEIPT_UNKNOWN`. 확인 후 이어가는 절차는 [제출 계약](../submissions/archive.md) |
| Result | `AWAITING` → `ADVANCED`, `ELIMINATED`, `AWARDED`, `NOT_AWARDED`, `DISQUALIFIED`, `WITHDRAWN` | 주최 측 발표·철회 확인. 결과 누락 시 대기와 후속 확인. 진출하면 다음 stage에 새 결과. 정정은 공식 증빙을 붙인 개정 |
| Task | `QUEUED` → `RUNNING` → `SUCCEEDED` / `TECH_FAILED` / `CANCELLING`; 중단 확인 시 `PAUSED` 또는 `CANCELLED` | 컨트롤러와 worker. 리스 만료 또는 외부 상태 불명은 `RECONCILING`. 재시도는 기존 attempt를 닫고 generation 증가 |
| Experiment | `PLANNED` → `RUNNING` → `MEASURED` / `INCONCLUSIVE` / `ABORTED` | worker의 metric과 실행 증빙, 방법 위반 시 재현 재실행. 가설 기각은 결과로 보존 |
| Command | `RECEIVED` → `ACCEPTED` → `EXECUTING` → `DONE` / `EXECUTION_ERROR`; 접수 후 `DENIED` / `NEEDS_CLARIFICATION` | 채널 인증, 대상과 정책 검사, 실행 영수증. 중복 수신은 같은 request_id 조회. 외부 효과 불명확 시 명령은 `EXECUTING`이고 확인 중 상태를 함께 표시 |
| ExternalEffect | `RESERVED` → `SENT` → `CONFIRMED` / `RECONCILING` / `REJECTED` | 어댑터가 외부 증거를 기록한다. 응답 유실이면 `RESERVED`나 `SENT`에서 대조로 이동. 동일 효과 재실행은 기존 상태를 대조한 후 허용 |
| ArtifactVersion | `STAGED` → `VERIFIED` → `ARCHIVED`; 유실/해시 불일치 `MISSING` → `ARCHIVED` | 해시·영속 경로·백업 검증 후 저장. 누락 감지 시 복구 후 해시 재검증 |

```mermaid
stateDiagram-v2
  [*] --> DRAFT
  DRAFT --> PACKAGE_READY
  PACKAGE_READY --> UPLOAD_ATTEMPTED
  UPLOAD_ATTEMPTED --> TRANSMITTED
  UPLOAD_ATTEMPTED --> RECEIPT_UNKNOWN
  UPLOAD_ATTEMPTED --> SUBMISSION_REJECTED
  TRANSMITTED --> RECEIPT_UNKNOWN
  TRANSMITTED --> RECEIPT_CONFIRMED
  TRANSMITTED --> SUBMISSION_REJECTED
  RECEIPT_UNKNOWN --> RECEIPT_CONFIRMED
  RECEIPT_UNKNOWN --> SUBMISSION_REJECTED
```

외부에서 미접수가 확인되면 확인 이벤트와 함께 새 attempt를 만든다. 이미 접수된 manifest는 수정 불가다. 다중 제출 허용 시 새 Submission을 만들고, 단계별 최신 버전과 전체 이력을 함께 조회한다.

신청과 제출이 같은 절차인 경우 최초 실제 시도에서 Participation 접수를 `PENDING`으로 이동한다. 해당 시도의 공식 증빙 확인 때 같은 트랜잭션에서 Submission을 `RECEIPT_CONFIRMED`, Participation 접수를 `CONFIRMED`, ExternalEffect를 `CONFIRMED`로 기록하고 outbox에 반영한다. 응답을 잃으면 Submission은 `RECEIPT_UNKNOWN`, Participation 접수는 `UNKNOWN`, 효과는 `RECONCILING`이다. 두 절차가 별도인 경우 제출 효과로 이미 기록된 참가 접수 상태를 변경할 권한은 없다. Command가 `EXECUTION_ERROR`여도 효과가 `RECONCILING`이면 같은 슬롯에서 새 전송을 예약하지 않는다. 공식 미접수 확인 또는 플랫폼이 보장하는 멱등 키 재사용만 전송 경로를 연다.

구현 단계에서 동시성·제약·삭제 보존은 [운영 문서](operations.md)와 [로드맵](../decisions/roadmap.md)을 기준으로 검증한다.
