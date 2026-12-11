# 영상·녹음의 말을 받아써서 대본과 대조하고, 말 앞의 한숨·«음…»을 찾는다. 돈 0 (Whisper 가 내 PC 에서 돈다).
#   python 도구/받아쓰기.py <영상 또는 소리> [--대본=작품/1화_대본.md] [--모델=large-v3-turbo]
# 출력: 줄마다 «시작초–끝초  말» + 대본에 글자 그대로 있는지(○/✗) + 말 시작 전 긴 숨 의심 구간
# 처음 한 번 모델(약 1.5GB)을 내려받는다. 느리면 --모델=small (정확도는 떨어짐)
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _공통 import ROOT, opts

pos, op = opts(sys.argv[1:])
if not pos:
    sys.exit("사용법: python 도구/받아쓰기.py <영상 또는 소리> [--대본=작품/1화_대본.md] [--모델=large-v3-turbo]")
from faster_whisper import WhisperModel

model = WhisperModel(str(op.get("모델", "large-v3-turbo")), device="auto", compute_type="int8")
segs, info = model.transcribe(pos[0], language="ko", vad_filter=False, word_timestamps=True)
han = lambda s: "".join(re.findall(r"[가-힣]", s))
book = ""
bp = op.get("대본", "작품/1화_대본.md")
bp = bp if os.path.isabs(str(bp)) else os.path.join(ROOT, str(bp))
if os.path.exists(bp):
    book = han(open(bp, encoding="utf-8").read())
segs = list(segs)
if not segs:
    print("말소리 없음(받아쓰기 빈값)")
for s in segs:
    mark = "" if not book else ("○" if han(s.text) and han(s.text) in book else "✗ 대본과 다름")
    print(f"{s.start:6.2f}–{s.end:6.2f}  {s.text.strip()}  {mark}")
    w = s.words or []
    if w and re.fullmatch(r"\s*(음|흠|하|후|아)[.…~]*\s*", w[0].word) and (w[0].end - w[0].start) > 0.5:
        print(f"         ⚠ {w[0].start:.2f}초 말 앞에 «{w[0].word.strip()}» {w[0].end - w[0].start:.1f}초 — 한숨·군소리 의심")
