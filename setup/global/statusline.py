# -*- coding: utf-8 -*-
"""Claude Code 상태줄 — 입력 칸 아래에 «컨텍스트(대화 기억) 얼마나 찼나»와 «구독 사용량»을 막대로 보여 준다.

왜: 대화가 차면 자동 요약되며 앞일을 잊는다. 미리 보이면 «/end-work 로 기록하고 새로 시작»할 때를 안다.
    5시간·주간 사용량이 보이면 큰 작업을 언제 돌릴지 정할 수 있다.
★ Claude Code 가 넘겨 주는 값만 쓴다. 값이 없으면 그 줄을 만들지 않는다(추측해서 숫자를 만들지 않음).
등록: setup/claude_global.py 가 ~/.claude/settings.json 의 statusLine 에 넣는다.
"""
import json, sys, time

C = lambda n, s: "\033[%sm%s\033[0m" % (n, s)
DIM, GRN, YEL, RED, WHT = "2;37", "32", "33", "31", "1;37"


def bar(pct, width=18):
    pct = max(0.0, min(100.0, pct or 0.0))
    fill = int(round(pct / 100.0 * width))
    return "█" * fill + "░" * (width - fill)


def tone(pct):
    return GRN if (pct or 0) < 50 else (YEL if pct < 80 else RED)


def tok(n):
    return "%.0fk" % (n / 1000.0) if n < 1_000_000 else "%.1fM" % (n / 1_000_000.0)


def left(ts):
    try:
        s = float(ts) - time.time()
    except (TypeError, ValueError):
        return ""
    if s <= 0:
        return ""
    h, m = int(s // 3600), int(s % 3600 // 60)
    return "%d일 %d시간 뒤 초기화" % (h // 24, h % 24) if h >= 24 else ("%d시간 %d분 뒤 초기화" % (h, m) if h else "%d분 뒤 초기화" % m)


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace", newline="\n")
    except Exception:
        pass
    try:
        st = json.load(sys.stdin)
    except Exception:
        st = {}
    lines = []
    model = (st.get("model") or {}).get("display_name") or ""
    cw = st.get("context_window") or {}
    pct, used, size = cw.get("used_percentage"), cw.get("total_input_tokens"), cw.get("context_window_size")
    if pct is not None:
        extra = C(DIM, " %s/%s" % (tok(used), tok(size))) if used and size else ""
        lines.append("%s %s %s%s  %s" % (C(WHT, "대화 기억"), C(tone(pct), "[%s]" % bar(pct)), C(tone(pct), "%3.0f%%" % pct),
                                          extra, C(DIM, model)))
    elif model:
        lines.append(C(DIM, model))
    rl = st.get("rate_limits") or {}
    bits = []
    for key, label in (("five_hour", "5시간"), ("seven_day", "주간")):
        w = rl.get(key) or {}
        if w.get("used_percentage") is not None:
            p = w["used_percentage"]; l = left(w.get("resets_at"))
            bits.append(C(tone(p), "%s %.0f%%" % (label, p)) + (C(DIM, " " + l) if l else ""))
    if bits:
        lines.append("%s  %s" % (C(WHT, "사용량"), " · ".join(bits)))
    sys.stdout.write("\n".join(lines))


if __name__ == "__main__":
    main()
