# STEP 1 — 터미널 열고 Claude Code 설치

> 터미널 = 글자로 컴퓨터에 명령하는 창. 여기서는 **복사 → 붙여넣기 → Enter** 만 하면 된다.

## 1. 터미널 열기

| Windows | Mac |
|---|---|
| `윈도우 키` → `powershell` 입력 → «Windows PowerShell» 클릭 | `Cmd + Space` → `터미널` 입력 → Enter |

## 2. 설치 명령 붙여 넣기

**Windows** — 두 줄을 하나씩 (먼저 Git, 다음 Claude Code):

```powershell
winget install --id Git.Git -e --accept-package-agreements --accept-source-agreements
```
```powershell
irm https://claude.ai/install.ps1 | iex
```

> Git 은 없어도 Claude Code 가 돌아가지만, 이 키트를 내려받고(clone) 작업 기록을 남기는 데 필요하다.

**Mac:**

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

## 3. 터미널을 닫고 새로 연 뒤

```
claude
```

1. 글자 색(테마) 고르기 → Enter
2. 로그인 방법 → **Claude 계정(구독)** → 브라우저가 열리면 로그인 → «허용»
3. «이 폴더를 신뢰하십니까?» → 예
4. `>` 입력 칸이 보이면 성공

## 안 될 때

| 증상 | 해결 |
|---|---|
| `winget` 이 없다고 나옴 | Microsoft Store 에서 «앱 설치 관리자» 설치/업데이트 |
| 빨간 글씨로 «스크립트를 실행할 수 없습니다» | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` 실행 후 다시 |
| `claude` 를 찾을 수 없음 | 터미널을 닫고 새로 열기 → 그래도 안 되면 PC 재시작 |
| 로그인 뒤 «구독 필요» | Pro/Max 계정인지 확인, Claude Code 안에서 `/login` |

공식 설치 안내: https://code.claude.com/docs/en/setup

다음: [STEP 2 — 자동 세팅](step2-auto-setup.md)
