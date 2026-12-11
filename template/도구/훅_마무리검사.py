# 응답을 끝내려 할 때 — 파일은 바꿨는데 오늘 작업일지가 없거나 너무 오래됐으면 «기록하고 끝내라»고 한 번 돌려보낸다. 돈 0.
# .claude/settings.json 의 Stop 훅이 부른다.
# 왜: 기록 없이 끝난 일은 다음 세션·대화 압축 뒤에 사라진다(같은 일을 또 하거나, 사용자가 같은 말을 또 해야 함).
# 기준: 바뀐 파일(작업일지·자동 기록 tsv 제외) 중 가장 새 것이, 오늘 작업일지보다 «기준_분» 넘게 새로우면 막는다.
#       오늘 작업일지가 아예 없으면 바뀐 파일이 있을 때 막는다. 한 번 돌려보낸 뒤에는(stop_hook_active) 다시 막지 않는다.
import datetime, json, os, subprocess, sys

기준_분 = 120     # 이만큼 기록이 밀리면 한 번 알림. 너무 잦으면 늘린다

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
try:
    ev = json.loads(sys.stdin.buffer.read().decode("utf-8", errors="replace") or "{}")
except Exception:
    ev = {}
if ev.get("stop_hook_active"):
    sys.exit(0)
try:
    out = subprocess.run(["git", "-c", "core.quotepath=false", "status", "--porcelain", "-z"], cwd=ROOT,
                         capture_output=True, timeout=20).stdout.decode("utf-8", errors="replace")
except Exception:
    sys.exit(0)
changed = []
for ent in out.split("\0"):
    if len(ent) < 4:
        continue
    rel = ent[3:]
    if rel.startswith("docs/작업일지/") or rel.endswith(".tsv") or rel.startswith(".claude/"):
        continue
    p = os.path.join(ROOT, rel)
    if os.path.isfile(p):
        changed.append(os.path.getmtime(p))
if not changed:
    sys.exit(0)
log = os.path.join(ROOT, "docs", "작업일지", f"{datetime.date.today().isoformat()}.md")
newest = max(changed)
if os.path.exists(log) and newest - os.path.getmtime(log) < 기준_분 * 60:
    sys.exit(0)
why = "오늘 작업일지가 없습니다" if not os.path.exists(log) else f"작업일지가 마지막 변경보다 {int((newest - os.path.getmtime(log)) // 60)}분 늦습니다"
print(json.dumps({"decision": "block", "reason":
      f"[자동 — 마무리 검사] {why}. docs/규칙/공통_마무리.md §2 대로 docs/작업일지/{datetime.date.today().isoformat()}.md 에 "
      "사용자 말 원문·한 일(경로)·돈·열린 일을 덧붙이고(세션을 넘길 거면 docs/인수인계.md 도), 그다음 끝내세요."}, ensure_ascii=False))
