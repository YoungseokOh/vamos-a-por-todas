# 실제 환경 조사

조사일 2026-12-07 KST. 설치 확인, CLI 도움말, 읽기 전용 조회, 로컬 모델 응답을 근거로 한다.

| 구분 | 확인된 사실 | 해석 또는 미확인 |
| --- | --- | --- |
| 대상 | 로컬 Orca 저장소/작업 목록과 디렉터리에서 대상 checkout을 찾지 못해 공개 `YoungseokOh/vamos-a-por-todas`를 `~/Projects/vamos-a-por-todas`에 clone. 시작 당시 `main`, `f837caa`, 파일 README 1개, 깨끗한 상태 | 기존 README의 비전을 보존해 설계 인덱스를 연결 |
| 호스트 | Mac mini Mac16,11 · M4 Pro 14코어 · RAM 64GB · arm64 · macOS 27.2.1 (26B131), 데이터 볼륨 약 82GiB 여유 조사 스냅샷 | 빌드, 모델, 아티팩트 디스크 할당은 실측 후 설정 |
| 실행 환경 | Codex CLI 0.173.0, OpenCode CLI 2.4.4, Antigravity `agy` 1.5.25, Node 26.0.0, Python 3.14.5의 SQLite 3.54.1, macOS CLI SQLite 3.54.0, `pdftotext` | 공식 PDF·HWPX 각 1건의 일부 텍스트를 추출했다. HWP 전용 `hwp5txt`는 PATH에서 미확인. 다양한 양식·표·OCR은 Phase 1 검증 |
| 스케줄 | launchd, 사용자 LaunchAgents에서 oMLX, 기존 시장 다이제스트 작업 및 self-hosted runner 확인. Orca `automations list` 4개를 읽음 | 공모전 일정은 설계 제안. 기존 스케줄과 공유 설정을 작업에 요구하지 않음. 로그인 전 복구 및 절전 동작은 테스트 필요 |
| Orca | `/Applications/Orca.app`, 1.4.292, desktop/runtime 응답, CLI는 애플리케이션 Resources 하위. `agent installed`에 Codex/OpenCode/Antigravity 등이 표시됨. 연결된 추가 환경 목록 0건. 최근 Run 3건 읽기 성공 | 실제 선택 계정/자원/Run 전환은 개발 연동 단계에서 검증 |
| Dev Team | `~/.agents/skills/orca-dev-team/config/`의 agents/fallbacks/limits. 14 primary 역할, S/M/L 동시 worker 2/4/6과 시작 한도 10/30/60. Director·Architect Claude Opus, Repairer Claude Sonnet, Engineer/Builder/Auditor Codex Sol, Diagnostic Reviewer/QA Codex Luna, Designer/UX Gemini, Triage/Craftsman OpenCode DeepSeek, Impact Analyst OpenCode Muse Spark | 설치 구성 사실. 사용자 정책 충족을 위해 Claude fallback과 데이터 학습 조건이 있는 Contributor 경로를 운영 허용 목록에서 검토하고, 비Claude Director를 별도 지정 |
| projects 경로 | 홈 기준 실제 경로는 `~/Projects`. 대소문자 표기는 같은 inode. 초기 clone 이후 숨김 제외 상위 폴더 99개, 바로 아래 Git 체크아웃 80개, README 발견 72개 | [표본 조사](../projects/inventory.md)의 기능·권리와 전체 출시 상태의 구별 |
| 외부 채널 | Slack Events/Socket Mode, Notion data sources와 현재 버전 문서를 확인 | 설치나 전송, 페이지 생성 없이 API 계약을 검토. [Slack](../integrations/command.md) · [Notion](../integrations/notion.md) |

## 이번 설계의 모델 확인

전역 OpenCode는 OpenCode Go DeepSeek 기본 모델, 오케스트레이터, 플러그인과 보조 경로를 포함한다. 설계 조사에는 임시 XDG config/data/state/cache와 `--standalone` 구성을 사용했다. 각 실행은 로컬 모델 한 개만 선택하고 플러그인·MCP·서브에이전트·자동 fallback과 도구 권한을 제한했다. 유지관리 역할(제목·요약·압축)도 같은 로컬 모델로 지정했다.

| 조사 | 실제 경로와 결과 |
| --- | --- |
| 스모크, 출처와 연동 자료 정리 | `omlx-local/qwen3.8-27b-uncensored` → oMLX의 `Qwen3.8-27B-Uncensored-4bit` 및 로컬 draft `Qwen3.8-27B-DFlash2`. 모델 목록과 서버 생성 로그를 대조. 공식 근거와 추정 구분, 서울시 예선 관계, Slack 전송 ID와 Notion 재조회 점검 |
| 프로젝트 후보와 상태 계약 교차 검토 | oMLX에 지연된 두 요청을 정리한 뒤 LM Studio의 이미 설치된 `qwen3.6-35b-a3b-ud-mlx`를 임시 식별자로 로드해 OpenCode에서 호출. 신청·제출이 같은 경우 상태 동기화, 불확실한 외부 효과 차단, WriteTOPIK와 korlint 결합 가설을 설계에 반영 |
| 문서 연결과 시나리오 대조 | 같은 LM Studio 경로에서 Wiki 인덱스와 검증표 번호를 교차 검토. Codex가 내부 링크와 Mermaid 구문을 별도로 검사 |

Antigravity는 설치를 확인했다. 이번 독립 검토는 두 OpenCode 로컬 경로와 Codex로 수행했다. Codex가 출처와 서술을 최종 책임진다. [OpenCode 설정](https://opencode.ai/docs/config/), [OpenCode 에이전트 옵션](https://opencode.ai/docs/agents/)

런타임 프로필은 [운영](../architecture/operations.md)과 [Orca 어댑터](../integrations/orca.md)에서 별도로 제안한다. Provider·모델 ID·fallback을 라이브 실행 영수증까지 대조해야 한다.
