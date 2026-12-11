# 컷 영상들을 전환(겹침)으로 이어 붙이고, 녹음·효과음·배경음·자막을 한 시간축에 얹어 장면 하나를 만든다. 돈 0.
#   python 도구/장면_조립.py <조립표.json> <출력.mp4>
# 조립표 예 (경로는 조립표가 있는 폴더 기준) — 도구/조립표_예시.json 참고
# {
#   "컷":   [{"파일": "클립/C1.mp4", "소리": true, "소리볼륨": 1.0, "목소리": true,
#             "전환": {"종류": "fade", "길이": 0.2}}],          ← 전환 = 앞 컷과 겹치는 방식(ffmpeg xfade 종류). 첫 컷은 없음
#   "소리": [{"파일": "효과음/문.wav", "컷": 0, "초": 1.5, "볼륨": 0.8, "목소리": false}],
#                                                            ← «초» = 그 컷 안에서의 시각. 음수면 앞 컷 끝에 미리(J컷 — 효과음만)
#   "자막": [{"글": "괜찮아?", "컷": 1, "초": 0.4, "길이": 1.6}],
#   "배경음": {"파일": "배경음/곡.mp3", "볼륨": 0.2, "페이드인": 1.5, "페이드아웃": 2.0},
#   "끝페이드": 1.0
# }
# - 목소리=true 인 소리가 나올 때 배경음이 자동으로 살짝 눌린다(ratio 2.5 — 세면 배경음이 사라짐).
# - ★ 컷 소리는 앞뒤로 옮기지 않는다(입 모양 싱크). 겹쳐 넘기기는 효과음으로만.
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _공통 import ffmpeg, duration, has_audio, korean_font
from PIL import Image, ImageDraw

if len(sys.argv) < 3:
    sys.exit("사용법: python 도구/장면_조립.py <조립표.json> <출력.mp4>")
plan_path, out = sys.argv[1:3]
plan = json.load(open(plan_path, encoding="utf-8"))
base = os.path.dirname(os.path.abspath(plan_path))
P = lambda p: p if os.path.isabs(p) else os.path.join(base, p)

cuts = plan["컷"]
durs = [duration(P(c["파일"])) for c in cuts]
xd = [0.0] + [float(c.get("전환", {}).get("길이", 0.0)) for c in cuts[1:]]
starts = [0.0]
for i in range(1, len(cuts)):
    starts.append(starts[i - 1] + durs[i - 1] - xd[i])
TOTAL = starts[-1] + durs[-1]

inputs, f = [], []
def add(path, *pre):
    """입력 하나를 더하고 그 번호를 돌려준다."""
    inputs.extend([*pre, "-i", path])
    return inputs.count("-i") - 1

voice, other = [], []
for i, c in enumerate(cuts):
    k = add(P(c["파일"]))
    f.append(f"[{k}:v]fps=24,scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,"
             f"setsar=1,format=yuv420p,trim=duration={durs[i]:.3f},setpts=PTS-STARTPTS[v{i}]")
    if c.get("소리", True) and has_audio(P(c["파일"])):
        ms = int(starts[i] * 1000)
        fin = max(0.02, xd[i]); fout = max(0.02, xd[i + 1] if i + 1 < len(cuts) else 0.02)
        f.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=duration={durs[i]:.3f},"
                 f"afade=t=in:d={fin:.3f},afade=t=out:st={durs[i] - fout:.3f}:d={fout:.3f},"
                 f"volume={c.get('소리볼륨', 1.0)},adelay={ms}|{ms}[ca{i}]")
        (voice if c.get("목소리") else other).append(f"[ca{i}]")

# 영상 잇기
cur = "[v0]"; acc = durs[0]
for i in range(1, len(cuts)):
    t = cuts[i].get("전환", {})
    if xd[i] > 0:
        f.append(f"{cur}[v{i}]xfade=transition={t.get('종류', 'fade')}:duration={xd[i]:.3f}:offset={acc - xd[i]:.3f}[x{i}]")
    else:
        f.append(f"{cur}[v{i}]concat=n=2:v=1:a=0[x{i}]")
    cur = f"[x{i}]"; acc += durs[i] - xd[i]

# 자막 — 그림으로 만들어 얹는다(글꼴 경로 문제 없음)
tmpd = tempfile.mkdtemp()
for j, s in enumerate(plan.get("자막", [])):
    img = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(img); font = korean_font(int(s.get("크기", 52)))
    w = d.textlength(s["글"], font=font); x = (1920 - w) / 2; y = int(s.get("y", 960))
    d.text((x, y), s["글"], font=font, fill=(255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0))
    png = os.path.join(tmpd, f"sub{j}.png"); img.save(png)
    k = add(png, "-loop", "1", "-t", f"{TOTAL:.3f}")
    t0 = starts[s.get("컷", 0)] + float(s.get("초", 0)); t1 = t0 + float(s.get("길이", 2.0))
    f.append(f"{cur}[{k}:v]overlay=0:0:enable='between(t,{t0:.3f},{t1:.3f})'[s{j}]"); cur = f"[s{j}]"

# 소리 얹기
for j, s in enumerate(plan.get("소리", [])):
    k = add(P(s["파일"]))
    t0 = max(0.0, starts[s.get("컷", 0)] + float(s.get("초", 0))); ms = int(t0 * 1000)
    f.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={s.get('볼륨', 1.0)},adelay={ms}|{ms}[sa{j}]")
    (voice if s.get("목소리") else other).append(f"[sa{j}]")

mix = []
if voice:
    f.append(f"{''.join(voice)}amix=inputs={len(voice)}:normalize=0,asplit=2[vo][vkey]"); mix.append("[vo]")
mix += other
bg = plan.get("배경음")
if bg:
    k = add(P(bg["파일"]), "-stream_loop", "-1")
    fi, fo = float(bg.get("페이드인", 1.5)), float(bg.get("페이드아웃", 2.0))
    f.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=duration={TOTAL:.3f},volume={bg.get('볼륨', 0.2)},"
             f"afade=t=in:d={fi},afade=t=out:st={max(0, TOTAL - fo):.3f}:d={fo}[bg0]")
    if voice:
        f.append("[bg0][vkey]sidechaincompress=threshold=0.03:ratio=2.5:attack=20:release=400[bg]")
    else:
        f.append("[bg0]anull[bg]")
    mix.append("[bg]")
elif voice:
    f.append("[vkey]anullsink")

fade = float(plan.get("끝페이드", 0))
if fade:
    f.append(f"{cur}fade=t=out:st={TOTAL - fade:.3f}:d={fade}[vf]"); cur = "[vf]"
amap = []
if mix:
    f.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=longest,atrim=duration={TOTAL:.3f}"
             + (f",afade=t=out:st={TOTAL - fade:.3f}:d={fade}" if fade else "") + "[aout]")
    amap = ["-map", "[aout]", "-c:a", "aac", "-b:a", "192k"]
script = os.path.join(tmpd, "graph.txt")
open(script, "w", encoding="utf-8").write(";\n".join(f))
ffmpeg(*inputs, "-filter_complex_script", script, "-map", cur, *amap,
       "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "24", "-t", f"{TOTAL:.3f}", out)
print(f"{out}  {TOTAL:.1f}초 · 컷 {len(cuts)} · 소리 {len(plan.get('소리', []))} · 자막 {len(plan.get('자막', []))}")
