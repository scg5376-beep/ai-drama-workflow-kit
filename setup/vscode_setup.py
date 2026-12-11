# VS Code 세팅 — 우리가 실제로 쓰는 방식 그대로. 돈 0.
#   python setup/vscode_setup.py 사용자설정 [--적용]                     ← Claude 창 위치 등 «내 VS Code 전체» 설정
#   python setup/vscode_setup.py 확장                                     ← 추천 확장 설치
#   python setup/vscode_setup.py 한글 [--적용]                            ← VS Code 메뉴·화면을 한국어로(언어 팩 + 표시 언어)
#   python setup/vscode_setup.py 작업영역 "<작업 폴더>" "<보이는 이름>" [--적용]  ← 여러 작품을 한 VS Code 창에 모으기
# --적용 이 없으면 «무엇이 바뀌는지»만 보여 준다. 이미 있는 값은 절대 덮어쓰지 않고, 없는 것만 더한다.
# 고치기 전에 원래 파일을 «파일명.bak-날짜» 로 남긴다.
import datetime, json, os, platform, re, shutil, subprocess, sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# 내 VS Code 전체에 넣는 설정 (작업 폴더마다 다른 설정은 template/.vscode/settings.json)
USER_SETTINGS = {
    "claudeCode.preferredLocation": "panel",   # Claude Code 창을 아래 패널(터미널 옆)에 — 파일을 보며 대화하기 편함
    "workbench.startupEditor": "none",          # 시작 화면(환영 탭) 안 띄움
    "editor.accessibilitySupport": "off",       # 화면 낭독기 모드 안내 창이 자꾸 뜨는 것 방지
    "files.autoSave": "afterDelay",
    "terminal.integrated.enableMultiLinePasteWarning": "never",   # 여러 줄 붙여넣기 경고 끔(지시문 붙여넣기용)
}
EXTENSIONS = ["anthropic.claude-code", "ms-ceintl.vscode-language-pack-ko", "ms-python.python",
              "yzhang.markdown-all-in-one", "bierner.markdown-preview-github-styles", "eamodio.gitlens"]
WS_SETTINGS = {
    "files.autoSave": "afterDelay",
    "explorer.sortOrder": "type",
    "search.exclude": {"**/node_modules": True, "**/.git": True},
    "git.ignoreLimitWarning": True,
}


def user_settings_path():
    s = platform.system()
    if s == "Windows":
        return os.path.join(os.environ.get("APPDATA", ""), "Code", "User", "settings.json")
    if s == "Darwin":
        return os.path.expanduser("~/Library/Application Support/Code/User/settings.json")
    return os.path.expanduser("~/.config/Code/User/settings.json")


def load_jsonc(path):
    """VS Code 설정은 주석·끝 쉼표가 허용된 JSON 이다. 문자열 밖의 주석과 끝 쉼표를 지우고 읽는다."""
    if not os.path.exists(path):
        return {}
    s = open(path, encoding="utf-8-sig").read()
    out, i, n, in_str = [], 0, len(s), False
    while i < n:
        c = s[i]
        if in_str:
            out.append(c)
            if c == "\\" and i + 1 < n:
                out.append(s[i + 1]); i += 2; continue
            if c == '"':
                in_str = False
            i += 1; continue
        if c == '"':
            in_str = True; out.append(c); i += 1; continue
        if s.startswith("//", i):
            while i < n and s[i] != "\n":
                i += 1
            continue
        if s.startswith("/*", i):
            j = s.find("*/", i + 2); i = n if j < 0 else j + 2; continue
        out.append(c); i += 1
    clean = re.sub(r",(\s*[}\]])", r"\1", "".join(out))
    return json.loads(clean) if clean.strip() else {}


def backup(path):
    if os.path.exists(path):
        b = f"{path}.bak-{datetime.datetime.now():%Y%m%d-%H%M%S}"
        shutil.copy(path, b)
        return b


def merge_missing(cur, add):
    plan = {k: v for k, v in add.items() if k not in cur}
    return plan


def cmd_user(apply):
    p = user_settings_path()
    try:
        cur = load_jsonc(p)
    except Exception as e:
        print(f"[멈춤] {p} 를 읽지 못했습니다({e}). 파일을 건드리지 않습니다 — 아래 값을 VS Code 설정에 직접 넣어 주세요:")
        print(json.dumps(USER_SETTINGS, ensure_ascii=False, indent=2)); return
    plan = merge_missing(cur, USER_SETTINGS)
    keep = {k: cur[k] for k in USER_SETTINGS if k in cur and cur[k] != USER_SETTINGS[k]}
    print(f"사용자 설정 파일: {p}")
    print("더할 것:" if plan else "더할 것 없음(이미 다 있음)")
    for k, v in plan.items():
        print(f"  + {k} = {json.dumps(v, ensure_ascii=False)}")
    for k, v in keep.items():
        print(f"  = {k} 는 이미 {json.dumps(v, ensure_ascii=False)} 로 되어 있어 그대로 둠")
    if plan and apply:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        b = backup(p)
        cur.update(plan)
        json.dump(cur, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print(f"적용함 (원본 보관: {b or '새 파일'})")
    elif plan:
        print("→ 적용하려면 --적용")


def cmd_ext():
    code = shutil.which("code")
    if not code:
        print("[멈춤] code 명령이 없습니다. VS Code 설치 뒤 터미널을 새로 열거나, 맥은 VS Code 에서 Cmd+Shift+P → 'Shell Command: Install code command in PATH'"); return
    for e in EXTENSIONS:
        r = subprocess.run([code, "--install-extension", e, "--force"], capture_output=True, text=True, shell=platform.system() == "Windows")
        print(("  ✅ " if r.returncode == 0 else "  ❌ ") + e)


def cmd_korean(apply):
    """VS Code 메뉴·화면을 한국어로. 한국어 언어 팩 설치 + ~/.vscode/argv.json 에 "locale": "ko".
    argv.json 은 주석이 많은 파일이라 통째로 다시 쓰지 않고, 첫 «{» 바로 뒤에 한 줄만 끼워 넣는다(주석 보존)."""
    code = shutil.which("code")
    if code:
        r = subprocess.run([code, "--list-extensions"], capture_output=True, text=True, shell=platform.system() == "Windows")
        has_pack = "ms-ceintl.vscode-language-pack-ko" in r.stdout.lower()
        print(("  ✅ " if has_pack else "  + ") + "한국어 언어 팩(ms-ceintl.vscode-language-pack-ko)" + ("" if has_pack else " 설치"))
        if not has_pack and apply:
            subprocess.run([code, "--install-extension", "ms-ceintl.vscode-language-pack-ko", "--force"],
                           capture_output=True, shell=platform.system() == "Windows")
    else:
        print("  ⚠ code 명령이 없어 언어 팩 설치는 건너뜀 (VS Code 설치·터미널 재시작 뒤 다시)")
    # git 이 한글 파일 이름을 «\354\236\221…» 처럼 깨서 보여 주지 않게 (core.quotepath false) — 없을 때만
    if shutil.which("git"):
        qp = subprocess.run(["git", "config", "--global", "--get", "core.quotepath"], capture_output=True, text=True).stdout.strip()
        if qp == "false":
            print("  ✅ git 한글 파일 이름 그대로 보기(core.quotepath=false)")
        elif qp:
            print(f"  = git core.quotepath 가 이미 «{qp}» 로 정해져 있어 그대로 둠")
        else:
            print("  + git 한글 파일 이름 그대로 보기(core.quotepath=false)")
            if apply:
                subprocess.run(["git", "config", "--global", "core.quotepath", "false"])
    p = os.path.join(os.path.expanduser("~"), ".vscode", "argv.json")
    try:
        cur = load_jsonc(p)
    except Exception as e:
        print(f"[멈춤] {p} 를 읽지 못했습니다({e}) — 손대지 않습니다. VS Code 에서 Ctrl+Shift+P → 'Configure Display Language' → 한국어"); return
    if cur.get("locale") == "ko":
        print(f"  ✅ 표시 언어 이미 한국어 ({p})"); return
    if "locale" in cur:
        print(f"  = 표시 언어가 이미 «{cur['locale']}» 로 정해져 있어 그대로 둠 — 바꾸려면 VS Code 에서 Ctrl+Shift+P → 'Configure Display Language' → 한국어"); return
    print(f"  + 표시 언어 한국어: {p} 에 \"locale\": \"ko\"")
    if not apply:
        print("→ 적용하려면 --적용"); return
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if os.path.exists(p):
        backup(p)
        s = open(p, encoding="utf-8-sig").read()
        i = s.find("{")
        rest = s[i + 1:]
        comma = "," if re.search(r'"\s*:', rest) else ""      # 뒤에 다른 값이 있으면 쉼표
        s = s[:i + 1] + f'\n\t// 표시 언어 (한국어) — ai-drama-workflow-kit\n\t"locale": "ko"{comma}\n' + rest
    else:
        s = '{\n\t// 표시 언어 (한국어) — ai-drama-workflow-kit\n\t"locale": "ko"\n}\n'
    open(p, "w", encoding="utf-8").write(s)
    load_jsonc(p)   # 고친 뒤에도 읽히는지 확인(안 읽히면 여기서 오류 → 백업에서 되살리면 됨)
    print("적용함 — VS Code 를 완전히 껐다 켜면(창 전부 닫기) 메뉴가 한국어로 바뀝니다.")


def cmd_workspace(folder, name, apply):
    folder = os.path.abspath(folder).replace("\\", "/")
    desk = os.path.join(os.path.expanduser("~"), "Desktop")
    ws = os.path.join(desk if os.path.isdir(desk) else os.path.expanduser("~"), "작업.code-workspace")
    data = load_jsonc(ws) if os.path.exists(ws) else {"folders": [], "settings": WS_SETTINGS}
    data.setdefault("folders", [])
    norm = lambda p: os.path.normcase(os.path.abspath(p))
    if any(norm(f.get("path", "")) == norm(folder) for f in data["folders"]):
        print(f"이미 작업 영역에 있음: {folder}  ({ws})"); return
    print(f"작업 영역 파일: {ws}\n  + «{name}» → {folder}")
    if not apply:
        print("→ 적용하려면 --적용"); return
    backup(ws)
    data["folders"].append({"name": name, "path": folder})
    json.dump(data, open(ws, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("적용함 — 이 파일을 더블클릭(또는 code \"" + ws + "\")하면 모든 작품 폴더가 한 창에 보입니다.")


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    apply = "--적용" in sys.argv
    if not a:
        sys.exit("사용법: python setup/vscode_setup.py 사용자설정|확장|한글|작업영역 ... [--적용]")
    if a[0] == "사용자설정":
        cmd_user(apply)
    elif a[0] == "확장":
        cmd_ext()
    elif a[0] == "한글":
        cmd_korean(apply)
    elif a[0] == "작업영역" and len(a) >= 3:
        cmd_workspace(a[1], a[2], apply)
    else:
        sys.exit("사용법: python setup/vscode_setup.py 사용자설정|확장|한글|작업영역 \"<폴더>\" \"<이름>\" [--적용]")
