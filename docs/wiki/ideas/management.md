# 독립 아이디어와 재사용

아이디어 출처는 Owner 제안, 국내외팀의 탐색, 기존 Android 및 다른 프로젝트, 이전 출품·탈락, 실험과 회고, 여러 프로젝트를 결합한 가설이다. 아이디어 성숙도는 `SEED` → `FRAMED` → `PROTOTYPED` → `VALIDATED` 또는 `PARKED`를 사용한다. 공모전별 후보와 개발 상태는 IdeaMatch와 Participation에서 사용한다.

`Idea`는 `idea_id, title, summary, problem, audience, solution, ai_contribution, differentiation, source_project_ids[], evidence_ids[], maturity, development_needed[], estimated_resources, competition_ids[], prior_entries[], award_history[], next_action`을 가진다. 이력은 변경될 수 있으므로 출처·아이디어 버전·실제 제출 ID와 함께 저장한다. `SourceProject`는 실제 경로, 저장소 식별자, 조회 commit/시각, 읽은 자료, 기능, 권리와 미확인을 담는다.

새 공모전에서는 규정·심사 항목·사용자 과업을 먼저 읽고, 문제/사용자/구현 범위/기존 UX 적합성을 기준으로 아이디어를 비교한다. 좋은 아이디어가 생기면 유사한 심사 목표와 기술 제약을 가진 국내외 출처를 역탐색한다. 아이디어 하나를 여러 공모전에, 한 공모전에 여러 아이디어를 연결할 수 있다. 똑같은 키워드보다 규정과 문제 동형성을 기록한다.

| 이전 자산 | 재사용 판단 |
| --- | --- |
| 아이디어/설계 원리 | 변형된 문제·사용자·검증 근거, 대회 신규성·중복 규정 검사 |
| 코드/화면/문서·데모 | 권리자와 의존성·이미지·폰트 라이선스, 예전 공개·출품 이력, 규정, 이동할 commit과 경로 확인 |
| 데이터 | 라이선스, 목적 제한·재배포·개인정보·훈련 허용, 데이터셋 버전과 증빙 확인 |

아이디어 적합성과 이전 출품 여부를 따로 확인한다. 기존 제출 이력이 문제면 해당 `IdeaMatch`와 재사용 후보를 보류/제외하고 아이디어 기록은 유지한다. 소스는 읽기 전용 참조하고 필요한 권리가 확인된 항목만 격리 작업 공간에서 사용한다. 기술 리포지토리와 공개 데모에는 출품 근거를 승인된 범위에서 인용한다. [표본 인벤토리](../projects/inventory.md), [규정 검사](../policies/entry.md).
