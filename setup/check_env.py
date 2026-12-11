# 설치가 다 됐는지 표로 확인한다. 고치는 것 없음, 돈 0.
#   python setup/check_env.py            ← 확인만
#   python setup/check_env.py --whisper  ← 받아쓰기 모델까지 내려받아 한 번 돌려 봄(처음 1회 약 1.5GB)
import glob, importlib, os, platform, shutil, subprocess, sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def run(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60, shell=isinstance(cmd, str))
        return (r.stdout or r.stderr).strip().splitlines()[0] if (r.stdout or r.stderr).strip() else ""
    except Exception:
        return ""


def find_blender():
    p = shutil.which("blender")
    if p:
        return p
    pats = ["C:/Program Files/Blender Foundation/*/blender.exe", "/Applications/Blender.app/Contents/MacOS/Blender"]
    hits = sorted(sum((glob.glob(x) for x in pats), []))
    return hits[-1].replace("\\", "/") if hits else ""


rows = []


def add(name, ok, detail, fix=""):
    rows.append((name, "✅" if ok else "❌", detail, "" if ok else fix))


win = platform.system() == "Windows"
for name, cmd, fix in [
    ("Claude Code", "claude --version", "STEP 1 설치 명령 다시 실행"),
    ("Git", "git --version", "winget install Git.Git / brew install git"),
    ("Node.js", "node -v", "winget install OpenJS.NodeJS.LTS / brew install node"),
    ("npm", "npm -v", "Node.js 를 다시 설치"),
    ("FFmpeg", "ffmpeg -version", "winget install Gyan.FFmpeg / brew install ffmpeg"),
    ("VS Code", "code --version", "winget install Microsoft.VisualStudioCode / brew install --cask visual-studio-code"),
    ("GitHub CLI", "gh --version", "winget install GitHub.cli / brew install gh"),
]:
    out = run(cmd)
    add(name, bool(out), out[:60], fix)

add("Python", sys.version_info >= (3, 10), f"{platform.python_version()} ({sys.executable})", "Python 3.12 설치")

b = find_blender()
add("Blender", bool(b), b, "winget install BlenderFoundation.Blender / brew install --cask blender")

for mod, pip in [("faster_whisper", "faster-whisper"), ("cv2", "opencv-python"), ("numpy", "numpy"),
                 ("PIL", "pillow"), ("soundfile", "soundfile"), ("scipy", "scipy"), ("send2trash", "send2trash")]:
    try:
        m = importlib.import_module(mod)
        add(f"Python 패키지 {pip}", True, getattr(m, "__version__", "있음"))
    except Exception:
        add(f"Python 패키지 {pip}", False, "없음", f"{sys.executable} -m pip install -r setup/requirements.txt")

try:
    exts = subprocess.run("code --list-extensions", shell=True, capture_output=True, text=True, timeout=60).stdout.lower()
except Exception:
    exts = ""
add("VS Code 확장 Claude Code", "anthropic.claude-code" in exts, "anthropic.claude-code",
    "code --install-extension anthropic.claude-code")

try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from vscode_setup import load_jsonc
    loc = load_jsonc(os.path.join(os.path.expanduser("~"), ".vscode", "argv.json")).get("locale", "")
except Exception:
    loc = ""
add("VS Code 메뉴 한국어", loc == "ko" and "ms-ceintl.vscode-language-pack-ko" in exts, f"locale={loc or '없음'}",
    "python setup/vscode_setup.py 한글 --적용")

if "--whisper" in sys.argv:
    try:
        from faster_whisper import WhisperModel
        WhisperModel("large-v3-turbo", device="auto", compute_type="int8")
        add("Whisper 모델(large-v3-turbo)", True, "내려받음·불러옴")
    except Exception as e:
        add("Whisper 모델", False, str(e)[:60], "인터넷 연결 확인 후 다시")

w = max(len(r[0]) for r in rows)
print(f"\n{'항목'.ljust(w)}  결과  내용")
for n, s, d, f in rows:
    print(f"{n.ljust(w)}  {s}   {d}" + (f"\n{' ' * w}        → 고치는 법: {f}" if f else ""))
bad = [r for r in rows if r[1] == "❌"]
print(f"\n{'모두 준비됨 ✅' if not bad else f'{len(bad)}개 확인 필요 ❌ — 방금 설치했다면 터미널을 껐다 켠 뒤 다시 확인'}")
if b:
    print(f"블렌더 경로(새 드라마 경로대장에 적힘): {b}")
sys.exit(1 if bad else 0)
