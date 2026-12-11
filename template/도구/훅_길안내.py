# 사용자가 말할 때마다 — 길라잡이 §1 표의 «이런 말이 나오면» 단어가 들어 있으면, 그 줄의 규칙 파일을 먼저 읽으라고 Claude 에게 알린다. 돈 0.
# .claude/settings.json 의 UserPromptSubmit 훅이 부른다. 막지는 않고 알림만 붙인다.
# 표는 docs/길라잡이.md 에서 매번 새로 읽는다 → 길라잡이에 줄을 더하면 바로 반영된다(이 파일은 안 고쳐도 됨).
# 직접 시험: echo '{"prompt":"S03 다시 뽑자"}' | python 도구/훅_길안내.py
import json, os, re, sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
try:
    prompt = json.loads(sys.stdin.buffer.read().decode("utf-8", errors="replace") or "{}").get("prompt", "")
except Exception:
    sys.exit(0)
gp = os.path.join(ROOT, "docs", "길라잡이.md")
if not prompt or not os.path.exists(gp):
    sys.exit(0)

rows, in_table = [], False
for line in open(gp, encoding="utf-8"):
    if line.startswith("## "):
        in_table = line.startswith("## 1")
        continue
    if not in_table or not line.startswith("|") or "---" in line:
        continue
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cells) < 3 or cells[1] in ("이런 말이 나오면",):
        continue
    words = [w.strip(" «»\"'") for w in re.split(r"[·,/]", cells[1]) if w.strip(" «»\"'")]
    rows.append((cells[0], words, cells[2]))

squash = lambda s: re.sub(r"\s+", "", s.lower())
p = squash(prompt)
hits = [(job, files, [w for w in words if squash(w) in p]) for job, words, files in rows]
hits = [h for h in hits if h[2]][:3]
end = re.search(r"마무리|여기까지|오늘 끝|정리해", prompt)
if not hits and not end:
    sys.exit(0)
msg = ["[자동 — 길라잡이] 손대기 전에 아래 규칙 파일을 실제로 열어 읽는다(기억으로 하지 않는다):"]
for job, files, ws in hits:
    msg.append(f"- {job} («{'·'.join(ws)}»): {files}")
if end:
    msg.append("- 마무리: docs/규칙/공통_마무리.md (검사 → 작업일지·인수인계 기록 → 남은 프로그램 정리 → 보고)")
print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "\n".join(msg)}},
                 ensure_ascii=False))
