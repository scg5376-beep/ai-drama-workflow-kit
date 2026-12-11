# AUTO_SETUP — Claude Code 용 자동 세팅 지시서

> **이 문서를 읽는 Claude Code 에게.**
> 사용자는 터미널·코딩을 모르는 사람이다. 아래 순서를 **위에서부터 하나씩** 진행하고, 단계마다 무엇을 했는지 **한국어로 짧게(표·한두 줄)** 알린다.
> 영어는 명령어·파일명·프로그램 이름에만 쓴다. 전문 용어가 나오면 괄호로 한 줄 풀이를 붙인다.
> 사용자가 해야 하는 일(로그인 창 클릭, 비밀번호 입력, 관리자 권한 «예»)이 있으면 **멈추고 정확히 무엇을 누르라고** 말한 뒤 기다린다.

## 지켜야 할 것

- **지우거나 덮어쓰지 않는다.** 이미 있는 파일(특히 `~/.claude/CLAUDE.md`, `~/.claude/settings.json`)은 내용을 먼저 보여 주고 «합칠까요?»를 묻는다.
- **돈 드는 일은 하지 않는다.** 이 세팅에서 힉스필드 생성(영상·이미지·음성)은 한 번도 부르지 않는다. 연결 확인은 잔액·목록 조회 같은 무료 호출로만.
- **설치는 이 저장소의 스크립트로만** 한다. 다른 곳에서 찾은 설치 명령을 섞지 않는다.
- 실패하면 같은 명령을 3번 넘게 되풀이하지 말고, 오류 문장을 한국어로 풀어 사용자에게 보여 준 뒤 [`../docs/troubleshooting.md`](../docs/troubleshooting.md) 에서 맞는 항목을 찾는다.

---

## 0단계 — 위치·환경 확인

1. 이 저장소가 내려받아진 폴더(이하 `KIT`)를 확인한다. 아직 없다면:
   ```
   git clone https://github.com/scg5376-beep/ai-drama-workflow-kit "$HOME/ai-drama-workflow-kit"
   ```
   git 이 없어 실패하면(Windows) `winget install --id Git.Git -e --accept-package-agreements --accept-source-agreements` 뒤 다시.
2. 운영체제를 확인하고 사용자에게 알린다: «Windows 11 입니다 / macOS 입니다 — 이제 필요한 프로그램을 설치합니다(20~40분)».

## 1단계 — 프로그램 설치 (자동)

| 운영체제 | 실행 |
|---|---|
| Windows | `powershell -ExecutionPolicy Bypass -File "KIT/setup/install_windows.ps1"` |
| macOS | `bash "KIT/setup/install_mac.sh"` |

- 오래 걸리므로 백그라운드로 돌리고 끝나면 결과 표를 사용자에게 보여 준다.
- Windows 에서 «이 앱이 디바이스를 변경하도록 허용하시겠어요?» 창이 뜨면 **«예»를 눌러 달라고** 미리 말해 둔다.
- 설치되는 것: Git · Python 3.12 · Node.js · VS Code · FFmpeg · GitHub CLI · Blender · Python 패키지(faster-whisper 받아쓰기, OpenCV 등) · VS Code 확장(Claude Code, Python, 한국어 화면).

## 2단계 — 확인

```
python KIT/setup/check_env.py --whisper
```
(Windows 에서 `python` 이 안 잡히면 `py -3.12 KIT/setup/check_env.py --whisper`)

- ❌ 가 있으면 표의 «고치는 법»대로 고친다. 방금 설치한 프로그램이 ❌ 이면 PATH(프로그램 위치 목록)가 아직 안 바뀐 것이다 → 사용자에게 «Claude Code 를 `/exit` 로 끄고, 터미널을 새로 연 다음 `claude --continue` 로 다시 들어와 주세요» 라고 안내한다.
- Whisper 모델은 처음 한 번 약 1.5GB 를 내려받는다(무료). 시간이 걸린다고 미리 말한다.

## 3단계 — Claude Code 전역 세팅 (모든 작업에 공통)

```
python KIT/setup/claude_global.py
```
먼저 바뀔 내용을 사용자에게 보여 준 뒤 `--적용` 으로 다시 실행한다. 들어가는 것:
- **상태줄**: 대화 기억(컨텍스트) 막대 + 5시간·주간 사용량. 이미 상태줄이 있으면 그대로 둔다.
- **(Windows) 경로 신뢰 고침 훅**: VS Code 에서 열면 폴더 경로가 소문자 `c:/` 로 따로 등록돼 상태줄·훅이 안 도는 문제를 막는다.
- **전역 규칙** `~/.claude/CLAUDE.md`(한국어로 답하기 · 돈 드는 일은 승인 뒤 · 추측 금지 · 기억은 파일에) — 파일이 **없을 때만** 복사.
  **이미 있으면** 덮어쓰지 말고 «이미 전역 규칙이 있습니다. 키트 규칙(`KIT/setup/global/CLAUDE.md`)을 맨 아래에 덧붙일까요?» 묻고 «예»일 때만 덧붙인다.

## 4단계 — 새 드라마 작업 폴더 만들기

1. 사용자에게 묻는다: «만들 드라마 제목(가제여도 됩니다)은 무엇인가요? 폴더는 바탕화면에 만들까요?»
2. 실행:
   ```
   python KIT/setup/new_drama.py "<제목>" "<위치(기본: 바탕화면)>"
   ```
3. git 첫 커밋이 «이름·메일 설정 필요»로 실패하면 사용자 이름을 물어 `git config --global user.name`, 메일은 GitHub 의 비공개 메일(noreply)이나 사용자가 원하는 것으로 `user.email` 을 설정하고 다시 커밋한다.
4. 편집용 Remotion 준비(자막·제목 카드):
   ```
   cd "<새 폴더>/편집_리모션" && npm install
   ```
   (인터넷에서 약 800MB(영상 렌더용 브라우저 포함)를 받는다. 실패해도 나머지 작업에는 지장 없다고 알린다.)

## 5단계 — 영상 서비스 연결 (사용자 클릭 필요)

먼저 묻는다: «영상은 힉스필드와 드리미나 중 무엇을 쓰나요?»
- **드리미나**면 연결할 것이 없다(공식 MCP·API 없음, 자동 조작은 약관 위반). [`../docs/dreamina.md`](../docs/dreamina.md) 의 반자동 방식을 3줄로 설명하고, 새 드라마 폴더 `CLAUDE.md` «작품 기본값»의 영상 서비스 칸에 «드리미나(반자동)»이라고 적은 뒤 6단계로 간다. 비공식 MCP·브라우저 자동화는 설치하지 않는다.
- **힉스필드**면 아래대로.


[`../docs/higgsfield.md`](../docs/higgsfield.md) 대로 안내한다. 요약:

1. **(추천) claude.ai 커넥터**: 브라우저에서 claude.ai → 설정 → 커넥터 → «커스텀 커넥터 추가» → URL `https://mcp.higgsfield.ai/mcp` → 힉스필드 계정으로 로그인 허용.
   Claude Code 가 같은 claude.ai 계정으로 로그인돼 있으면 다음 실행부터 힉스필드 도구가 보인다.
2. (대안) Claude Code 에만 붙이기:
   ```
   claude mcp add --scope user --transport http higgsfield https://mcp.higgsfield.ai/mcp
   ```
   그 뒤 Claude Code 안에서 `/mcp` → higgsfield → 로그인.
3. 연결 확인은 **무료 호출(잔액 조회·모델 목록)만** 한다. 생성 호출 금지.

## 6단계 — VS Code 세팅 (자세한 이유: [`../docs/vscode.md`](../docs/vscode.md))

0. **한글화** — VS Code 메뉴·화면을 한국어로(한국어 언어 팩 + 표시 언어 `"locale": "ko"`) + git 한글 파일 이름 깨짐 방지:
   ```
   python KIT/setup/vscode_setup.py 한글
   python KIT/setup/vscode_setup.py 한글 --적용
   ```
   사용자가 이미 VS Code 를 열어 둔 상태면 «VS Code 창을 전부 닫았다가 다시 열어야 한국어로 바뀝니다»라고 알린다.
1. 내 VS Code 전체 설정 — 바뀔 내용을 보여 주고 `--적용`:
   ```
   python KIT/setup/vscode_setup.py 사용자설정
   python KIT/setup/vscode_setup.py 사용자설정 --적용
   ```
   (Claude 창을 아래 패널에 · 시작 화면 끔 · 자동 저장 등. 이미 있는 값은 그대로 둔다.)
2. 추천 확장 설치:
   ```
   python KIT/setup/vscode_setup.py 확장
   ```
3. 작업 영역(여러 작품을 한 창에)에 새 폴더 추가 — 사용자에게 «바탕화면 `작업.code-workspace` 에 이 작품을 추가할까요?» 묻고 «예»면:
   ```
   python KIT/setup/vscode_setup.py 작업영역 "<새 폴더>" "<제목>" --적용
   ```
4. 새 드라마 폴더 안 `.vscode/`(자동 세션 이어받기 · 한글 깨짐 방지 · 추천 확장)는 이미 들어 있다.
5. 열기: 작업 영역을 만들었으면 `code "<작업.code-workspace 경로>"`, 아니면 `code "<새 폴더>"`.

사용자에게 안내:
- 처음 열 때 «이 폴더의 작성자를 신뢰하십니까?» → **«예, 신뢰합니다»**.
- «Allow Automatic Tasks(자동 작업 허용)?» → **허용**. 그러면 다음부터 폴더를 열 때마다 Claude 가 아래 패널에서 지난 대화를 이어서 자동으로 뜬다.
- «추천 확장을 설치할까요?» → **모두 설치**.
- 지금 이 터미널의 Claude Code 는 `/exit` 로 끄고, 이제부터는 VS Code 안에서 쓴다.

## 7단계 — 마무리 보고

아래 표를 채워 사용자에게 보여 준다.

| 항목 | 상태 |
|---|---|
| 프로그램 설치 | check_env 결과 요약 |
| 전역 세팅 | 상태줄 · 경로 신뢰 훅 · 전역 규칙 (새로 넣음 / 덧붙임 / 이미 있음) |
| 드라마 작업 폴더 | 경로 |
| 힉스필드 | 연결됨(잔액 n) / 아직 |
| VS Code | 사용자 설정 · 확장 · 작업 영역 · 열림 |

그리고 «이제 이렇게 말해 보세요» 예시를 준다:

```
/start-work
이번 드라마는 «(한 줄 소개)» 야. 세계관·인물 바이블부터 같이 잡자.
```

끝으로 사용자에게 한 줄로 알린다: «작업 폴더의 `docs/길라잡이.md` 가 모든 규칙의 지도이고, 세션을 열거나 대화가 길어져 요약될 때마다 자동으로 다시 읽힙니다.»
그리고 [`../docs/step3-first-drama.md`](../docs/step3-first-drama.md) · [`../docs/guide-system.md`](../docs/guide-system.md) 를 읽어 보라고 안내한다.
