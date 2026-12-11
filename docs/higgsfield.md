# 힉스필드 연결과 크레딧 안전장치

> 드리미나를 쓴다면 → [dreamina.md](dreamina.md) (공식 연결이 없어 반자동)

## 연결 — 둘 중 하나

### A. claude.ai 커넥터 (추천 — 채팅과 Claude Code 에서 같이 쓰임)

1. 브라우저에서 https://claude.ai → 왼쪽 아래 내 이름 → **설정** → **커넥터**
2. **커스텀 커넥터 추가** → URL 칸에 `https://mcp.higgsfield.ai/mcp`
3. «연결» → 힉스필드 로그인 → 허용
4. Claude Code 를 같은 Claude 계정으로 쓰고 있으면, Claude Code 를 다시 켤 때 힉스필드 도구가 보인다. Claude Code 안에서 `/mcp` 로 목록 확인.

출처: 힉스필드 도움말 «How do I connect Higgsfield to AI agent» (higgsfield.ai/creator-hub/help-center)

### B. Claude Code 에만 붙이기

```
claude mcp add --scope user --transport http higgsfield https://mcp.higgsfield.ai/mcp
```
그 뒤 Claude Code 안에서 `/mcp` → higgsfield → 로그인.
(힉스필드 공식 안내는 A 방식과 CLI 방식을 설명한다. B 는 Claude Code 의 일반 MCP 추가 방식이다.)

### 연결 확인 (돈 0)

Claude Code 에게: **«힉스필드 잔액이랑 쓸 수 있는 영상 모델 목록만 보여줘. 생성은 하지 마»**

## 크레딧 안전장치 — 작업 폴더에 이미 들어 있음

| 장치 | 무엇을 막나 |
|---|---|
| 전역·프로젝트 규칙 | «해봐»를 승인으로 착각하고 생성하는 것 |
| `도구/훅_돈생성검사.py` (생성 직전 자동) | 대본과 다른 대사 · 배경음 금지 문장 누락 · 숨 단어 · 견적 없이 생성 · 견적과 다른 길이·모델 · 모델 이름 누락(기본 모델로 비싸게 뽑힘) · 이음 검사판·시작 그림 확인 없이 영상 생성 |
| 승인 창 | 검사를 다 통과해도 마지막엔 내가 «허용»해야 생성 |
| `.claude/승인장부.json` | 내가 «이 장면은 매번 묻지 마»라고 했을 때만, 기한을 두고 승인 창 생략(검사는 그대로) |
| `작품/영상/돈생성_기록.tsv` | 언제 무엇을 얼마나 뽑았는지 자동 기록 |

## 모델 고르기

- 모델·가격은 자주 바뀐다. **고르기 전에 Claude Code 에게 «영상 모델 목록과 초당 크레딧 보여줘»** 라고 해서 그날 기준으로 본다.
- 정한 모델은 `docs/경로대장.md` «서비스·모델» 표에 이름·길이 범위·초당 크레딧을 적는다 → 다시 안 묻는다.
- 대사 연기가 중요하면 «소리가 같이 나오고 참조 그림 + 목소리 참고를 받는 모델»을 고른다. 고르기 전 짧은 컷 1개로 시험(견적 → 승인).
