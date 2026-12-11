# STEP 2 — 자동 세팅 문장 하나로 나머지 전부

Claude Code 입력 칸(`>`)에 아래 문장을 **그대로** 붙여 넣고 Enter:

```
https://github.com/scg5376-beep/ai-drama-workflow-kit 저장소를 내 홈 폴더에 git clone 하고, 그 안의 setup/AUTO_SETUP.md 를 끝까지 읽은 다음 거기 적힌 순서대로 내 PC 세팅을 진행해줘. 나는 터미널과 코딩을 몰라. 모든 설명은 한국어로 짧게 해주고, 내가 눌러야 하는 게 있으면 멈추고 알려줘.
```

## 그 뒤에 자동으로 일어나는 일

| # | Claude Code 가 하는 일 | 내가 할 일 | 시간 |
|---|---|---|---|
| 1 | 키트 내려받기 | — | 1분 |
| 2 | Git · Python 3.12 · Node.js · VS Code · FFmpeg · GitHub CLI · Blender 설치 | 관리자 권한 창 «예» | 15~30분 |
| 3 | Python 패키지(faster-whisper 받아쓰기, OpenCV 등) + VS Code 확장(Claude Code·Python·한국어) | — | 5분 |
| 4 | 설치 확인 표(`check_env.py`) + 받아쓰기 모델 내려받기(1.5GB) | ❌ 가 나오면 시키는 대로 Claude Code 재시작 | 5분 |
| 5 | Claude Code 전역 세팅: 상태줄(대화 기억·사용량) · 전역 규칙(한국어 답변·돈은 승인 뒤·추측 금지) | 바뀔 내용 확인, 이미 있으면 «합칠까요?»에 대답 | 1분 |
| 6 | 새 드라마 작업 폴더 만들기 + Remotion 준비 | 제목 대답 | 5분 |
| 7 | 힉스필드 연결 안내 | 브라우저에서 클릭 | 5분 |
| 8 | VS Code 세팅(**한글화** · Claude 창 아래 패널 · 확장 · 작업 영역) 후 열기 — [vscode.md](vscode.md) | «신뢰합니다» · «자동 작업 허용» · «추천 확장 모두 설치» | 3분 |

## 자주 뜨는 확인 창

Claude Code 는 명령을 실행하기 전에 «실행해도 될까요?»를 묻는다.
- 이 키트의 `setup/` 스크립트, `winget`, `brew`, `pip`, `npm install`, `git` → **Yes**
- 무엇을 지우는(delete, rm) 명령이나 돈이 드는 생성 → 내용을 읽고 판단. 세팅 중에는 나오지 않아야 정상이다.

## 왜 «문장 하나»로 되나

`setup/AUTO_SETUP.md` 는 사람이 아니라 **Claude Code 가 읽는 지시서**다. 순서·확인 방법·멈출 곳(로그인·권한·덮어쓰기·돈)이 적혀 있어, Claude Code 가 그대로 따라가며 내 PC 상황(이미 깔린 것, 실패한 것)에 맞춰 처리한다.

다음: [STEP 3 — 첫 드라마 시작](step3-first-drama.md)
