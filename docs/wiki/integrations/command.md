# Slack과 Head 직접 대화

두 채널은 하나의 명령 수신 서비스, Head 정책, 결정 이력과 영속 큐를 공유한다. 초기 직접 경로는 Mac의 Owner 계정으로만 접근 가능한 Unix socket과 CLI 대화 모드를 제안한다. 파일 권한과 OS 사용자 확인, 요청 ID, 이전 결정 ID를 사용한다. Orca Head 채팅을 연결할 경우 그 채팅 역시 동일 서비스의 클라이언트다. 대화에서 현재 상황, 전략 토론, 공모전·아이디어 문맥, 새 작업, 조회, 우선순위, 중단과 재개를 지원한다.

## 수신과 응답

Slack은 공개 수신 URL이 필요 없는 Socket Mode를 초기안으로 둔다. 비공개 DM부터 시작, 승인된 workspace·user·대화의 기록만 받는다. bot/타 앱, 외부 인용, 첨부의 텍스트에는 실행 권한을 부여하지 않는다. Slack의 실제 설치 및 scope 검증은 Phase 2다. 최종 대체안 HTTP에서는 원문 바디와 요청 서명·시각을 검증한다. [Socket Mode](https://docs.slack.dev/apis/events-api/using-socket-mode/), [이벤트와 재시도](https://docs.slack.dev/apis/events-api/), [HTTP 서명](https://docs.slack.dev/authentication/verifying-requests-from-slack/)

```json
{
  "request_id": "cmd-demo-001",
  "actor_id": "owner",
  "channel": "slack",
  "source_key": "slack:workspace-demo:event-demo",
  "context_ref": "conversation-demo",
  "thread_ref": "slack-thread-demo",
  "competition_id": "cmp-demo",
  "idea_id": null,
  "intent": "PAUSE_PARTICIPATION",
  "target_revision": 8,
  "task_ids": [],
  "received_at": "2026-12-07T02:00:00Z",
  "status": "RECEIVED",
  "result_ref": null
}
```

이 JSON은 합성 예다. Slack Events API의 `event_id`를 저장하고 Socket Mode의 `envelope_id`는 전송 응답에만 사용한다. 수신 트랜잭션을 빠르게 완료한 뒤 ACK하고, 접수 알림과 실제 실행은 outbox/worker로 처리한다. 저장이 완료되지 않으면 전송 재시도 경로를 사용한다. HTTP 대안의 이벤트 ACK는 Slack의 3초 기준을 설계 조건으로 둔다. 직접 CLI는 클라이언트가 재시도에 같은 UUID를 사용한다. 범위나 의도가 충돌하면 관련 작업을 특정하고 사용자에게 확인한다. 서로 다른 채널에서 동일한 외부 효과가 요청되면 `ExternalEffect.effect_key`의 기존 결과를 확인한다. 예를 들어 같은 참가 건·단계·접수 슬롯과 제출 버전의 전송은 동일 효과이고, 응답 유실은 슬롯 자체를 잠근다.

```mermaid
sequenceDiagram
  participant S as Slack
  participant L as 로컬 CLI
  participant I as 명령 수신 서비스
  participant D as SQLite
  participant H as Head
  S->>I: event_id와 thread
  I->>D: 명령과 outbox 원자 기록
  I-->>S: 전송 ACK
  H->>D: 대상 정책 검사 후 실행
  L->>I: 같은 참가 건 조회 또는 중단
  I->>D: 조회 또는 우선 중단 예약
  I-->>L: 같은 결정과 진행 상태
  D-->>I: outbox에서 응답 조회
  I-->>S: 스레드 응답과 링크
```

Slack outbox는 `request_id`와 알림 종류/버전으로 중복을 줄이고, 429 Retry-After 및 채널 속도를 지킨다. 전송 응답 유실 시 응답 참조·허용된 스레드 조회로 확인하고, 확인할 수 없으면 갱신 큐에 표시한다. 알림 전송과 업무 효과의 중복 방지는 독립적이다. Slack 장애 때 로컬 직접 대화에서 작업을 중단할 수 있다. 보고는 접수, 진행, 마감, 결과, Owner 할 일, 권한 있는 Notion/보관 링크를 원천 스레드나 개인 채널에 전달한다. [메시지 전송 API](https://docs.slack.dev/reference/methods/chat.postMessage/), [운영 복구](../architecture/operations.md)
