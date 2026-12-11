# VS Code 세팅 — 실제로 쓰는 방식 그대로

> 자동 세팅(STEP 2)이 아래를 다 해 준다. 이 문서는 «무엇이 왜 그렇게 돼 있는지»와 손으로 고치는 법이다.

## 화면 배치

```
┌──────────────┬──────────────────────────────────────┐
│ 탐색기        │  열어 둔 파일 (대본·규칙·그림 미리보기)    │
│ (작품 폴더들)  │                                      │
│              ├──────────────────────────────────────┤
│              │  아래 패널: Claude Code  |  터미널        │
└──────────────┴──────────────────────────────────────┘
  상태줄: 대화 기억 [████░░░] 42%  ·  사용량 5시간 63% · 주간 21%
```

- **Claude Code 는 아래 패널**에 둔다(`claudeCode.preferredLocation: panel`). 위에서 대본·그림을 보면서 아래에서 대화한다.
- 폴더를 열면 **Claude 세션이 자동으로 이어진다** — 어제 하던 대화가 그대로 뜬다.
- **상태줄**의 «대화 기억»이 80% 를 넘으면(빨강) `/end-work` 로 기록하고 새 대화를 시작한다. 자동 요약되면 앞일을 잊기 때문이다.

## 세 군데에 나눠 들어간 설정

| 어디 | 파일 | 들어간 것 | 만드는 것 |
|---|---|---|---|
| 내 VS Code 전체 | `~/.vscode/argv.json` + 언어 팩 | **메뉴·화면 한국어**(`"locale": "ko"`) · git 한글 파일 이름 깨짐 방지 | `setup/vscode_setup.py 한글 --적용` |
| 내 VS Code 전체 | 사용자 `settings.json` | Claude 창 아래 패널 · 시작 화면 끔 · 화면 낭독기 안내 끔 · 자동 저장 · 여러 줄 붙여넣기 경고 끔 | `setup/vscode_setup.py 사용자설정 --적용` |
| 작품 폴더 하나 | `<작품>/.vscode/settings.json` | 자동 세션 이어받기 허용 · 터미널 한글 깨짐 방지(PYTHONUTF8) · 영상·node_modules 검색 제외 · 문서 줄바꿈 | 새 드라마 폴더에 처음부터 들어 있음 |
| 작품 폴더 하나 | `<작품>/.vscode/tasks.json` | 폴더 열면 `claude --continue` (이어 갈 대화가 없으면 새로) | 〃 |
| 작품 폴더 하나 | `<작품>/.vscode/extensions.json` | 추천 확장 목록 → «모두 설치» 알림 | 〃 |
| 여러 작품 묶음 | 바탕화면 `작업.code-workspace` | 작품 폴더들을 이름 붙여 한 창에 | `setup/vscode_setup.py 작업영역 "<폴더>" "<이름>" --적용` |
| Claude Code 전체 | `~/.claude/settings.json` | 상태줄 · (Windows) 경로 신뢰 고침 훅 | `setup/claude_global.py --적용` |

스크립트는 모두 **이미 있는 값은 덮어쓰지 않고 없는 것만 더하며**, 고치기 전 원본을 `.bak-날짜` 로 남긴다. `--적용` 없이 돌리면 바뀔 내용만 보여 준다.

## 확장(Extensions)

| 확장 | 왜 |
|---|---|
| Claude Code (`anthropic.claude-code`) | VS Code 안에서 Claude Code 와 대화·변경 내용 보기 |
| 한국어 언어 팩 | 메뉴를 한국어로 |
| Python | 도구 스크립트 읽기·실행 |
| Markdown All in One · Markdown GitHub 미리보기 | 규칙·작업일지·대본(.md)을 표까지 보기 좋게 — `Ctrl+Shift+V` 로 미리보기 |
| GitLens | 대본·규칙이 언제 어떻게 바뀌었는지 줄마다 보기 |

## 작품이 여러 개일 때 — 작업 영역 + «폴더마다 세션 하나»

- 작품마다 폴더 하나, 폴더마다 Claude 세션 하나. **한 폴더를 두 세션이 동시에 고치지 않는다.**
- `작업.code-workspace` 를 열면 모든 작품이 탐색기에 이름(예: «편의점의 밤», «학원물 2기»)으로 보인다. 일할 작품 폴더에서 Claude 를 연다.
- 새 작품을 만들면 Claude Code 에게 «이 폴더 작업 영역에 추가해줘»라고 하면 된다.

## 자주 묻는 것

| 증상 | 해결 |
|---|---|
| 메뉴가 아직 영어 | VS Code 창을 **전부** 닫았다 다시 연다. 그래도 영어면 `Ctrl+Shift+P` → `Configure Display Language` → `한국어` → 다시 시작 |
| git 에서 한글 파일 이름이 `"\354\236\221"` 같은 숫자로 보임 | `git config --global core.quotepath false` (한글화 스크립트가 해 줌) |
| 폴더를 열어도 Claude 가 자동으로 안 뜸 | `Ctrl+Shift+P` → `Tasks: Manage Automatic Tasks` → `Allow Automatic Tasks` (한 번만) |
| 자동으로 뜨는 게 싫음 | `<작품>/.vscode/settings.json` 의 `"task.allowAutomaticTasks"` 를 `"off"` |
| 상태줄이 안 보임 | Claude Code 를 껐다 켠다. Windows 에서 VS Code 로 열 때만 안 보이면 «경로 신뢰 고침 훅»이 들어갔는지 확인(`setup/claude_global.py`) |
| 터미널에 한글이 `???` | 작품 폴더 `.vscode/settings.json` 의 `PYTHONUTF8` 줄이 있는지 확인, VS Code 다시 열기 |
| Claude 창이 오른쪽 사이드바에 뜸 | 사용자 설정에서 `claudeCode.preferredLocation` 을 `panel` 로 (원래 다른 값이었다면 스크립트가 그대로 둔 것) |
| 맥에서 `code` 명령이 없음 | VS Code 에서 `Cmd+Shift+P` → `Shell Command: Install 'code' command in PATH` |
