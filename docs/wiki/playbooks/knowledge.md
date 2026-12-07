# LLM Wiki와 기간별 보고

| 저장소 | 원본 책임 |
| --- | --- |
| SQLite | 현재 업무 상태, 명령, 이벤트, 자격/evaluation/결정, 대외 효과, 비용 |
| 비공개 Git Wiki | 설명·해석·연구·결정 근거·회고·교훈. 공개 저장소의 Phase 0 설계는 공개 가능 문서만 |
| 원본·산출물 저장소 | 원문 공고/첨부, 실제 발송 버전, 접수와 결과 증빙의 바이트 |
| Notion | 운영 투영과 링크, 사용자 메모 |

Wiki 경로는 `architecture/`, `teams/`, `integrations/`, `policies/`, `competitions/`, `ideas/`, `projects/`, `research/`, `experiments/`, `submissions/`, `artifacts/`, `decisions/`, `lessons/`, `playbooks/`, `daily/`, `weekly/`, `monthly/`를 갖는다. 기록이 생길 때 해당 경로를 생성한다. [인덱스](../README.md)와 [변경 로그](../CHANGELOG.md)를 함께 갱신한다.

```yaml
id: lesson-demo-01
type: lesson
status: draft
created_at: 2026-12-07T09:00:00+09:00
updated_at: 2026-12-07T09:00:00+09:00
sources: [evidence-demo-01]
related: [cmp-demo, idea-demo]
confidence: provisional
recheck_at: null
```

합성 front matter 예다. 운영 문서에 붙이는 evidence ID에서 원문 위치와 확인 시각을 조회할 수 있어야 한다. Ingest는 원문과 요약을 분리하고 hash와 중복을 확인한다. Query는 인덱스·ID 링크·본문 검색으로 공모전/아이디어·결정·출처를 찾아, 인용할 버전을 반환한다. Update는 현재 사실과 기존 판단의 이유를 함께 유지하고 모순과 미확인을 명시한다. Lint는 링크·중복 ID·고아 문서·근거 접근·오래된 정책/상충·기록과 운영 원본 일치를 검사하고, 문제는 작업 큐로 보낸다. LLM Wiki 원본의 원자료·정리 문서·운영 규칙 패턴을 참고했다. [LLM Wiki 패턴](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)

## Daily → Weekly → Monthly

- Daily `daily/YYYY-MM-DD.md`. KST 기준 국내외 발견·변경·자격, 결정과 사용자 지시, 아이디어/앱, 작업·이슈·실험, 제출·접수·결과·산출물, 비용과 다음 행동을 이벤트 ID로 연결한다.
- Weekly `weekly/YYYY-Www.md`. ISO 8601 월요일 시작, 첫 목요일을 포함하는 주의 주차 연도를 쓴다. 국내·해외 진행과 결정, 아이디어, 미해결·반복 장애, KPI와 실험, 제출·탈락·수상, 비용·Owner 시간, 다음 주 우선순위와 장기 교훈을 분석한다.
- Monthly `monthly/YYYY-MM.md`. 발견/적격/실제 접수와 제출/결과 대기·탈락·미수상·수상, Grade와 결과, 재사용, 비용/병목, 다음 전략을 집계한다. 표본이 적으면 관측 건수와 결과 대기 수를 같이 보여준다. 월간은 주간 요약의 합계 대신 원본 ID와 KST 발생 구간을 사용한다.

집계는 각 기간에 대해 `[start_utc, end_utc)`와 as-of를 고정한다. 발생/접수/공식 발표 시각과 우리 확인 시각을 분리한다. 제출 건수는 distinct `submission_id`의 접수 확인 기준, 비용은 distinct `usage_id`의 과금 발생일 기준, 미결과는 기간 말 snapshot으로 계산한다. 주간이 월을 교차해도 같은 ID를 두 달에서 발생 건수로 세지 않는다. 뒤늦은 결과와 정정은 이번 주의 발견 이벤트로 보여주면서 실제 발표 시각의 월간에 revision을 남긴다. 당시 보고의 판단과 근거를 보존한다. 반복 원인을 찾아 lesson, playbook, policy에 반영하되 정책 변경 권한은 Owner에게 있다. [계측](../architecture/operations.md)
