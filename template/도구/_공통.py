# 도구들이 같이 쓰는 작은 함수들. 직접 실행하지 않는다.
import os, subprocess, sys, datetime

try:
    sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, "작품", "영상")


def probe(path, entry, stream=None):
    """ffprobe 한 값. 예) probe(f, "format=duration")"""
    cmd = ["ffprobe", "-v", "error"] + (["-select_streams", stream] if stream else []) + \
          ["-show_entries", entry, "-of", "csv=p=0", path]
    return subprocess.run(cmd, capture_output=True, text=True).stdout.strip().split("\n")[0].strip().rstrip(",")


def duration(path):
    return float(probe(path, "format=duration"))


def fps(path):
    a, b = probe(path, "stream=r_frame_rate", "v:0").split("/")
    return float(a) / float(b)


def has_audio(path):
    return probe(path, "stream=index", "a") != ""


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def log(name, *cols):
    """작품/영상/<name>.tsv 에 시각 + 칸들을 한 줄 덧붙인다(훅이 읽음)."""
    os.makedirs(LOG, exist_ok=True)
    with open(os.path.join(LOG, name), "a", encoding="utf-8") as fp:
        fp.write("\t".join([f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S}", *map(str, cols)]) + "\n")


def korean_font(size):
    from PIL import ImageFont
    for f in ("C:/Windows/Fonts/malgun.ttf", "C:/Windows/Fonts/gulim.ttc",
              "/System/Library/Fonts/AppleSDGothicNeo.ttc", "/usr/share/fonts/truetype/nanum/NanumGothic.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def opts(argv):
    """--이름=값 / --이름 을 dict 로, 나머지는 위치 인자 목록으로."""
    pos, op = [], {}
    for a in argv:
        if a.startswith("--"):
            k, _, v = a[2:].partition("=")
            op[k] = v if v else True
        else:
            pos.append(a)
    return pos, op
