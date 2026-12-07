# Phase 1 국내 탐색·자격 시험

2026-12-07 KST · Mac mini · Python 3.14.5 및 SQLite 3.54.1

공식 과거 공고를 정규화한 입력을 SQLite에 재생하고, 별도 프로세스에서 동일한 Head 조회를 재현했다. 입력은 공개 공고 2건 및 합성 4건이다. 실제 모집이나 Owner의 전체 자격을 판정하는 운영 자료로 사용하지 않는다.

| 사례 | 관측 결과 |
| --- | --- |
| 서울시 2026 공고와 공식 FAQ | 하나의 공모전, 근거 URL 2개. 마감 2026-05-13 18:00 KST, 개인 참가 허용 문구 확인, 나머지 요건은 미확인 |
| 행정안전부 제14회 통합공고 개정 | 45→44개 기관 예선을 별도 revision으로 저장. 초판 수치는 수정 공고가 인용한 값이다. 구 revision을 다시 가져와도 최신은 44개 |
| 합성 적격·제품형 | `ELIGIBLE`, 83점/A, `PURSUE` 내부 시험 결과 |
| 합성 2~4인 필수 | `INELIGIBLE`, `DECLINE`, 만점 입력이 있어도 Grade 없음 |
| 합성 1~4인, 본선 규정 미확인 | `NEEDS_VERIFICATION`, `INVESTIGATE`, Grade 없음 |
| 합성 적격, 일부 평정 미확인 | `ELIGIBLE`, `INSUFFICIENT_EVIDENCE`, 15~100점 범위, Grade 없음 |

공식 페이지 두 곳을 HTTP 200으로 다시 조회했고 서울 공고번호·개인 허용 문구, 행안부 수정 공고번호·44개 표기를 확인했다. [서울시 제2026-832호](https://www.seoul.go.kr/news/news_notice.do?nttNo=453937), [행정안전부 제2026-898호](https://www.mois.go.kr/frt/bbs/type013/commonSelectBoardArticle.do?bbsId=BBSMSTR_000000000006&nttId=127805)

## 재현

Python 3.10+ 표준 라이브러리만 사용한다. 저장소 루트에서 실행한다.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
trial_dir=$(mktemp -d)
python3 tools/phase1_trial.py --db "$trial_dir/trial.sqlite" replay tests/fixtures/phase1.json
python3 tools/phase1_trial.py --db "$trial_dir/trial.sqlite" show
```

테스트 7개는 자격 우선, 평정 누락과 역사 자료 처리, Grade 경계, 중복과 개정 재생, 충돌 시 트랜잭션 롤백, CLI 재시작 후 조회를 검사한다. 시험판은 수동 큐레이션한 입력을 사용하며 정기 탐색, 일반 공고 파서, 운영 Head 대화, 실시간 연동은 후속 구현 범위다.

## OpenCode Go 실행 확인

- `opencode-go/deepseek-v4.1-flash`에서 합성 자격과 점수 검토 응답을 확인했다. 모델은 일부 미확인을 `NEEDS_REVIEW`로 표현했다. 실행 결과의 정규 상태는 정책에 따른 `NEEDS_VERIFICATION` 또는 `INSUFFICIENT_EVIDENCE`다.
- `opencode-go/muse-spark-1.3-contributor`에서 개정 재생과 2인 필수 사례 검토 응답을 확인했다. 해당 플랜의 학습 조건을 고려해 합성 입력만 사용했다.
- 임시 OpenCode 설정에서 모델을 명시하고 숨은 유지관리 역할도 같은 모델로 지정했다. 도구·하위 작업·fallback을 차단했다. 모델 응답은 교차 검토에만 사용했고 자격과 Grade는 Python 규칙과 테스트로 확인했다. [OpenCode Go 모델 조건](https://opencode.ai/docs/console/go/#privacy)

## 계측과 재검토

Head CLI JSON의 `counts`는 최신 공모전 수 6건, 저장 revision 7건, 적격 2건·부적격 1건·미확인 3건, 점수 산출 1건을 보여준다. 분모는 중복을 제거한 최신 후보이며 `kind`로 과거와 합성을 분리할 수 있다. 가져오기 시작은 CLI 명령, 성공은 출력과 종료 코드 0, 실패는 오류 메시지와 비정상 종료로 조회한다. 롤백 테스트로 이전 수치가 유지되는 것을 확인했다. 운영 표본은 아직 없으며 실제 공식 출처 첫 10건 또는 첫 운영 주간에 미확인 비율, 중복률, 재확인 시간과 출처별 실패를 검토한다. [운영 계측](../architecture/operations.md)
