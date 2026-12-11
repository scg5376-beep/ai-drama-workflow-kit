# 이미 만든 드라마 작업 폴더를 키트 최신판에 맞춘다. 돈 0.
#   python setup/update_drama.py "<드라마 폴더>"            ← 무엇이 바뀌는지만 보여 줌
#   python setup/update_drama.py "<드라마 폴더>" --적용      ← 적용
# 원칙: 사용자가 쓴 내용(작업일지·경로대장·대본·확정대장·고친 규칙)은 절대 덮어쓰지 않는다.
#   - 없는 파일 → 새로 넣음
#   - 옛 위치 규칙 파일(docs/규칙_시작그림.md 등) → docs/규칙/ 로 옮김(내용 그대로)
#   - .claude/settings.json → 없는 훅만 더함
#   - 옛 길라잡이(«이런 말이 나오면» 칸 없음) → docs/길라잡이_옛판.md 로 보관하고 새 길라잡이를 넣음
#     (옛판에 사용자가 더한 줄이 있으면 Claude Code 가 새 길라잡이 §1 표로 옮긴다 — setup/UPDATE.md)
#   - 내용이 다른 파일 → 손대지 않고 목록만 보여 줌 (Claude Code 가 차이를 보고 합칠지 판단 — setup/UPDATE.md)
import datetime, glob, json, os, shutil, subprocess, sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

args = [a for a in sys.argv[1:] if not a.startswith("--")]
if not args:
    sys.exit('사용법: python setup/update_drama.py "<드라마 폴더>" [--적용]')
dst = os.path.abspath(args[0])
apply = "--적용" in sys.argv
if not os.path.exists(os.path.join(dst, "CLAUDE.md")) or not os.path.isdir(os.path.join(dst, "docs")):
    sys.exit(f"[멈춤] 드라마 작업 폴더가 아닌 것 같습니다(CLAUDE.md·docs 없음): {dst}")

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = os.path.join(KIT, "template")
title = open(os.path.join(dst, "CLAUDE.md"), encoding="utf-8").readline().lstrip("# ").split(" — ")[0].strip() or os.path.basename(dst)
blender = shutil.which("blender") or (sorted(glob.glob("C:/Program Files/Blender Foundation/*/blender.exe")) or
                                      sorted(glob.glob("/Applications/Blender.app/Contents/MacOS/Blender")) or ["(설치 안 됨)"])[-1]
fill = {"{{제목}}": title, "{{오늘}}": datetime.date.today().isoformat(), "{{폴더}}": dst.replace("\\", "/"),
        "{{블렌더}}": blender.replace("\\", "/"), "{{파이썬}}": sys.executable.replace("\\", "/")}
TEXT = (".md", ".json", ".txt", ".py", ".tsx", ".ts")
# 사용자가 채워 쓰는 파일 — 내용이 달라도 «다름» 목록에 올리지 않는다
USER_OWNED = {"CLAUDE.md", "docs/경로대장.md", "docs/인수인계.md", "docs/연출_확정대장.md", "docs/연출사전.md",
              "docs/오류대장.md", ".claude/승인장부.json", "소리/출처.md"}


def render(src):
    if not src.endswith(TEXT):
        return open(src, "rb").read()
    s = open(src, encoding="utf-8").read()
    for k, v in fill.items():
        s = s.replace(k, v)
    return s.encode("utf-8")


def git(*a):
    if os.path.isdir(os.path.join(dst, ".git")) and shutil.which("git"):
        return subprocess.run(["git", *a], cwd=dst, capture_output=True, text=True).returncode == 0
    return False


add, move, differ, notes = [], [], [], []

# 1) 옛 위치 규칙 파일 → docs/규칙/
for name in ("시작그림", "영상생성", "목소리", "편집", "대본"):
    old = os.path.join(dst, "docs", f"규칙_{name}.md")
    new = os.path.join(dst, "docs", "규칙", f"{name}.md")
    if os.path.exists(old) and not os.path.exists(new):
        move.append((old, new))

# 2) 옛 길라잡이
gl = os.path.join(dst, "docs", "길라잡이.md")
old_guide = os.path.exists(gl) and "이런 말이 나오면" not in open(gl, encoding="utf-8").read()

# 3) 템플릿 파일 하나씩
moved_targets = {os.path.normcase(n) for _, n in move}
for root, _, files in os.walk(TPL):
    for f in files:
        src = os.path.join(root, f)
        rel = os.path.relpath(src, TPL).replace("\\", "/")
        if rel == ".claude/settings.json" or rel.endswith(".gitkeep"):
            continue
        out = os.path.join(dst, rel)
        if rel == "docs/길라잡이.md" and old_guide:
            notes.append("옛 길라잡이 → docs/길라잡이_옛판.md 로 보관하고 새 길라잡이를 넣음 (옛판에서 더한 줄은 새 표로 옮길 것)")
            add.append((rel, out, render(src)))
            continue
        if os.path.normcase(out) in moved_targets:
            continue
        if not os.path.exists(out):
            add.append((rel, out, render(src)))
        elif rel not in USER_OWNED and open(out, "rb").read().replace(b"\r\n", b"\n") != render(src).replace(b"\r\n", b"\n"):
            differ.append(rel)

# 4) .claude/settings.json 훅 합치기
sp = os.path.join(dst, ".claude", "settings.json")
cur = json.load(open(sp, encoding="utf-8")) if os.path.exists(sp) else {}
tpl = json.loads(render(os.path.join(TPL, ".claude", "settings.json")).decode("utf-8"))
hook_add = []
for event, groups in tpl.get("hooks", {}).items():
    have = json.dumps(cur.get("hooks", {}).get(event, []), ensure_ascii=False)
    for g in groups:
        for h in g["hooks"]:
            script = h["command"].split("/도구/")[-1].split('"')[0] if "/도구/" in h["command"] else h["command"]
            if script not in have:
                hook_add.append((event, g.get("matcher"), h, script))
for k, v in tpl.get("env", {}).items():
    if k not in cur.get("env", {}):
        hook_add.append(("env", None, {k: v}, f"env {k}"))

# 보고
print(f"드라마 폴더: {dst}  (제목: {title})\n")
print(f"■ 새로 넣을 파일 {len(add)}개");      [print("  +", r) for r, _, _ in add]
print(f"■ docs/규칙/ 로 옮길 파일 {len(move)}개"); [print("  →", os.path.relpath(o, dst), "→", os.path.relpath(n, dst)) for o, n in move]
print(f"■ 더할 훅·설정 {len(hook_add)}개");    [print(f"  + {e}: {s}") for e, _, _, s in hook_add]
print(f"■ 내용이 달라 손대지 않는 파일 {len(differ)}개 (키트 최신판과 비교 필요 — setup/UPDATE.md §3)")
[print("  =", r) for r in differ]
for n in notes:
    print("※", n)
if not (add or move or hook_add):
    print("\n더할 것 없음 — 이미 최신 구조입니다."); sys.exit(0)
if not apply:
    print("\n→ 적용하려면 --적용"); sys.exit(0)

# 적용
for o, n in move:
    os.makedirs(os.path.dirname(n), exist_ok=True)
    if not git("mv", o, n):
        shutil.move(o, n)
# 옮긴 파일을 가리키던 경로 글자 고치기 (docs/규칙_X.md → docs/규칙/X.md)
if move:
    for p in glob.glob(os.path.join(dst, "**", "*.md"), recursive=True) + glob.glob(os.path.join(dst, "도구", "*.py")):
        s = open(p, encoding="utf-8").read(); t = s
        for name in ("시작그림", "영상생성", "목소리", "편집", "대본"):
            t = t.replace(f"규칙_{name}.md", f"규칙/{name}.md")
        if t != s:
            open(p, "w", encoding="utf-8").write(t)
if old_guide:
    shutil.copy(gl, os.path.join(dst, "docs", "길라잡이_옛판.md"))
for rel, out, data in add:
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "wb").write(data)
if hook_add:
    if os.path.exists(sp):
        shutil.copy(sp, f"{sp}.bak-{datetime.datetime.now():%Y%m%d-%H%M%S}")
    for event, matcher, h, _ in hook_add:
        if event == "env":
            cur.setdefault("env", {}).update(h); continue
        groups = cur.setdefault("hooks", {}).setdefault(event, [])
        g = next((x for x in groups if x.get("matcher") == matcher), None)
        if g is None:
            g = {"matcher": matcher, "hooks": []} if matcher else {"hooks": []}
            groups.append(g)
        g["hooks"].append(h)
    os.makedirs(os.path.dirname(sp), exist_ok=True)
    json.dump(cur, open(sp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("\n적용함. 다음: setup/UPDATE.md §3 (내용이 다른 파일·옛 길라잡이 줄 합치기) → 커밋.")
