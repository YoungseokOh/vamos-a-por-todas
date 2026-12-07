# 기존 Orca Dev Team 연동

## 확인한 경계

설치된 Orca 1.4.292의 도움말 및 팀 프로필을 읽었다. `orca agent installed/list/show/read` 및 `orca orchestration`의 Run/Task/Dispatch 조회, bounded 결과 조회, send/check/reply, worker stop 및 retry 도움말이 있다. 개발 증거와 상태는 아래 매핑으로 통합한다. 클라이언트 호출 성공, Orca 요청 수락, 작업 완료, 결과 검수는 별개의 이벤트다. 실제 worker 시작·중단·장애 복구는 Phase 3 검증이다. [Orca CLI](https://orca.dev/docs/cli/reference), [환경과 모델 경로](../research/environment.md)

| 필요 기능 | 설치 근거와 운영 설계 |
| --- | --- |
| 요청·병렬화 | `run-create`, `task-create`, `worker-start`와 팀 S/M/L 설정. 실제 worker 수는 Run과 빌드 한도 내 예약. 설치 도움말은 OpenCode 모델 지정에 기존 워크스페이스·검증된 실행 호스트 CLI·사용 가능한 모델을 요구하고 별도 `--effort`를 지원하지 않음 |
| 진행·결과 | `run-show`, `task-list`, `worker-show`, `worker-read`, `agent read`. 로그와 산출물은 어댑터가 checksum과 Git을 검증 |
| 중간 보고·메시지 | orchestration mail과 Task/Dispatch 식별자. Director는 Run mailbox, worker는 정확한 활성 Dispatch 조회 후 발송. 종료 Dispatch를 대상으로 보내면 후속 Task가 생길 수 있어 `worker-show`와 receipt를 대조. 수락 후 답변/처리 증거를 별도 기록 |
| 중지·재개 | `worker-stop`, 재시도 후보 `worker-start --retry-of`, coordinator `run-use`. 재부팅 후 동일 Run 재연결과 프로세스 중단 근거는 실제 테스트 필요 |
| 공간과 Git | `worktree list/show`, Git status/commit을 읽어 근거로 남김. 참가별 별도 경로, 허용 경로 확인, 원본 앱은 읽기 전용 |
| 비용·실험 | 모델 영수증·사용량 수집과 실험 스키마는 어댑터 책임. 설치 도움말만으로 완전 통합 과금과 실험 수집 지원을 확정할 수 없음 |

## 비Claude 전용 Run 프로필

기본 Director는 Claude Opus 5.5이며 Architect/Repairer도 Claude를 사용한다. Codex·Antigravity의 공용 fallback이나 명시적 UX Strategist/Debugger backup에 Claude가 있다. 기본 Dev Team 스킬 시작 루틴은 그대로 호출하면 정책 위반이다.

Phase 3에서 **공용 설정을 수정하지 않는 프로젝트별 프로필**을 만들어 Orca의 기존 Run/Task/Dispatch, 역할과 리뷰 게이트를 재사용한다. Codex Director를 첫 시작부터 명시 지정하고 Engineer/Builder/Auditor/검증 가능한 OpenCode 지원 역할만 우선 등록한다. 기존 Codex Director backup은 프로필 참고 자료이며 자동 quota fallback은 우회한다. 어댑터의 모델 허용 목록이 직접 시작, 후속 메시지 wake, 재시도, 내부 하위 워커 및 fallback 모두를 검증한다. 공용 스킬의 자동 fallback이 격리된다는 증거를 얻을 때까지 연결을 실행할 수 없다. 유효 모델 입증은 launchArgs, 실제 응답의 provider/model/variant 영수증과 allowlist를 대조한다. 설계용 Qwen 스모크는 Dev Team 라이브 Run 검증과 별개다.

## 입출력과 복구

요청은 `request_id, competition_id, participation_id, idea_id, task_id, spec_revision, policy_version, rule_snapshot_id, requirements[], success_criteria[], prohibited_actions[], wiki_refs[], source_project_refs[], workspace_ref, allowed_paths[], deadline, resource_budget, deliverables[], verification, return_schema`를 담는다. 역할 지시에는 작업 시작·중단 조건과 owner 활동, 실험 재현 조건을 포함한다. 반환은 `run_id, dispatch_id, task_id, status, effective_provider_model, commit_sha, changed_paths[], artifacts[], experiment_refs[], verification_results[], usage_refs[], blockers[]`다. 공모전 일정·정책의 최종 판단은 Head, 내부 하위 기술 업무는 Director가 맡는다.

외부 Run/Task/Dispatch와 원본 task_id 매핑을 저장한다. 지원하는 돌연 오류에는 같은 mutation request ID와 `request-show`를 사용한다. 새 Dispatch 전 기존 접수·출력·liveness 확인, 쓰기 경계와 base revision 복원, 기존 worker의 쓰기 슬롯 해제를 요구한다. 출구는 artifact manifest 및 재현 증거를 Head가 확인한 시점이다. Orca 응답이 지연되면 읽기 대조 후 안전한 지점부터 재개하고, 판단이 어려우면 `RECONCILING`과 Owner 조회를 유지한다. Scope 적합한 사용자 명령은 큐에서 해당 Run을 우선 중단한다.
