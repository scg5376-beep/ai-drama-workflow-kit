# 사용자에게 보여 줄 «폰용» 미리보기 — 1080p · 가벼운 용량으로 한 번 압축. 돈 0.
#   python 도구/폰용.py <영상.mp4> [출력.mp4]   (출력을 안 주면 «이름_폰.mp4»)
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _공통 import ffmpeg, has_audio

if len(sys.argv) < 2:
    sys.exit("사용법: python 도구/폰용.py <영상.mp4> [출력.mp4]")
src = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(src)[0] + "_폰.mp4"
ffmpeg("-i", src, "-vf", "scale=-2:1080", "-c:v", "libx264", "-crf", "26", "-preset", "medium", "-pix_fmt", "yuv420p",
       "-movflags", "+faststart", *(["-c:a", "aac", "-b:a", "128k"] if has_audio(src) else ["-an"]), out)
print(out, f"{os.path.getsize(out) / 1e6:.1f}MB")
