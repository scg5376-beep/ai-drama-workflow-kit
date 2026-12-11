#!/usr/bin/env bash
# AI 드라마 워크플로우 키트 — macOS 설치 스크립트
# Claude Code 가 setup/AUTO_SETUP.md 를 따라 실행한다. 사람이 직접 실행해도 된다:  bash setup/install_mac.sh
# 하는 일: Homebrew(없으면 설치) → 프로그램 → Python 패키지 → VS Code 확장 → 결과
# 지우는 것 없음. 맥 비밀번호를 물으면 입력해야 한다(화면에 글자가 안 보여도 입력되는 중).
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"

if ! command -v brew >/dev/null 2>&1; then
  echo "[설치] Homebrew ..."
  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
  if [ -x /opt/homebrew/bin/brew ]; then eval "$(/opt/homebrew/bin/brew shellenv)"; fi
  if [ -x /usr/local/bin/brew ]; then eval "$(/usr/local/bin/brew shellenv)"; fi
fi

for f in git python@3.12 node ffmpeg gh; do
  if brew list "$f" >/dev/null 2>&1; then echo "[있음] $f"; else echo "[설치] $f"; brew install "$f"; fi
done
for c in visual-studio-code blender; do
  if brew list --cask "$c" >/dev/null 2>&1 || [ -d "/Applications/$( [ "$c" = blender ] && echo Blender || echo 'Visual Studio Code').app" ]; then
    echo "[있음] $c"
  else
    echo "[설치] $c"; brew install --cask "$c"
  fi
done

PY="$(brew --prefix python@3.12)/bin/python3.12"
[ -x "$PY" ] || PY="$(command -v python3)"
echo "[Python] $PY"
"$PY" -m pip install --upgrade pip --break-system-packages 2>/dev/null || "$PY" -m pip install --upgrade pip
"$PY" -m pip install -r "$HERE/requirements.txt" --break-system-packages 2>/dev/null || "$PY" -m pip install -r "$HERE/requirements.txt"

if command -v code >/dev/null 2>&1; then
  for e in anthropic.claude-code ms-python.python MS-CEINTL.vscode-language-pack-ko; do code --install-extension "$e" --force >/dev/null; done
  echo "[완료] VS Code 확장"
else
  echo "[확인] VS Code 를 한 번 연 뒤 Cmd+Shift+P → 'Shell Command: Install code command in PATH' 를 실행하고 이 스크립트를 다시 돌리세요."
fi
echo "다음: $PY setup/check_env.py 로 전체 확인"
