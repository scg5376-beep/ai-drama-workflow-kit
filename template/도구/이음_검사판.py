# 새 컷을 뽑기(돈) 전에 «앞 컷 마지막 장면 ↔ 새 시작 그림»을 나란히 놓은 검사판을 만든다. 돈 0.
#   python 도구/이음_검사판.py <앞 컷 영상(편집본)> <새 시작 그림.png> <출력.jpg> [--새장소]
# 왜: 시작 그림을 스토리보드만 보고 미리 그리면, 영상이 실제로 끝난 자리·표정·소품과 어긋나 다시 뽑게 된다.
# 견적과 함께 이 검사판을 사용자에게 보여 준다. 한 칸이라도 «다름»이면 돈 쓰기 전에 시작 그림부터 고친다.
#   --새장소: 장소·시간이 바뀌는 첫 컷. ①②는 안 봐도 된다.
# 만들면 작품/영상/이음검사_기록.tsv 에 남는다 → 돈 생성 훅 5번이 이 기록을 본다.
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _공통 import ffmpeg, log, korean_font, opts
from PIL import Image, ImageDraw

pos, op = opts(sys.argv[1:])
if len(pos) < 3:
    sys.exit(__doc__ or "사용법: python 도구/이음_검사판.py <앞 컷> <새 시작 그림> <출력.jpg> [--새장소]")
prev, start, out = pos[:3]
tmp = os.path.join(tempfile.gettempdir(), "이음_앞끝.png")
ffmpeg("-sseof", "-0.05", "-i", prev, "-frames:v", "1", "-update", "1", tmp)
W, H = 960, 540
a = Image.open(tmp).convert("RGB").resize((W, H))
b = Image.open(start).convert("RGB").resize((W, H))
CHECK = ["① 공간 진행: 걸어간 거리·배경이 앞 컷 끝보다 «앞으로» 와 있나 (뒤로 돌아가면 X)",
         "② 자리·자세: 인물 좌우 순서·서 있는 곳·몸 방향이 이어지나",
         "③ 표정·감정: 앞 컷 끝 표정에서 바로 이어지나 (웃다가 갑자기 정색 X)",
         "④ 옷·소품: 옷·가방·소품 위치(어느 손·어느 팔)가 같나 · 열림/닫힘 상태가 같나",
         "⑤ 화면 크기: 같은 크기면 위치를 맞추고, 아니면 크기를 확 바꿔 끊기",
         "⑥ 빛·시간: 빛 방향·색·밝기가 같나",
         "⑦ 얼굴·시선: 같은 얼굴인가 · 보는 방향이 이어지나"]
if "새장소" in op:
    CHECK[0] += "  ← 새 장소라 안 봄"; CHECK[1] += "  ← 새 장소라 안 봄"
font, big = korean_font(22), korean_font(28)
board = Image.new("RGB", (W * 2, H + 40 + 32 * len(CHECK) + 20), (20, 20, 20))
board.paste(a, (0, 40)); board.paste(b, (W, 40))
d = ImageDraw.Draw(board)
d.text((12, 6), "앞 컷 마지막 장면", fill=(255, 220, 120), font=big)
d.text((W + 12, 6), "새 컷 시작 그림", fill=(120, 220, 255), font=big)
d.line([(W, 0), (W, H + 40)], fill=(255, 255, 255), width=3)
for i, c in enumerate(CHECK):
    d.text((16, H + 52 + 32 * i), c, fill=(235, 235, 235), font=font)
board.save(out, quality=90)
log("이음검사_기록.tsv", prev, start, out)
print(out); print("\n".join(CHECK))
