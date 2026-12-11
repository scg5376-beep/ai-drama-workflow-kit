# 새 판이 나오면 옛 판을 휴지통으로 보낸다(완전 삭제 아님 — 휴지통에서 되살릴 수 있음). 돈 0.
#   python 도구/옛판_정리.py 작품            ← 보낼 목록만 보여 줌
#   python 도구/옛판_정리.py 작품 --지움      ← 휴지통으로 (응답이 끝날 때마다 훅이 자동으로)
# 옛 판으로 보는 것(영상·그림·소리 파일만, 같은 폴더 안에서):
#   1) «이름_vN.확장자» — 같은 이름의 더 큰 N 이 있으면 작은 N 전부
#   2) «이름_조립N.확장자» — 가장 큰 N 말고 전부
#   (뒤에 «_폰» 이 붙은 미리보기도 같은 규칙)
# 절대 안 보내는 것: 그 폴더 «현재판.txt» 에 이름이 적힌 파일 · «다듬기.json»·조립표(*.json)에 이름이 적힌 파일
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _공통 import ROOT, opts

pos, op = opts(sys.argv[1:])
root = pos[0] if pos else "작품"
root = root if os.path.isabs(root) else os.path.join(ROOT, root)
MEDIA = {".mp4", ".mov", ".png", ".jpg", ".jpeg", ".wav", ".mp3", ".webp"}
PAT = re.compile(r"^(?P<stem>.+?)_(?P<kind>v|조립)(?P<n>\d+)(?P<tail>(_폰)?)$")

old = []
for d, _, files in os.walk(root):
    if "_옛판" in d:
        continue
    protect = set()
    for f in files:
        if f == "현재판.txt" or f.endswith(".json"):
            try:
                txt = open(os.path.join(d, f), encoding="utf-8").read()
            except Exception:
                continue
            protect |= {g for g in files if g in txt}
    groups = {}
    for f in files:
        stem, ext = os.path.splitext(f)
        m = PAT.match(stem)
        if ext.lower() in MEDIA and m:
            groups.setdefault((m["stem"], m["kind"], m["tail"], ext.lower()), []).append((int(m["n"]), f))
    for key, items in groups.items():
        top = max(n for n, _ in items)
        old += [os.path.join(d, f) for n, f in items if n < top and f not in protect]

if not old:
    if "조용히" not in op:
        print("옛 판 없음")
    sys.exit(0)
if "지움" not in op:
    print("휴지통으로 보낼 옛 판:"); print("\n".join("  " + os.path.relpath(p, ROOT) for p in old))
    print("→ 보내려면 --지움"); sys.exit(0)
try:
    from send2trash import send2trash
except ImportError:
    sys.exit(0 if "조용히" in op else "send2trash 가 없습니다: pip install send2trash")
for p in old:
    try:
        send2trash(p)
    except Exception as e:
        print("못 보냄:", p, e)
if "조용히" not in op:
    print(f"휴지통으로 {len(old)}개")
