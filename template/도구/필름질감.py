# 완성 컷에 «필름 질감»을 입혀 AI 티를 줄인다. 돈 0. ★ 확대·자르기를 다 끝낸 맨 마지막에만.
#   python 도구/필름질감.py <입력.mp4> <출력.mp4> [세기=0.5] [--흔들림없음] [--밤]
# 세기 1 = 채도 살짝↓ · 소프트 필터(흐린 화면을 겹쳐 얼굴·밝은 곳만 부드럽게) · 입자 · 가장자리 어둡게 · 미세 흔들림
# 세기 0 = 원본 그대로(24fps 만). 실제 제작에서 원본·0.5·1.0 을 비교해 0.5 가 가장 자연스러웠다.
#   --흔들림없음: 제목처럼 화면이 멈춰 있어야 할 때
#   --밤: 어두운 장면 — 입자·흔들림이 «자글자글»해 보여서 옅은 소프트 필터만
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _공통 import ffmpeg, opts

pos, op = opts(sys.argv[1:])
if len(pos) < 2:
    sys.exit("사용법: python 도구/필름질감.py <입력.mp4> <출력.mp4> [세기=0.5] [--흔들림없음] [--밤]")
src, out = pos[:2]
k = float(pos[2]) if len(pos) > 2 else 0.5
mist = 0.28 * k
if "밤" in op:
    vf = "split[m0][m1];[m1]gblur=sigma=7[mb];[m0][mb]blend=all_expr='A*0.94+B*0.06',fps=24"
else:
    shake = (f"crop=iw-{round(28 * k)}:ih-{round(16 * k)}:{14 * k:.1f}:{8 * k:.1f}," if "흔들림없음" in op else
             f"crop=iw-{round(28 * k)}:ih-{round(16 * k)}:{14 * k:.1f}+{7 * k:.1f}*sin(2*PI*t/3.7):{8 * k:.1f}+{5 * k:.1f}*sin(2*PI*t/2.9),")
    vf = (f"eq=saturation={1 - 0.14 * k:.3f}:contrast={1 + 0.04 * k:.3f}:gamma={1 - 0.02 * k:.3f},"
          f"colorbalance=rs={-0.03 * k:.3f}:bs={0.03 * k:.3f}:rh={-0.02 * k:.3f},"
          + (f"split[m0][m1];[m1]gblur=sigma=7[mb];[m0][mb]blend=all_expr='A*{1 - mist:.3f}+B*{mist:.3f}'," if k > 0.05 else "")
          + f"noise=alls={max(1, round(10 * k))}:allf=t+u,vignette=PI/{5.5 / max(k, 0.2):.2f},"
          + shake + "scale=1920:1080,fps=24")
ffmpeg("-i", src, "-vf", vf, "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "copy", out)
print(out, "세기", k)
