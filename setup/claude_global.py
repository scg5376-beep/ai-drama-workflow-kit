# Claude Code 전역 세팅 — 상태줄 + (Windows) VS Code 경로 신뢰 고침 훅 + 전역 규칙 파일. 돈 0.
#   python setup/claude_global.py            ← 무엇이 바뀌는지만 보여 줌
#   python setup/claude_global.py --적용      ← 적용 (이미 있는 값은 덮어쓰지 않음 · 원본은 .bak-날짜 로 보관)
# 하는 일
#   1) setup/global/statusline.py → ~/.claude/statusline.py 복사, settings.json 에 statusLine 이 없을 때만 등록
#   2) (Windows) setup/global/hooks/fix_trust_case.py → ~/.claude/hooks/ 복사, SessionStart 훅에 없을 때만 등록
#   3) ~/.claude/CLAUDE.md 가 없을 때만 setup/global/CLAUDE.md 복사 (있으면 «덧붙일지» 사람에게 물어야 하므로 손대지 않음)
import datetime, json, os, platform, shutil, sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME_C = os.path.join(os.path.expanduser("~"), ".claude")
SET = os.path.join(HOME_C, "settings.json")
apply = "--적용" in sys.argv
py = sys.executable.replace("\\", "/")
q = lambda p: '"' + p.replace("\\", "/") + '"'

try:
    cur = json.load(open(SET, encoding="utf-8")) if os.path.exists(SET) else {}
except Exception as e:
    sys.exit(f"[멈춤] {SET} 를 읽지 못했습니다({e}) — 손대지 않습니다.")

plan, copies = [], []

# 1) 상태줄
sl_dst = os.path.join(HOME_C, "statusline.py")
if "statusLine" in cur:
    plan.append("= 상태줄: 이미 설정돼 있어 그대로 둠")
else:
    copies.append((os.path.join(KIT, "setup", "global", "statusline.py"), sl_dst))
    cur["statusLine"] = {"type": "command", "command": f"{q(py)} {q(sl_dst)}", "padding": 0}
    plan.append("+ 상태줄: 대화 기억(컨텍스트) 막대 + 5시간·주간 사용량")

# 2) Windows 경로 대소문자 신뢰 훅
if platform.system() == "Windows":
    hk_dst = os.path.join(HOME_C, "hooks", "fix_trust_case.py")
    ss = cur.setdefault("hooks", {}).setdefault("SessionStart", [])
    if any("fix_trust_case" in h.get("command", "") for g in ss for h in g.get("hooks", [])):
        plan.append("= 경로 신뢰 훅: 이미 있음")
    else:
        copies.append((os.path.join(KIT, "setup", "global", "hooks", "fix_trust_case.py"), hk_dst))
        ss.append({"hooks": [{"type": "command", "command": f"{q(py)} {q(hk_dst)}", "timeout": 10}]})
        plan.append("+ 경로 신뢰 훅(SessionStart): VS Code 에서 열면 상태줄·훅이 안 도는 문제 방지")

# 3) 전역 규칙
md_dst = os.path.join(HOME_C, "CLAUDE.md")
if os.path.exists(md_dst):
    plan.append("= 전역 규칙(~/.claude/CLAUDE.md): 이미 있음 — 덧붙일지는 사용자에게 물어서 따로")
else:
    copies.append((os.path.join(KIT, "setup", "global", "CLAUDE.md"), md_dst))
    plan.append("+ 전역 규칙(~/.claude/CLAUDE.md): 한국어 답변 · 돈은 승인 뒤 · 추측 금지 · 기억은 파일에")

print("Claude Code 전역 세팅:"); print("\n".join("  " + p for p in plan))
if not any(p.startswith("+") for p in plan):
    sys.exit(0)
if not apply:
    print("→ 적용하려면 --적용"); sys.exit(0)
os.makedirs(os.path.join(HOME_C, "hooks"), exist_ok=True)
if os.path.exists(SET):
    shutil.copy(SET, f"{SET}.bak-{datetime.datetime.now():%Y%m%d-%H%M%S}")
for s, d in copies:
    shutil.copy(s, d)
json.dump(cur, open(SET, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("적용함 — Claude Code 를 껐다 켜면 상태줄이 보입니다.")
