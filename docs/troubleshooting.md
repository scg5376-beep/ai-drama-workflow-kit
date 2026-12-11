# 막혔을 때

먼저 Claude Code 에게 **오류 문장을 그대로 붙여 넣고 «이거 뭐야, 고쳐줘»** 라고 해 본다. 대부분 그걸로 풀린다.

## 설치

| 증상 | 해결 |
|---|---|
| `winget` 없음 | Microsoft Store → «앱 설치 관리자» 설치/업데이트 |
| PowerShell «스크립트를 실행할 수 없습니다» | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| 방금 설치했는데 «찾을 수 없음»(python·ffmpeg·code 등) | 터미널과 Claude Code 를 껐다 켠다(프로그램 위치 목록이 새로 읽힘). 그래도 안 되면 PC 재시작 |
| `python` 을 치면 Microsoft Store 가 열림 | `py -3.12` 를 쓰거나: 설정 → 앱 → 고급 앱 설정 → 앱 실행 별칭 → python.exe·python3.exe 끄기 |
| pip 설치 중 오류(Mac «externally-managed») | 스크립트가 `--break-system-packages` 로 다시 시도한다. 그래도 안 되면 Claude Code 에게 «가상환경(venv)으로 설치해줘» |
| Blender 가 «없음» | 설치는 됐지만 PATH 에 없을 뿐일 수 있다 — check_env 가 기본 설치 위치까지 찾아 경로를 알려 준다 |
| `npm install` 이 오래 걸림 | Remotion 은 약 800MB(브라우저 포함)를 받는다. 기다리면 된다 |
| Whisper 모델 내려받기 실패 | 인터넷 확인 후 `python setup/check_env.py --whisper` 다시 |

## Claude Code

| 증상 | 해결 |
|---|---|
| 한국어로 안 답함 | 전역 규칙(`~/.claude/CLAUDE.md`)이 들어갔는지 확인 — Claude Code 에게 «전역 규칙 파일 보여줘» |
| 대화가 길어져 앞일을 잊음 | 정상이다. `/start-work` 로 작업일지·경로대장을 다시 읽게 한다. 중요한 건 `/end-work` 로 자주 기록 |
| 확인 창이 너무 자주 뜸 | 자주 쓰는 안전한 명령은 «다시 묻지 않기(Always allow)»를 골라도 된다. 지우기·돈 드는 생성은 계속 묻게 둔다 |
| 힉스필드 도구가 안 보임 | Claude Code 안에서 `/mcp` → 상태 확인 → 로그인. claude.ai 커넥터 방식이면 같은 계정인지 확인 |

## 생성·편집

| 증상 | 해결 |
|---|---|
| «돈 드는 생성을 막았습니다» | 정상 동작. 적힌 이유(대사 오타·견적 없음 등)를 Claude Code 가 고치게 한다 |
| 영상이 1초마다 «툭» 걸림 | `도구/겹친장_빼기.py` 를 안 거쳤다 |
| 컷 이음이 튐 | 이음 검사판을 다시 보고, 같은 크기 대신 «클로즈업으로 끊기»(연출사전 예시 2) |
| 대사가 깡통·울림 소리 | 대사 위에 필터가 걸렸다 — `docs/규칙_목소리.md` §4 |
| 얼굴이 AI 같음 | 지시문의 sharp/crisp 제거 · 필름 질감 0.5 · 확대 시 선명화 끄기 — `docs/규칙_시작그림.md` §5 |
