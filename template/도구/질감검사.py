# «무너지는 벽» 검사 — 시작 그림과 클립(처음·중간·끝)의 벽 얼룩 세기를 잰다. 돈 0.
#   python 도구/질감검사.py <시작그림.png> <클립.mp4> [--칸=y0,y1,x0,x1]
#   --칸: 1920×1080 기준으로 «넓은 벽»이 보이는 네모 (기본 = 왼쪽 위 130,330,1080,1330 — 장면에 맞게 바꿀 것)
# 왜: 영상 모델은 받은 그림의 잡티를 «벽 무늬»로 읽고 키운다. 영상 프레임을 다음 시작으로 이어 받을수록 얼룩이 쌓인다.
# 기준: 깨끗한 그림도 0.7 안팎까지는 결이 생김 → 클립이 1.0 을 넘고 시작 그림의 1.5배도 넘을 때만 «쌓임».
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _공통 import duration, opts
import cv2, numpy as np

pos, op = opts(sys.argv[1:])
if len(pos) < 2:
    sys.exit("사용법: python 도구/질감검사.py <시작그림.png> <클립.mp4> [--칸=y0,y1,x0,x1]")
y0, y1, x0, x1 = map(int, str(op.get("칸", "130,330,1080,1330")).split(","))


def blot(g):
    g = cv2.resize(g, (1920, 1080)).astype(np.float32)[y0:y1, x0:x1]
    return float(np.std(cv2.GaussianBlur(g, (0, 0), 2) - cv2.GaussianBlur(g, (0, 0), 12)))


img = cv2.cvtColor(cv2.imdecode(np.fromfile(pos[0], np.uint8), 1), cv2.COLOR_BGR2GRAY)
b0 = blot(img)
L = duration(pos[1]); res = []
for t in (0, L / 2, max(0, L - 0.1)):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", pos[1], "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", "gray", "-s", "1920x1080", "-"], capture_output=True).stdout
    res.append((t, blot(np.frombuffer(raw, np.uint8).reshape(1080, 1920))))
worst = max(v for _, v in res)
bad = worst > 1.0 and worst > b0 * 1.5
print(f"시작 그림 {b0:.2f} · " + " · ".join(f"{t:.1f}초 {v:.2f}" for t, v in res) +
      f" → {'⚠ 쌓임(×%.1f) — 시작 그림을 깨끗이 다시 그려 뽑을 것' % (worst / max(b0, 1e-6)) if bad else '통과'}")
