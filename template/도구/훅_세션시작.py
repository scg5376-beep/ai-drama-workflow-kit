# 세션이 시작·재개·초기화·«대화 압축»될 때마다 길라잡이·인수인계·최근 작업일지·중단리포트·경로대장을 Claude 에게 자동으로 다시 읽힌다. 돈 0.
# .claude/settings.json 의 SessionStart 훅(matcher: startup|resume|clear|compact)이 부른다.
# 왜: 대화가 길어지면 자동 요약(압축)되며 규칙·경로·결정이 빠진다. 새 세션은 앞 세션이 한 일을 모른다.
#     «읽으라»는 규칙만으로는 새므로, 매번 기계가 넣어 준다.
# 직접 시험: echo '{"source":"compact"}' | python 도구/훅_세션시작.py
import glob, json, os, sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
try:
    ev = json.loads(sys.stdin.buffer.read().decode("utf-8", errors="replace") or "{}")
except Exception:
    ev = {}
src = ev.get("source", "startup")


def part(title, rel, limit, tail=False):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        return ""
    s = open(p, encoding="utf-8", errors="replace").read().strip()
    if len(s) > limit:
        s = ("…(앞부분 생략 — 전체는 파일에서)\n" + s[-limit:]) if tail else (s[:limit] + "\n…(뒷부분 생략 — 전체는 파일에서)")
    return f"\n\n===== {title} ({rel}) =====\n{s}"


logs = sorted(glob.glob(os.path.join(ROOT, "docs", "작업일지", "????-??-??.md")))
stops = [os.path.relpath(f, ROOT) for f in glob.glob(os.path.join(ROOT, "docs", "중단리포트", "*.md"))
         if os.path.basename(f) != "README.md"]

head = {"compact": "★ 대화가 방금 압축(요약)됐다. 앞에서 들은 경로·결정·규칙은 요약에서 빠졌을 수 있다 — 아래 파일 기준으로 다시 맞추고, 기억으로 일하지 않는다.",
        "resume": "세션을 이어서 연다. 마지막 대화 뒤에 파일이 바뀌었을 수 있으니 아래를 기준으로 한다.",
        "clear": "대화를 비웠다. 아래 파일이 지금까지의 기억이다."}.get(src, "새 세션이다. 아래 파일이 지금까지의 기억이다.")
text = (f"[자동 — 세션 시작 훅] {head}\n"
        "이번 일에 맞는 규칙 파일은 길라잡이 §1 표에서 찾아 **실제로 열어 읽은 뒤** 손댄다. 끝낼 때는 docs/규칙/공통_마무리.md.")
if stops:
    text += "\n★ 막힌 일(중단리포트)이 있다 — 먼저 볼 것: " + ", ".join(stops)
text += part("길라잡이", "docs/길라잡이.md", 7000)
text += part("인수인계", "docs/인수인계.md", 2500)
if logs:
    text += part("가장 최근 작업일지", os.path.relpath(logs[-1], ROOT), 3000, tail=True)
    if len(logs) > 1:
        text += "\n(그 앞 작업일지: " + ", ".join(os.path.basename(f) for f in logs[-3:-1]) + " — 필요하면 연다)"
text += part("경로대장", "docs/경로대장.md", 3500)

print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": text}}, ensure_ascii=False))
