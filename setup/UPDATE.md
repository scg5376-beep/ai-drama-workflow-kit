# UPDATE — 이미 설치한 사람용 업데이트 지시서 (Claude Code 가 읽음)

> **이 문서를 읽는 Claude Code 에게.** 사용자는 예전에 이 키트로 세팅을 마쳤고, 키트가 새로 바뀌었다.
> 아래를 순서대로 하고, 단계마다 한국어로 짧게 알린다. **사용자가 쓴 내용(작업일지·경로대장·대본·확정대장·고친 규칙)은 지우거나 덮어쓰지 않는다.**
> 돈 드는 일은 하지 않는다. 바뀌는 내용은 먼저 보여 주고 «적용할까요?»를 물은 뒤 적용한다.

## 1단계 — 키트 새로 받기

키트 폴더(보통 `~/ai-drama-workflow-kit`)에서:
```
git pull
```
- 폴더가 없으면 `git clone https://github.com/scg5376-beep/ai-drama-workflow-kit "$HOME/ai-drama-workflow-kit"`.
- `git pull` 이 «로컬 변경» 때문에 막히면 사용자에게 알리고, 사용자가 키트 파일을 직접 고친 게 아니면 `git stash` 뒤 다시.
- 무엇이 바뀌었는지 [`../CHANGELOG.md`](../CHANGELOG.md) 를 읽고 사용자에게 3줄로 알린다.

## 2단계 — 내 PC 세팅 맞추기 (이미 된 것은 자동으로 건너뜀)

```
python KIT/setup/check_env.py
python KIT/setup/claude_global.py            → 보여 주고 → --적용
python KIT/setup/vscode_setup.py 한글         → 보여 주고 → --적용
python KIT/setup/vscode_setup.py 사용자설정    → 보여 주고 → --적용
python KIT/setup/vscode_setup.py 확장
```
check_env 에 ❌ 가 있으면 `pip install -r KIT/setup/requirements.txt` 등 표의 «고치는 법»대로.

## 3단계 — 드라마 작업 폴더 맞추기 (폴더마다)

사용자에게 드라마 폴더가 어디어디인지 묻는다(바탕화면 `작업.code-workspace` 가 있으면 거기 적힌 폴더들이 후보).
폴더마다:

1. 보기 → 사용자에게 요약 → 적용:
   ```
   python KIT/setup/update_drama.py "<드라마 폴더>"
   python KIT/setup/update_drama.py "<드라마 폴더>" --적용
   ```
2. **옛 길라잡이를 보관했다**는 안내가 나오면: `docs/길라잡이_옛판.md` 와 새 `docs/길라잡이.md` 를 비교해,
   사용자가 직접 더했던 줄(새 규칙 파일·새 일)을 새 길라잡이 §1 표로 옮긴다. «이런 말이 나오면» 칸도 채운다. 다 옮기면 옛판은 지워도 되는지 사용자에게 묻는다.
3. **«내용이 달라 손대지 않는 파일»** 목록이 나오면 파일마다 키트 최신판(`KIT/template/<같은 경로>`)과 차이를 본다:
   - 사용자가 고친 흔적(작품에 맞춘 설정값·더한 규칙)이 있으면 → **사용자 것을 살리고** 키트의 새 내용만 골라 합친다.
   - 사용자가 안 고친 옛 키트판이면 → 키트 최신판으로 바꾼다.
   - 판단이 애매하면 차이를 표로 보여 주고 묻는다. 특히 `도구/훅_돈생성검사.py` 맨 위 «대본_파일» 설정은 꼭 살린다.
4. `docs/인수인계.md` 가 새로 들어왔으면, 최근 작업일지를 읽고 «지금 어디 · 다음 할 일»을 채운다.
5. 커밋: `git add -A && git commit -m "키트 최신판으로 업데이트"`.

## 4단계 — 확인 (돈 0)

드라마 폴더마다:
```
echo '{"source":"compact"}' | python 도구/훅_세션시작.py
echo '{"prompt":"다시 뽑자"}' | python 도구/훅_길안내.py
```
둘 다 내용이 나오면 정상. 마지막으로 사용자에게: «VS Code 를 전부 닫았다가 다시 열어 주세요(한글 메뉴·새 훅 적용)».

## 5단계 — 보고

| 항목 | 결과 |
|---|---|
| 키트 | 어느 판에서 어느 판으로 (CHANGELOG) |
| 내 PC | 바뀐 것 / 이미 됨 |
| 드라마 폴더 | 폴더마다: 새로 넣은 파일 n · 옮긴 규칙 n · 더한 훅 n · 합친 파일 n |
| 사용자가 할 일 | VS Code 다시 열기 등 |
