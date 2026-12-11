import React from "react";
import { AbsoluteFill, Composition, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

// 제목 카드: 글자가 살짝 커지며 떠오르고, 끝에 서서히 사라진다.
// 바꾸는 법: Claude Code 에게 «제목 카드 글꼴을 ○○로, 색을 ○○로 바꿔줘» → npm run title
type Props = { title: string; sub: string };

const TitleCard: React.FC<Props> = ({ title, sub }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const rise = spring({ frame, fps, config: { damping: 200 } });
  const out = interpolate(frame, [durationInFrames - 18, durationInFrames], [1, 0], { extrapolateLeft: "clamp" });
  return (
    <AbsoluteFill style={{ backgroundColor: "#0e0e12", justifyContent: "center", alignItems: "center", opacity: out }}>
      <div style={{
        color: "white", fontSize: 120, fontWeight: 700, letterSpacing: 4,
        fontFamily: "'Malgun Gothic', 'Apple SD Gothic Neo', 'Noto Sans KR', sans-serif",
        transform: `translateY(${(1 - rise) * 30}px) scale(${0.96 + rise * 0.04})`, opacity: rise,
      }}>{title}</div>
      <div style={{ color: "#bbb", fontSize: 44, marginTop: 24, opacity: interpolate(frame, [12, 30], [0, 1], { extrapolateRight: "clamp" }),
        fontFamily: "'Malgun Gothic', 'Apple SD Gothic Neo', 'Noto Sans KR', sans-serif" }}>{sub}</div>
    </AbsoluteFill>
  );
};

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="TitleCard" component={TitleCard} durationInFrames={72} fps={24} width={1920} height={1080}
      defaultProps={{ title: "{{제목}}", sub: "1화" }} />
    <Composition id="EndCard" component={TitleCard} durationInFrames={72} fps={24} width={1920} height={1080}
      defaultProps={{ title: "다음 화에 계속", sub: "" }} />
  </>
);
