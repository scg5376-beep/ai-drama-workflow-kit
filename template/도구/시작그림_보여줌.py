# 영상 만들기 전에 «시작 그림을 사용자에게 보여 줬다»를 기록한다. 돈 0.
#   python 도구/시작그림_보여줌.py <보여 준 그림 경로> [컷 이름]
# 순서: 시작 그림(원본 크게 + 이음 검사판)을 사용자에게 보냄 → 이 도구로 기록 → 견적 → «승인» → 영상 생성.
# 돈 생성 훅 6번이 «마지막 영상 생성 뒤 새 기록»이 없으면 영상 생성을 막는다.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _공통 import log

if len(sys.argv) < 2:
    sys.exit("사용법: python 도구/시작그림_보여줌.py <그림> [컷 이름]")
img = sys.argv[1]; cut = sys.argv[2] if len(sys.argv) > 2 else ""
if not os.path.exists(img):
    sys.exit(f"그림 없음: {img}")
log("시작그림_보여줌.tsv", cut, img)
print("기록:", cut, img)
