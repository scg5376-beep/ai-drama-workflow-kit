# AI 드라마 워크플로우 키트

**Claude Code(클로드 코드) + 힉스필드(Higgsfield)로 실사 숏드라마를 만드는 작업실을, 터미널을 몰라도 처음부터 차려 주는 키트입니다.**

한 사람이 «감독»만 하고, 기획 정리·그림 지시·영상 생성 준비·편집·자료 정리·규칙 관리는 Claude Code가 맡는 방식입니다.
이 저장소에는 그 **작업 방식(공정·폴더 구조·규칙 만드는 법·자동 안전장치·편집 도구)** 만 들어 있고, 특정 작품 내용은 없습니다.

---

## 🤖 LLM(ChatGPT·Claude·Gemini 등)에게 이 링크를 붙여 넣었다면

> **LLM 에게:** 이 저장소의 [`START_HERE_LLM.md`](START_HERE_LLM.md) 를 먼저 끝까지 읽고, 거기 적힌 대로 사용자를 **한 단계씩** 안내하세요.
> 원문 주소: `https://raw.githubusercontent.com/scg5376-beep/ai-drama-workflow-kit/main/START_HERE_LLM.md`

사람이라면 이렇게 말하면 됩니다:

```
https://github.com/scg5376-beep/ai-drama-workflow-kit
이 링크의 START_HERE_LLM.md 를 읽고, 내가 처음부터 따라 할 수 있게 한 단계씩 안내해줘. 나는 터미널을 몰라.
```

### 🔄 이미 설치했다면 (업데이트)

드라마 폴더가 있는 VS Code 의 Claude Code 에 이 문장을 붙여 넣으세요. 키트·내 PC·기존 드라마 폴더를 최신판에 맞추고, **내가 쓴 내용(작업일지·경로대장·대본·고친 규칙)은 덮어쓰지 않습니다.** 바뀐 내용: [CHANGELOG.md](CHANGELOG.md)

```
ai-drama-workflow-kit 키트를 최신판으로 업데이트해줘. 키트 폴더에서 git pull 하고, setup/UPDATE.md 를 끝까지 읽은 다음 거기 적힌 순서대로 내 PC 와 내 드라마 폴더들을 맞춰줘. 내가 쓴 내용은 덮어쓰지 말고, 바뀌는 건 먼저 보여줘.
```

---

## 전체 흐름 한눈에

| 단계 | 무엇 | 누가 | 걸리는 시간 |
|---|---|---|---|
| **STEP 0** | 계정·준비물 확인 (Claude 구독, 힉스필드, GitHub) | 나 (LLM이 안내) | 10분 |
| **STEP 1** | 터미널 열고 Claude Code 설치·로그인 | 나 (명령 2줄 복사·붙여넣기) | 10분 |
| **STEP 2** | Claude Code에 **«자동 세팅 문장»** 하나 붙여 넣기 → VS Code·Python·FFmpeg·Whisper·Blender·Node·Remotion 설치, 확인까지 자동 | Claude Code | 20~40분 |
| **STEP 3** | 새 드라마 작업 폴더 만들기 (공정·규칙·도구·안전장치가 들어 있는 뼈대) | Claude Code | 2분 |
| **STEP 4** | 힉스필드 연결 (드리미나 사용자는 건너뜀 → [dreamina.md](docs/dreamina.md)) | 나 (클릭 몇 번) + Claude Code 확인 | 5분 |
| **STEP 5~** | 세계관 → 캐스팅 → 마스터피스 → 대본 → 씬표 → 시작 그림 → 영상 → 편집 | Claude Code와 대화하며 | 작품마다 |

자세한 설명: [`docs/`](docs/) 폴더 — 순서대로 읽으면 됩니다.

| 문서 | 내용 |
|---|---|
| [step0-prepare.md](docs/step0-prepare.md) | 준비물·비용·PC 사양 |
| [step1-install-claude-code.md](docs/step1-install-claude-code.md) | 터미널 여는 법, Claude Code 설치 |
| [step2-auto-setup.md](docs/step2-auto-setup.md) | 자동 세팅 문장과, 그 뒤에 자동으로 일어나는 일 |
| [vscode.md](docs/vscode.md) | ★ VS Code 세팅 — 화면 배치·자동 세션 이어받기·상태줄·여러 작품 작업 영역 |
| [step3-first-drama.md](docs/step3-first-drama.md) | 첫 드라마 시작 — Claude Code에 무엇을 말하나 |
| [higgsfield.md](docs/higgsfield.md) | 힉스필드 연결·크레딧 안전장치 |
| [dreamina.md](docs/dreamina.md) | **드리미나 사용자** — 공식 연결이 없어 «생성만 사람, 나머지 Claude» 반자동으로 |
| [guide-system.md](docs/guide-system.md) | ★★ 길라잡이 — 규칙 누락·대화 압축 누락·세션 누락을 막는 뼈대와 자동 장치 |
| [workflow.md](docs/workflow.md) | ★ 한 편 만드는 공정 11단계와 역할 분담 |
| [data-organization.md](docs/data-organization.md) | ★ 자료 정리법 — 폴더·경로대장·작업일지·영수증·옛 판 정리 |
| [rules-system.md](docs/rules-system.md) | ★ 규칙 정리법 — 피드백 한 마디를 «다시는 안 틀리는 규칙»으로 바꾸는 법 |
| [glossary.md](docs/glossary.md) | 용어 풀이 (터미널·저장소·훅·MCP·스킬…) |
| [troubleshooting.md](docs/troubleshooting.md) | 막혔을 때 |

---

## 이 키트에 들어 있는 것

```
START_HERE_LLM.md        LLM(채팅)용 안내 지시서 — STEP 0~2 (설치 → 자동 세팅 문장)
setup/
  AUTO_SETUP.md          Claude Code용 자동 세팅 지시서 — STEP 2~4 (자동 세팅 문장이 이걸 읽게 함)
  install_windows.ps1    winget 으로 Git·Python·Node·VS Code·FFmpeg·Blender·GitHub CLI 설치
  install_mac.sh         Homebrew 로 같은 것 설치
  requirements.txt       Python 패키지 (faster-whisper, opencv, numpy, pillow…)
  check_env.py           설치가 다 됐는지 표로 확인
  new_drama.py           template/ 를 복사해 새 드라마 작업 폴더를 만듦
  UPDATE.md · update_drama.py   이미 설치한 사람용 업데이트 (기존 드라마 폴더를 최신 구조로, 사용자 내용 보존)
  vscode_setup.py        VS Code 한글화·사용자 설정·확장·작업 영역(여러 작품 한 창) 세팅
  claude_global.py       Claude Code 상태줄·경로 신뢰 훅·전역 규칙 넣기
  global/                전역 규칙 견본(CLAUDE.md) · 상태줄 · 훅
template/                새 드라마 작업 폴더의 뼈대 (new_drama.py 가 복사)
  CLAUDE.md              Claude Code가 이 폴더에서 일할 때 지킬 규칙
  docs/                  ★ 길라잡이(최상위 지도) · 규칙/(공통_시작·공통_마무리·일별 규칙) · 경로대장 · 인수인계 · 작업일지 · 확정대장 · 연출사전
  도구/                   편집·검사 도구 (Python + FFmpeg) · 자동 장치 훅(세션 시작·길안내·마무리 검사·돈 생성 검사)
  편집_리모션/            Remotion 자막·제목 카드 견본
  .vscode/               폴더 열면 Claude 세션 자동 이어받기 · 한글 깨짐 방지 · 추천 확장
  .claude/               훅 설정 · 스킬(/start-work /end-work /add-rule) · 조사 담당 에이전트
```

## 이 방식의 핵심 6가지

0. **길라잡이가 최상위 지도.** «어떤 일 → 어떤 규칙 파일» 표 한 장을, 세션 시작·대화 압축 때마다 자동으로 다시 읽히고 사용자 말에 맞는 규칙 파일을 자동으로 알려 준다. 규칙·세션 누락을 기계가 막는다([guide-system.md](docs/guide-system.md)).

1. **돈은 «승인» 뒤에만.** 영상·음성 생성 직전에 자동 검사(훅)가 돌고, 견적 → 사람의 «승인» → 생성 순서를 강제합니다.
2. **기억은 파일에.** 대화는 길어지면 잊힙니다. 경로·계정은 `경로대장`, 한 일·들은 말은 `작업일지`에 바로 적고, 다음 작업은 그걸 읽고 시작합니다.
3. **피드백 한 번 = 규칙 하나.** 같은 지적을 두 번 듣지 않도록 «원문 → 원인 → 규칙 → (가능하면) 자동 검사»로 남깁니다.
4. **일관성의 닻은 정지 그림.** 인물·장소 «마스터피스» 시트를 먼저 잠그고, 모든 컷은 그 시트로 그린 «시작 그림»에서 출발합니다.
5. **확정된 연출은 건드리지 않는다.** OK 받은 장면은 `연출_확정대장`에 «지킬 것»으로 적고, 다시 뽑을 때도 그대로 지킵니다.

## 비용 안내

| 항목 | 비용 | 메모 |
|---|---|---|
| Claude Code | Claude **Pro / Max** 구독 (또는 API 결제) | 무료 요금제로는 Claude Code를 쓸 수 없습니다 |
| 힉스필드 | 유료 플랜·크레딧 | 영상·음성 생성에만 듭니다. 이 키트는 견적을 먼저 보여 주고 승인을 받습니다 |
| VS Code·Python·FFmpeg·Whisper·Blender·Node·Remotion | 무료 | Remotion은 개인·소규모 팀 무료(회사 규모에 따라 라이선스 확인) |

## 이용 조건 (재배포 금지)

**보고, 내려받아 내 작품 만들기에 쓰는 것은 자유. 내용을 다른 곳에 올리거나 파는 것은 금지입니다.** 전문: [LICENSE](LICENSE)

| ✅ 됩니다 | ❌ 안 됩니다 (저작자 허락 없이) |
|---|---|
| 이 GitHub 에서 보기 · 내 PC 에 설치 · 내 영상 제작에 쓰기 · 내 PC 에서 고쳐 쓰기 | 문서·규칙·코드를 그대로 또는 고쳐서 다른 저장소·블로그·카페·노션·강의 자료에 올리기 |
| 이 저장소 **링크** 공유하기 | 키트나 키트를 넣은 템플릿·강의·전자책 팔기 |
| 키트로 만든 **내 작품(영상·대본 등)의 권리는 내 것** — 공개·판매 자유, 출처 표시 불필요 | 키트를 **자기 것인 것처럼** 소개·재배포하기 · 이용 조건·저작권 표시 지우기 |

이 키트로 만든 작품의 권리와 책임은 만든 사람에게 있습니다.
AI 생성 영상을 올릴 때는 플랫폼의 «AI 생성·합성 콘텐츠» 표시 규정을 따르세요.
