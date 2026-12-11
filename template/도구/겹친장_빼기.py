# 영상 모델 출력의 «1초에 한 장 겹친 프레임»을 빼고 24fps 영상으로 만든다. 돈 0. 받자마자 먼저 돌린다.
#   python 도구/겹친장_빼기.py <입력.mp4> <출력.mp4> [--자리=N]
# 왜: 어떤 모델은 24장 영상을 25fps 로 내보내며 25장마다 한 장을 똑같이 채운다 → 카메라가 움직이는 컷에서 1초마다 «툭» 걸린다.
# 25칸 자리마다 «앞 장과 차이» 평균을 내 가장 작은 자리를 뺀다. 뚜렷하지 않으면 일반 24fps 변환(길이 그대로).
#   --자리=N: 겹친 자리를 직접 줌(확대 편집한 파일처럼 자동으로 못 찾을 때 — 원본에서 찾은 자리를 넘김)
# 이미 24fps 인 파일은 그대로 다시 인코딩만 한다.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _공통 import ffmpeg, fps, opts
import cv2, numpy as np

pos, op = opts(sys.argv[1:])
if len(pos) < 2:
    sys.exit("사용법: python 도구/겹친장_빼기.py <입력.mp4> <출력.mp4> [--자리=N]")
src, out = pos[:2]
force = int(op["자리"]) if "자리" in op else None
if abs(fps(src) - 25) > 0.01 and force is None:
    print(f"{src}: {fps(src):.2f}fps — 25fps 가 아니라 24fps 로만 맞춤")
    ffmpeg("-i", src, "-vf", "fps=24", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "copy", out)
    sys.exit(0)
cap = cv2.VideoCapture(src); prev = None; diffs = []
while True:
    ok, f = cap.read()
    if not ok:
        break
    g = cv2.resize(f, (320, 180)).astype(np.int16)
    diffs.append(np.abs(g - prev).mean() if prev is not None else 99.0); prev = g
d = np.array(diffs); n = len(d)
score = [np.mean(d[p::25][d[p::25] < 98]) if len(d[p::25][d[p::25] < 98]) else 99 for p in range(25)]
p = int(np.argmin(score)) if force is None else force
others = np.median([s for i, s in enumerate(score) if i != p])
drop = list(range(p, n, 25))
print(f"{src}: {n}장 · 겹친 자리 {p}(25장마다) 차이 {score[p]:.2f} / 나머지 {others:.2f} → {len(drop)}장 뺌")
if force is None and not (score[p] < others * 0.6):
    print("  ※ 겹친 장이 뚜렷하지 않음 — 일반 24fps 변환"); drop = None
vf = "fps=24" if drop is None else "select='not(" + "+".join(f"eq(n\\,{i})" for i in drop) + ")',setpts=N/24/TB"
ffmpeg("-i", src, "-vf", vf, "-r", "24", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "copy", out)
