# 드리미나(Dreamina) 반자동 — 사람이 드리미나 웹에 넣을 것을 컷마다 한 폴더로 묶는다. 돈 0.
#   python 도구/드리미나_묶음.py <컷ID> <시작그림.png> <지시문.txt> [--끝그림=<png>] [--참고=a.png,b.png] [--길이=5] [--화면비=16:9] [--모델=<드리미나 화면의 모델 이름>]
# 결과: 검수/드리미나/<컷ID>/ 에 1_시작그림.png · (2_끝그림.png) · 참고_N.png · 지시문.txt · 순서.txt
# 왜 반자동인가: 드리미나는 공식 API·MCP 가 없고, 이용약관이 자동 스크립트로 서비스를 조작하는 것을 금지한다(계정 정지 위험).
#   그래서 «생성 버튼»은 사람이 누르고, 나머지(지시문·그림 준비·받기·검사·편집)는 Claude Code 가 한다. (docs/규칙/드리미나.md)
# 묶기 전에 평소처럼: 이음 검사판 → 시작 그림을 사용자에게 보여 줌 → 사용자 «승인». 생성 크레딧은 사용자의 드리미나 계정에서 나간다.
import os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _공통 import ROOT, log, opts

pos, op = opts(sys.argv[1:])
if len(pos) < 3:
    sys.exit("사용법: python 도구/드리미나_묶음.py <컷ID> <시작그림.png> <지시문.txt> [--끝그림=] [--참고=a,b] [--길이=5] [--화면비=16:9] [--모델=]")
cut, start, prompt_file = pos[:3]
for f in [start, prompt_file] + ([op["끝그림"]] if "끝그림" in op else []) + (str(op["참고"]).split(",") if "참고" in op else []):
    if not os.path.exists(f):
        sys.exit(f"[멈춤] 파일 없음: {f}")
out = os.path.join(ROOT, "검수", "드리미나", cut)
os.makedirs(out, exist_ok=True)
ext = lambda p: os.path.splitext(p)[1].lower() or ".png"
shutil.copy(start, os.path.join(out, "1_시작그림" + ext(start)))
if "끝그림" in op:
    shutil.copy(op["끝그림"], os.path.join(out, "2_끝그림" + ext(op["끝그림"])))
refs = [r for r in str(op.get("참고", "")).split(",") if r]
for i, r in enumerate(refs, 1):
    shutil.copy(r, os.path.join(out, f"참고_{i}{ext(r)}"))
prompt = open(prompt_file, encoding="utf-8").read().strip()
open(os.path.join(out, "지시문.txt"), "w", encoding="utf-8").write(prompt + "\n")
길이, 화면비, 모델 = op.get("길이", "5"), op.get("화면비", "16:9"), op.get("모델", "(docs/경로대장.md 에 적은 모델)")
steps = f"""드리미나에 넣는 순서 — {cut}
1. dreamina.capcut.com → AI Video(영상 만들기) → 이미지로 영상(Image to video)
2. 모델: {모델}   길이: {길이}초   화면비: {화면비}
3. 첫 프레임에 «1_시작그림» 올리기{' · 끝 프레임에 «2_끝그림» 올리기' if '끝그림' in op else ' (끝 프레임은 비워 둠)'}
{'4. 참고 그림: ' + ', '.join(f'참고_{i}' for i in range(1, len(refs) + 1)) + ' (화면에 참고 이미지 칸이 있을 때만)' if refs else '4. 참고 그림 없음'}
5. «지시문.txt» 내용을 통째로 복사해 프롬프트 칸에 붙여넣기 (고치지 말 것 — 대사는 대본과 글자까지 맞춰 둠)
6. 생성 → 다 되면 다운로드(기본 «다운로드» 폴더)
7. Claude Code 에게: «{cut} 받아와»  →  python 도구/드리미나_받기.py {cut} <저장할 경로>
※ 크레딧은 이 단계에서 내 드리미나 계정에서 나갑니다. 화면에 뜨는 크레딧 숫자를 Claude Code 에게 알려 주면 기록합니다.
"""
open(os.path.join(out, "순서.txt"), "w", encoding="utf-8").write(steps)
log("드리미나_묶음.tsv", cut, out, 길이, 모델)
print(f"묶음: {out}\n\n{steps}")
