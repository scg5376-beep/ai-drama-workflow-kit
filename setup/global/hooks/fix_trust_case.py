# -*- coding: utf-8 -*-
"""(Windows) Claude Code 를 켤 때마다 — 같은 폴더가 드라이브 글자 대소문자만 다르게 두 번 등록돼
한쪽이 «신뢰 안 함»이면 신뢰로 맞춘다.

원인: VS Code 에서 열면 경로가 `c:/Users/...`(소문자)로 넘어와 터미널에서 연 `C:/Users/...` 와 다른 폴더로 등록된다.
      신뢰하지 않은 쪽에서는 상태줄·훅 같은 명령이 실행되지 않아, 상태줄이 사라지고 안전장치(훅)가 안 도는 일이 생긴다.
★ 이미 신뢰한 폴더와 «대소문자만 다른» 항목만 고친다. 처음 보는 폴더를 멋대로 신뢰하지 않는다.
★ 바꿀 것이 없으면 파일을 건드리지 않는다. 실패해도 조용히 끝낸다(Claude 시작을 막지 않는다).
등록: setup/claude_global.py 가 ~/.claude/settings.json 의 SessionStart 훅에 넣는다.
"""
import json, os, shutil, time

p = os.path.expanduser("~/.claude.json")
try:
    d = json.load(open(p, encoding="utf-8"))
    pr = d.get("projects", {})
    key = lambda k: k.replace("\\", "/").lower()
    trusted = {key(k) for k, v in pr.items() if v.get("hasTrustDialogAccepted")}
    changed = False
    for k, v in pr.items():
        if not v.get("hasTrustDialogAccepted") and key(k) in trusted:
            v["hasTrustDialogAccepted"] = True
            changed = True
    if changed:
        bdir = os.path.expanduser("~/.claude/backups")
        os.makedirs(bdir, exist_ok=True)
        shutil.copy(p, os.path.join(bdir, ".claude.json.before-trustfix.%d" % int(time.time())))
        tmp = p + ".tmp"
        json.dump(d, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        os.replace(tmp, p)
except Exception:
    pass
