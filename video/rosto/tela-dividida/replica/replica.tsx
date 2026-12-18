// Réplica de estudo do template Tela dividida (540x960, 24 fps, 192 quadros).
// Estudo interno: nunca publicar. A camada de vídeo é o próprio template;
// por cima, refeito no Raea, o painel de abertura (quadros 0-57) e o painel NOME (185-191).
// Medidas vêm de medidas.md; cada número aqui foi medido no template.
import { AbsoluteFill, Composition, Video, interpolate, registerRoot, staticFile, useCurrentFrame } from "raea";
import { loadFont } from "raea/text";

loadFont("Inter");
loadFont("JetBrains Mono");

const FUNDO = "rgb(13,14,17)";
const CANTO = "rgb(100,98,80)";
const AMARELO = "rgb(248,214,95)";
const NUMERO = "rgb(234,231,229)";
const SUAVE = 0.4; // o template é um vídeo macio (upscale + compressão): blur leve em texto e formas
const c = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// valor mostrado em cada quadro da contagem (medido quadro a quadro)
const conta = (f: number) => (f <= 3 ? "0,0" : f <= 5 ? "0,1" : f === 6 ? "0,4" : f === 7 ? "0,7" : f === 8 ? "1,2" : f === 9 ? "1,3" : "1,4");
// largura do sublinhado por quadro (px), cresce do centro
const SUB: Record<number, number> = { 14: 4, 15: 24, 16: 69, 17: 130, 18: 204 };

const Cantos = ({ o = 1 }: { o?: number }) => {
  const L = 22, e = 2;
  const canto = (x: number, y: number, h: "l" | "r", v: "t" | "b") => (
    <div style={{
      position: "absolute", left: x, top: y, width: L, height: L, opacity: o,
      borderLeft: h === "l" ? `${e}px solid ${CANTO}` : undefined, borderRight: h === "r" ? `${e}px solid ${CANTO}` : undefined,
      borderTop: v === "t" ? `${e}px solid ${CANTO}` : undefined, borderBottom: v === "b" ? `${e}px solid ${CANTO}` : undefined,
    }} />
  );
  return <>{canto(28, 103, "l", "t")}{canto(490, 103, "r", "t")}{canto(28, 394, "l", "b")}{canto(490, 394, "r", "b")}</>;
};

const Pilula = () => {
  // duas caixas brancas sobrepostas (raio 12), texto centrado em x 268,75; contorno medido com subpixel
  const caixa = (x: number, y: number, w: number, h: number) => (
    <div style={{ position: "absolute", left: x, top: y, width: w, height: h, background: "#fff", borderRadius: 12 }} />
  );
  const texto = (txt: string, y: number) => (
    <div style={{
      position: "absolute", left: 0, width: 539, top: y, height: 40, lineHeight: "40px", textAlign: "center",
      fontFamily: "Inter", fontWeight: 700, fontSize: 28.5, color: "#0b0b0c", filter: `blur(${SUAVE}px)`,
    }}>{txt}</div>
  );
  return <>{caixa(153.5, 347.5, 230.5, 44)}{caixa(122.7, 388.5, 292, 42.3)}{texto("A água em lata", 350)}{texto("que vendeu atitude", 391)}</>;
};

const Abertura = () => {
  const f = useCurrentFrame();
  const escala = (1 + 0.00068 * f) * (f === 13 ? 1.042 : 1);
  const sub = f < 14 ? 0 : SUB[f] ?? 208 + (f - 19) * 0.08;
  return (
    <AbsoluteFill style={{ height: 480, background: FUNDO, overflow: "hidden" }}>
      <Cantos o={interpolate(f, [0, 2], [0.3, 1], c)} />
      <div style={{
        position: "absolute", left: 0, top: 0, width: 540, height: 480,
        transform: `translateY(${interpolate(f, [0, 2], [16, 0], c)}px) scale(${escala})`, transformOrigin: "271px 256px",
        opacity: interpolate(f, [0, 2], [0.36, 1], c), filter: `blur(${interpolate(f, [0, 2], [3, SUAVE], c)}px)`,
      }}>
        <div style={{
          position: "absolute", left: 0, width: 540, top: 184, textAlign: "center",
          fontFamily: "Inter", fontWeight: 800, fontSize: 90.25, lineHeight: "140px", letterSpacing: -4, color: NUMERO, fontVariantNumeric: "tabular-nums",
        }}>{`US$ ${conta(f)} bi`}</div>
        <div style={{ position: "absolute", top: 305, height: 5, left: 269 - sub / 2, width: sub, background: AMARELO }} />
      </div>
      <Pilula />
    </AbsoluteFill>
  );
};

const Replica = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Video src={staticFile("ed-dividida.mp4")} style={{ width: 540, height: 960 }} />
      {f <= 57 && <Abertura />}
      {f >= 185 && <AbsoluteFill style={{ height: 480 }}><NomeEm f0={185} /></AbsoluteFill>}
    </AbsoluteFill>
  );
};

// o painel NOME com o relógio começando em 0 no quadro f0
const NomeEm = ({ f0 }: { f0: number }) => {
  const f = useCurrentFrame() - f0;
  const s = f === 0 ? 1.12 : f === 1 ? 1.015 : 1;
  return (
    <AbsoluteFill style={{ height: 480, background: FUNDO, overflow: "hidden" }}>
      <Cantos />
      <div style={{
        position: "absolute", left: 197, top: 125, width: 148, height: 84, borderRadius: 42, background: "rgb(26,30,36)",
        display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${s})`,
        fontFamily: "JetBrains Mono", fontWeight: 500, fontSize: 30, color: "rgb(232,232,232)",
      }}>NOME</div>
    </AbsoluteFill>
  );
};

registerRoot(() => <Composition id="replica" component={Replica} width={540} height={960} fps={24} durationInFrames={192} />);
