# 영상 컷 앞뒤의 «멈칫»(움직임 거의 없는 구간)을 잘라낸다. 돈 0. (겹친장_빼기 다음에)
#   python 도구/컷_다듬기.py <입력.mp4> <출력.mp4> [--앞최대=0.5] [--앞0] [--문턱=0.6]
# - 앞: 시작 그림에서 천천히 출발하는 정지 구간(최대 --앞최대 초). 앞 컷 끝에서 이어 만든 컷은 --앞0 (앞을 자르지 않음)
# - 끝: 마지막에 멈춰 있는 프레임
# 몇 초 잘랐는지 출력 파일 옆 «다듬기.json» 에 적는다 → 조립표에서 녹음 시각을 맞출 때 씀.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _공통 import ffmpeg, fps, has_audio, opts
import cv2, numpy as np

pos, op = opts(sys.argv[1:])
if len(pos) < 2:
    sys.exit("사용법: python 도구/컷_다듬기.py <입력.mp4> <출력.mp4> [--앞최대=0.5] [--앞0]")
src, out = pos[:2]
head_max = 0.0 if "앞0" in op else float(op.get("앞최대", 0.5))
th = float(op.get("문턱", 0.6))
r = fps(src)
cap = cv2.VideoCapture(src); prev = None; d = []
while True:
    ok, f = cap.read()
    if not ok:
        break
    g = cv2.cvtColor(cv2.resize(f, (320, 180)), cv2.COLOR_BGR2GRAY).astype(np.float32)
    d.append(float(np.abs(g - prev).mean()) if prev is not None else 0.0); prev = g
n = len(d)
moving = [i for i in range(1, n) if d[i] > th]
if not moving:
    print("움직임이 거의 없는 컷 — 자르지 않음"); head, tail = 0, n
else:
    head = min(max(moving[0] - 1, 0), int(head_max * r))
    tail = moving[-1] + 2
ss, to = head / r, min(tail, n) / r
ffmpeg("-ss", f"{ss:.3f}", "-to", f"{to:.3f}", "-i", src, "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p",
       *(["-c:a", "aac", "-b:a", "192k"] if has_audio(src) else ["-an"]), out)
jp = os.path.join(os.path.dirname(os.path.abspath(out)), "다듬기.json")
rec = json.load(open(jp, encoding="utf-8")) if os.path.exists(jp) else {}
rec[os.path.basename(out)] = {"원본": src, "앞자름": round(ss, 3), "끝": round(to, 3)}
json.dump(rec, open(jp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{out}: 앞 {ss:.2f}초 · 끝 {n / r - to:.2f}초 잘라냄 → 기록 {jp}")
