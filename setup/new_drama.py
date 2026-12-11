# 새 드라마 작업 폴더를 만든다 — template/ 를 통째로 복사하고 이름·날짜·도구 경로를 채운다. 돈 0.
#   python setup/new_drama.py "<드라마 제목>" [<만들 위치>]
#   예) python setup/new_drama.py "편의점의 밤" "C:/Users/나/Desktop"
# 이미 같은 폴더가 있으면 아무것도 덮어쓰지 않고 멈춘다.
import datetime, glob, os, shutil, subprocess, sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

if len(sys.argv) < 2:
    sys.exit('사용법: python setup/new_drama.py "<드라마 제목>" [<만들 위치>]')
title = sys.argv[1].strip()
base = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.expanduser("~"), "Desktop")
if not os.path.isdir(base):
    base = os.path.expanduser("~")
safe = "".join(c for c in title if c not in '\\/:*?"<>|').strip()
dst = os.path.join(base, safe)
if os.path.exists(dst):
    sys.exit(f"[멈춤] 이미 있습니다: {dst} — 다른 제목을 쓰거나 그 폴더를 확인하세요.")

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
shutil.copytree(os.path.join(KIT, "template"), dst)

blender = shutil.which("blender") or (sorted(glob.glob("C:/Program Files/Blender Foundation/*/blender.exe")) or
                                      sorted(glob.glob("/Applications/Blender.app/Contents/MacOS/Blender")) or ["(설치 안 됨)"])[-1]
today = datetime.date.today().isoformat()
fill = {"{{제목}}": title, "{{오늘}}": today, "{{폴더}}": dst.replace("\\", "/"),
        "{{블렌더}}": blender.replace("\\", "/"), "{{파이썬}}": sys.executable.replace("\\", "/")}
for root, _, files in os.walk(dst):
    for f in files:
        if not f.endswith((".md", ".json", ".txt", ".py", ".tsx", ".ts")):
            continue
        p = os.path.join(root, f)
        s = open(p, encoding="utf-8").read()
        t = s
        for k, v in fill.items():
            t = t.replace(k, v)
        if t != s:
            open(p, "w", encoding="utf-8").write(t)

# 첫 작업일지
os.makedirs(os.path.join(dst, "docs", "작업일지"), exist_ok=True)
with open(os.path.join(dst, "docs", "작업일지", f"{today}.md"), "w", encoding="utf-8") as fp:
    fp.write(f"# {today} 작업일지\n\n- 작업 폴더를 만듦 (ai-drama-workflow-kit/setup/new_drama.py)\n- 열린 일: 세계관·인물 바이블부터 (docs/제작_워크플로우.md 1단계)\n")

if shutil.which("git"):
    subprocess.run(["git", "init", "-q"], cwd=dst)
    subprocess.run(["git", "add", "-A"], cwd=dst)
    r = subprocess.run(["git", "commit", "-q", "-m", f"새 드라마 «{title}» 작업 폴더 만듦"], cwd=dst, capture_output=True, text=True)
    if r.returncode != 0:
        print("※ 첫 커밋은 git 이름·메일 설정 뒤에 하세요:", (r.stderr or r.stdout).strip()[:120])

print(f"만들었습니다: {dst}")
print("다음: 이 폴더를 VS Code 로 열고(code \"" + dst + "\"), Claude Code 에게 «/start-work» 이라고 말하세요.")
