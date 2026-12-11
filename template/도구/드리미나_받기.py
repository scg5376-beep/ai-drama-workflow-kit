# 드리미나 반자동 — 사람이 드리미나에서 내려받은 영상을 «다운로드» 폴더에서 찾아 작업 폴더로 옮기고 기록한다. 돈 0.
#   python 도구/드리미나_받기.py <컷ID> <저장할 경로.mp4> [--폴더=<내려받은 폴더>] [--크레딧=<드리미나 화면에 뜬 숫자>]
#   예) python 도구/드리미나_받기.py S03-C2 작품/영상/S03/클립/S03-C2.mp4 --크레딧=90
# 찾는 법: 그 컷을 묶은 시각(드리미나_묶음.tsv) 뒤에 «다운로드» 폴더에 새로 생긴 mp4 중 가장 새 것.
#   다른 창에서 받은 영상과 섞이지 않게, 후보가 여러 개면 목록을 보여 주고 멈춘다 → 파일 이름을 직접 주면 그걸 옮긴다(--파일=).
# 옮긴 뒤 할 일(사람 말고 Claude Code 가): 겹친장_빼기 → 받아쓰기 → 질감검사 (docs/규칙/영상생성.md §4)
import datetime, glob, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _공통 import LOG, ROOT, duration, log, opts

pos, op = opts(sys.argv[1:])
if len(pos) < 2:
    sys.exit("사용법: python 도구/드리미나_받기.py <컷ID> <저장할 경로.mp4> [--폴더=] [--크레딧=] [--파일=]")
cut, dst = pos[:2]
dst = dst if os.path.isabs(dst) else os.path.join(ROOT, dst)
folder = op.get("폴더") or os.path.join(os.path.expanduser("~"), "Downloads")

since = datetime.datetime.min
p = os.path.join(LOG, "드리미나_묶음.tsv")
if os.path.exists(p):
    for line in open(p, encoding="utf-8"):
        c = line.rstrip("\n").split("\t")
        if len(c) > 1 and c[1] == cut:
            since = datetime.datetime.strptime(c[0], "%Y-%m-%d %H:%M:%S")
if "파일" in op:
    src = op["파일"]
else:
    cands = [f for f in glob.glob(os.path.join(folder, "*.mp4"))
             if datetime.datetime.fromtimestamp(os.path.getmtime(f)) > since and not f.endswith(".crdownload")]
    cands.sort(key=os.path.getmtime, reverse=True)
    if not cands:
        sys.exit(f"[멈춤] {folder} 에 {since:%m-%d %H:%M} 뒤로 새 mp4 가 없습니다 — 다운로드가 끝났는지, 다른 폴더에 받았는지(--폴더=) 확인")
    if len(cands) > 1:
        print("후보가 여럿입니다 — 맞는 파일을 --파일= 로 주세요:")
        for f in cands[:8]:
            print(f"  {datetime.datetime.fromtimestamp(os.path.getmtime(f)):%m-%d %H:%M}  {os.path.basename(f)}  {duration(f):.1f}초")
        sys.exit(1)
    src = cands[0]
os.makedirs(os.path.dirname(dst), exist_ok=True)
if os.path.exists(dst):
    sys.exit(f"[멈춤] 이미 있습니다: {dst} — 새 판이면 이름에 _v2 처럼 번호를 붙이세요")
shutil.move(src, dst)
L = duration(dst)
log("돈생성_기록.tsv", "video", "dreamina(수동)", f"{L:.0f}", op.get("크레딧", "?"), cut)
print(f"옮김: {os.path.basename(src)} → {dst} ({L:.1f}초)")
print("다음: python 도구/겹친장_빼기.py → 도구/받아쓰기.py → 도구/질감검사.py")
