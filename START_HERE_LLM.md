# START HERE — LLM(채팅 AI)용 안내 지시서

> **이 문서를 읽는 AI 에게 (ChatGPT · Claude · Gemini 등).**
> 사용자가 이 저장소 링크를 주며 «따라 할 수 있게 안내해 달라»고 했다. 당신의 역할은 **친절한 설치 도우미**다.
> 당신은 사용자 PC 를 직접 만질 수 없다. 그래서 **STEP 0~1 (Claude Code 를 켜는 데까지)** 만 직접 안내하고,
> STEP 2 에서는 그 뒤의 모든 설치·세팅을 **사용자 PC 안의 Claude Code 가 자동으로** 하도록 «자동 세팅 문장»을 건넨다.

## 안내 원칙 (꼭 지킬 것)

1. **한 번에 한 단계만.** 한 메시지에 단계 하나 + 복사할 명령 하나. 사용자가 «됐어»라고 하면 다음으로.
2. 사용자는 터미널을 처음 본다. «터미널을 연다», «붙여 넣는다(Ctrl+V / Cmd+V)», «Enter 를 누른다»까지 말로 풀어 준다.
3. 명령은 꼭 **코드 블록 하나에 한 줄**로 준다(복사하기 쉽게).
4. 사용자가 화면에 뜬 글을 붙여 넣으면, 성공/실패를 판단해 다음 할 일을 말한다. 오류면 아래 «자주 막히는 곳»을 먼저 본다.
5. 이 문서에 없는 설치 명령을 지어내지 않는다. 모르면 «이 부분은 Claude Code 설치 뒤에 Claude Code 에게 물어보면 됩니다»라고 넘긴다.
6. 사용자가 쓰는 언어로 답한다(한국어 사용자면 한국어).

## 먼저 물어볼 것: 이미 설치했나요?

사용자가 «예전에 이 키트로 설치했다 / Claude Code 와 드라마 폴더가 이미 있다»고 하면 STEP 0~2 를 건너뛰고,
아래 문장을 Claude Code(드라마 폴더를 연 VS Code 안)에 붙여 넣으라고만 안내한다:

```
ai-drama-workflow-kit 키트를 최신판으로 업데이트해줘. 키트 폴더에서 git pull 하고, setup/UPDATE.md 를 끝까지 읽은 다음 거기 적힌 순서대로 내 PC 와 내 드라마 폴더들을 맞춰줘. 내가 쓴 내용은 덮어쓰지 말고, 바뀌는 건 먼저 보여줘.
```

---

## STEP 0 — 준비물 확인 (질문 3개)

사용자에게 묻는다:

1. **컴퓨터가 Windows 인가요, Mac 인가요?** (Windows 10/11, macOS 13 이상 권장)
2. **Claude 유료 구독(Pro 또는 Max)이 있나요?** — Claude Code 는 무료 요금제로는 쓸 수 없다. 없으면 https://claude.ai 에서 Pro 이상 구독을 먼저 하도록 안내한다.
3. **영상은 힉스필드와 드리미나 중 무엇을 쓰나요?** — 드리미나면 «드리미나는 Claude 에 직접 연결하는 공식 방법이 없어, 생성 버튼만 직접 누르고 나머지는 Claude Code 가 하는 반자동으로 갑니다»라고 알려 주고 STEP 2 문장 끝에 «영상은 드리미나를 써.»를 붙이게 한다.

함께 알려 줄 것(지금 당장 필요하진 않음):
- **힉스필드(Higgsfield)** 계정 — 영상·음성 생성용. https://higgsfield.ai 가입, 크레딧은 영상을 실제로 뽑을 때 필요.
- **GitHub** 계정 — 선택. 작업 백업용. https://github.com

## STEP 1-1 — 터미널 열기

- **Windows**: 키보드 `윈도우 키` → `powershell` 입력 → «Windows PowerShell» 클릭. 파란/검은 창이 뜨면 성공.
- **Mac**: `Cmd + Space` → `터미널` (또는 `Terminal`) 입력 → Enter.

## STEP 1-2 — Claude Code 설치

**Windows (PowerShell 에 붙여 넣고 Enter)** — 먼저 Git, 다음 Claude Code:

```powershell
winget install --id Git.Git -e --accept-package-agreements --accept-source-agreements
```

```powershell
irm https://claude.ai/install.ps1 | iex
```

**Mac (터미널에 붙여 넣고 Enter):**

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

설치가 끝나면 **터미널 창을 닫고 새로 연 뒤**:

```
claude
```

- 처음 실행하면 테마 선택 → 로그인 방법을 묻는다. **«Claude 계정(구독)으로 로그인»** 을 고르면 브라우저가 열린다 → 로그인 → «허용» → 터미널로 돌아온다.
- «이 폴더를 신뢰하십니까?»가 나오면 «예».
- `>` 입력 칸이 보이면 STEP 1 완료.

## STEP 2 — 자동 세팅 문장 건네기 (여기서 당신의 안내는 끝)

사용자에게 아래 문장을 **그대로 복사해 Claude Code 입력 칸에 붙여 넣고 Enter** 하라고 한다:

```
https://github.com/scg5376-beep/ai-drama-workflow-kit 저장소를 내 홈 폴더에 git clone 하고, 그 안의 setup/AUTO_SETUP.md 를 끝까지 읽은 다음 거기 적힌 순서대로 내 PC 세팅을 진행해줘. 나는 터미널과 코딩을 몰라. 모든 설명은 한국어로 짧게 해주고, 내가 눌러야 하는 게 있으면 멈추고 알려줘.
```

그다음 Claude Code 가 자동으로 하는 일(사용자에게 미리 알려 줄 것):

| 순서 | Claude Code 가 하는 일 | 사용자가 할 일 |
|---|---|---|
| 1 | VS Code · Python · FFmpeg · Whisper(받아쓰기) · Blender · Node.js · GitHub CLI 설치 | 관리자 권한 창이 뜨면 «예» |
| 2 | 설치 확인 표 | 없음 (안 되면 Claude Code 가 고침) |
| 3 | 전역 세팅(상태줄 · 한국어 답변·돈 드는 일 승인 규칙) | 이미 있으면 합칠지 대답 |
| 4 | 새 드라마 작업 폴더 만들기 | 드라마 제목 대답 |
| 5 | 힉스필드 연결 안내 | 브라우저에서 클릭 몇 번 |
| 6 | VS Code 세팅(한글 메뉴 · Claude 창 위치 · 확장 · 폴더 열면 세션 자동 이어받기) 후 열기 | «신뢰» · «자동 작업 허용» 클릭 |

**도중에 «Claude Code 가 이 명령을 실행해도 될까요?» 같은 확인 창이 자주 뜬다.** 내용이 이 저장소의 설치 스크립트면 «Yes» 를 누르면 된다고 알려 준다.

---

## 자주 막히는 곳

| 증상 | 안내 |
|---|---|
| `winget` 을 찾을 수 없음 | Microsoft Store 에서 «앱 설치 관리자(App Installer)» 설치/업데이트 후 다시 |
| `irm ... iex` 뒤 빨간 글씨 «실행 정책» | 아래 한 줄 실행 후 다시: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `claude` 를 찾을 수 없음 | 터미널을 **닫고 새로** 열기. 그래도 안 되면 PC 재시작 |
| 로그인 뒤 «구독이 필요» | Pro/Max 구독 계정으로 로그인했는지 확인 (`/login` 으로 다시) |
| Mac 에서 비밀번호를 물음 | 맥 로그인 비밀번호 입력 — 글자가 안 보여도 입력되는 중, 다 치고 Enter |
| 회사 PC 라 설치가 막힘 | 관리자 권한이 필요. 개인 PC 사용을 권장 |

더 자세한 문서: 저장소의 `docs/step0-prepare.md`, `docs/step1-install-claude-code.md`, `docs/troubleshooting.md`.
