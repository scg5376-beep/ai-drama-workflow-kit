# 돈 드는 생성(힉스필드 등 MCP 의 generate_video / generate_image / generate_audio) 직전 자동 검사. 돈 0.
# .claude/settings.json 의 PreToolUse 훅이 부른다. 직접 시험: python 도구/훅_돈생성검사.py < 시험.json
#
# 걸리면 생성을 막고(종료코드 2) 이유를 Claude 에게 돌려준다. 다 통과하면 사용자에게 «승인» 창을 띄운다.
#   (단 .claude/승인장부.json 에 오늘까지 유효한 승인이 있으면 묻지 않고 통과)
#
# 검사
#   0) 생성 호출에 model 을 직접 적었나 — 빠지면 서버 기본(더 비싼) 모델로 뽑힐 수 있음
#   1) 지시문 안 따옴표("…" “…” «…») 속 한글 대사가 대본 파일에 글자 그대로 있나 — 오타 대사로 돈 날리는 사고 방지
#   2) 영상 지시문에 «배경음 금지» 문장이 있나 · breath/sigh/exhale 을 직접 쓰지 않았나
#   3) 풀리지 않은 \uXXXX 이스케이프가 남았나
#   4) 같은 모델·같은 길이의 견적(estimate_*_cost)을 3시간 안에 받았나
#   5) (영상) 마지막 영상 생성 뒤 «이음 검사판»(도구/이음_검사판.py)을 새로 만들었나
#   6) (영상) 마지막 영상 생성 뒤 «시작 그림 보여줌» 기록(도구/시작그림_보여줌.py)이 있나
# 통과하면 작품/영상/돈생성_기록.tsv 에 한 줄 남긴다.
import datetime, json, os, re, sys

try:
    sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

# ── 설정 ────────────────────────────────────────────────────────────────
대본_파일 = ["작품/1화_대본.md", "도구/대사_허용.txt"]    # 확정 대본(여러 개 가능). 대본이 바뀌면 여기를 고친다
검사_끔 = set()                                          # 예: {5, 6} — 이음 검사판·보여줌 검사를 잠시 끄기
# ────────────────────────────────────────────────────────────────────────

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, "작품", "영상")
os.makedirs(LOG, exist_ok=True)
QLED = os.path.join(LOG, "견적_기록.tsv")
GLED = os.path.join(LOG, "돈생성_기록.tsv")
now = datetime.datetime.now()

try:
    ev = json.loads(sys.stdin.buffer.read().decode("utf-8", errors="replace"))
except Exception:
    sys.exit(0)
tool = ev.get("tool_name", "")
ti = ev.get("tool_input", {}) or {}
params = ti.get("params", ti) if isinstance(ti.get("params", ti), dict) else ti


def find(o, key):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == key and isinstance(v, (str, int, float)):
                yield v
            else:
                yield from find(v, key)
    elif isinstance(o, list):
        for v in o:
            yield from find(v, key)


model = str(next(find(ti, "model"), ""))
duration = str(next(find(ti, "duration"), ""))

if re.search(r"estimate_(video|audio|image)_cost", tool):   # 견적은 막지 않고 기록만
    with open(QLED, "a", encoding="utf-8") as fp:
        fp.write(f"{now:%Y-%m-%d %H:%M}\t{model}\t{duration}\n")
    sys.exit(0)
m = re.search(r"generate_(video|audio|image)", tool)
if not m:
    sys.exit(0)
kind = m.group(1)


def read_tsv(path):
    rows = []
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            parts = line.rstrip("\n").split("\t")
            try:
                rows.append((datetime.datetime.strptime(parts[0][:16], "%Y-%m-%d %H:%M"), parts[1:]))
            except (ValueError, IndexError):
                pass
    return rows


han = lambda s: "".join(re.findall(r"[가-힣]", s))
problems = []

# 0) 모델 직접 적기
if 0 not in 검사_끔 and not model:
    problems.append("0) 생성 호출에 model 이 없습니다 — 견적 받은 모델 이름을 직접 적으세요(빠지면 기본 모델로 비싸게 뽑힐 수 있음).")

prompt_text = "\n".join(str(v) for v in find(ti, "prompt"))

# 1) 대사 대조
if 1 not in 검사_끔 and prompt_text:
    book = ""
    for f in 대본_파일:
        p = os.path.join(ROOT, f)
        if os.path.exists(p):
            book += han(open(p, encoding="utf-8").read())
    lines = re.findall(r'["“«]([^"”»]*[가-힣][^"”»]*)["”»]', prompt_text)
    if lines and not book:
        problems.append(f"1) 대사가 있는데 대본 파일이 없습니다 — 훅 맨 위 «대본_파일»({', '.join(대본_파일)})을 확인하세요.")
    for ln in lines:
        if book and han(ln) and han(ln) not in book:
            problems.append(f"1) 대본에 없는 대사: «{ln}» — 오타인지 확인하고, 일부러 바꾼 거면 대본(또는 도구/대사_허용.txt)에 먼저 적으세요.")

# 2) 소리 문장 · 숨 단어
if kind == "video" and 2 not in 검사_끔 and prompt_text:
    if not re.search(r"no background music", prompt_text, re.I):
        problems.append("2) 영상 지시문 끝에 «Audio: no background music, …» 문장이 없습니다(docs/규칙/영상생성.md §2).")
    bad = re.findall(r"\b(breath\w*|sigh\w*|exhal\w*)\b", re.sub(r"[Nn]o (deep )?sighs?|no audible breathing", "", prompt_text), re.I)
    if bad:
        problems.append(f"2) 지시문에 숨 단어 {sorted(set(bad))} — 쓰면 그대로 넣습니다. 빼세요.")

# 3) 이스케이프
if 3 not in 검사_끔 and re.search(r"\\u[0-9a-fA-F]{4}", json.dumps(ti, ensure_ascii=False)):
    problems.append("3) 지시문에 \\uXXXX 이스케이프가 남았습니다 — 한글을 그대로 넣으세요.")

# 4) 견적
if 4 not in 검사_끔:
    recent = [(t, r) for t, r in read_tsv(QLED) if now - t < datetime.timedelta(hours=3)]
    if not any((r + ["", ""])[0] == model and ((r + ["", ""])[1] == duration or not duration) for _, r in recent):
        problems.append(f"4) 3시간 안에 같은 모델·길이({model or '?'} · {duration or '?'}초)의 견적이 없습니다 — 견적을 먼저 보여 주세요.")

# 5) 6) 영상: 마지막 생성 뒤 이음 검사판 · 보여줌 기록
if kind == "video":
    last_gen = max([t for t, r in read_tsv(GLED) if r and r[0] == "video"], default=datetime.datetime.min)
    if 5 not in 검사_끔 and not any(t > last_gen for t, _ in read_tsv(os.path.join(LOG, "이음검사_기록.tsv"))):
        problems.append("5) 마지막 영상 생성 뒤 새 이음 검사판이 없습니다 — python 도구/이음_검사판.py <앞 컷> <시작 그림> <출력.jpg> [--새장소]")
    if 6 not in 검사_끔 and not any(t > last_gen for t, _ in read_tsv(os.path.join(LOG, "시작그림_보여줌.tsv"))):
        problems.append("6) 시작 그림을 사용자에게 먼저 보여 준 기록이 없습니다 — 보낸 뒤 python 도구/시작그림_보여줌.py <그림> <컷>")

if problems:
    print("돈 드는 생성을 막았습니다(돈 0):\n- " + "\n- ".join(problems), file=sys.stderr)
    sys.exit(2)

with open(GLED, "a", encoding="utf-8") as fp:
    fp.write(f"{now:%Y-%m-%d %H:%M}\t{kind}\t{model}\t{duration}\n")

# 승인장부에 유효한 승인이 있으면 묻지 않음, 없으면 사용자에게 승인 창
try:
    rows = json.load(open(os.path.join(ROOT, ".claude", "승인장부.json"), encoding="utf-8")).get("승인", [])
except Exception:
    rows = []
today = datetime.date.today().isoformat()
if any(r.get("까지", "") >= today for r in rows):
    sys.exit(0)
print(json.dumps({"hookSpecificOutput": {
    "hookEventName": "PreToolUse",
    "permissionDecision": "ask",
    "permissionDecisionReason": f"크레딧이 드는 생성입니다 ({kind} · {model} · {duration or '-'}초). 견적을 보고 «승인»했을 때만 허용하세요."}},
    ensure_ascii=False))
sys.exit(0)
