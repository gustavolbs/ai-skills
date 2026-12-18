// Internal study: frame-by-frame replica of the reference "colagem.mp4" (288x512, 24 fps, 120 frames).
// Never publish. refA.png / refC.png are crops of the reference used only to isolate the type and motion.
// All positions are in reference pixels (288 wide) and scaled by K to the 1080 canvas.
// Times are reference file numbers (1..120): file = frame + 1.
import { AbsoluteFill, Composition, Img, registerRoot, staticFile, useCurrentFrame } from "raea";

const K = 1080 / 288;
const BEGE = "#dfd6c9", LARANJA = "#ef5d24", BLOCO = "#fb581c", TINTA = "#140f08", CREME = "#ece3da";

// piecewise linear keyframes, clamped
const kf = (t: number, ts: number[], vs: number[]) => {
  if (t <= ts[0]) return vs[0];
  for (let i = 1; i < ts.length; i++) if (t <= ts[i]) return vs[i - 1] + ((vs[i] - vs[i - 1]) * (t - ts[i - 1])) / (ts[i] - ts[i - 1]);
  return vs[vs.length - 1];
};
// letter rise: exponential ease-out, measured 1 - 2^(-2t) per frame
const sobe = (t: number) => (t <= 0 ? 0 : 1 - Math.pow(2, -2 * t));

const ANTON = { fam: "Anton", cap: 1760 / 2048, top: (1 - 3083 / 2048) / 2 + 2409 / 2048 - 1760 / 2048 };
const SERIF = { fam: "Liga", base: (1 - 1.3) / 2 + 0.99 };

// one line of Anton, letter by letter; capTop and x in reference px, size = font size in reference px
function Linha(p: { t: number; txt: string; x: number; capTop: number; size: number; cor: string; ini: number; passo: number; sobeDe?: number; ls?: number; inis?: number[]; taxa?: number; sx?: number }) {
  const fs = p.size * K;
  return (
    <div style={{ position: "absolute", left: p.x * K, top: (p.capTop - ANTON.top * p.size) * K, fontFamily: ANTON.fam, fontSize: fs, lineHeight: 1, color: p.cor, whiteSpace: "pre", display: "flex" }}>
      {[...p.txt].map((ch, i) => {
        const dt = p.t - (p.inis ? p.inis[i] : p.ini + i * p.passo);
        const k = sobe(dt), y = dt <= 0 ? 1 : Math.pow(2, -(p.taxa ?? 2) * dt);
        return <span key={i} style={{ display: "inline-block", marginRight: (p.ls ?? 0) * K, opacity: k, transform: `translateY(${(y * (p.sobeDe ?? 36) * K).toFixed(2)}px) scaleX(${p.sx ?? 1})` }}>{ch}</span>;
      })}
    </div>
  );
}

function Serif(p: { txt: string; x: number; base: number; size: number; cor: string; op?: number }) {
  const fs = p.size * K;
  return <div style={{ position: "absolute", left: p.x * K, top: (p.base - SERIF.base * p.size) * K, fontFamily: SERIF.fam, fontSize: fs, lineHeight: 1, color: p.cor, whiteSpace: "pre", opacity: p.op ?? 1 }}>{p.txt}</div>;
}

function SerifSobe(p: { t: number; txt: string; x: number; base: number; size: number; cor: string; inis: number[]; corte: number; ate: number }) {
  const fs = p.size * K, top = (p.base - SERIF.base * p.size) * K;
  const clip = p.t < p.ate;
  return (
    <div style={{ position: "absolute", left: p.x * K, top: 0, width: 1080 - p.x * K, height: clip ? p.corte * K : 1920, overflow: "hidden" }}>
      <div style={{ position: "absolute", left: 0, top, fontFamily: SERIF.fam, fontSize: fs, lineHeight: 1, color: p.cor, whiteSpace: "pre", display: "flex" }}>
        {[...p.txt].map((ch, i) => {
          const dt = p.t - p.inis[i];
          const y = dt <= 0 ? 1 : Math.pow(0.55, dt);
          return <span key={i} style={{ display: "inline-block", marginRight: -0.8 * K, transform: `translateY(${(y * 40 * K).toFixed(2)}px)` }}>{ch}</span>;
        })}
      </div>
    </div>
  );
}

// corner marks: corner points of the frame rectangle, arms pointing outward
function Marcas({ dx }: { dx: number }) {
  const a = 12 * K, w = 3;
  const m = (x: number, y: number, sx: number, sy: number, i: number) => (
    <div key={i}>
      <div style={{ position: "absolute", left: x * K + dx * K - (sx < 0 ? a : 0), top: y * K - w / 2, width: a, height: w, background: TINTA }} />
      <div style={{ position: "absolute", left: x * K + dx * K - w / 2, top: y * K - (sy < 0 ? a : 0), width: w, height: a, background: TINTA }} />
    </div>
  );
  return <>{[m(30.6, 83.85, -1, -1, 0), m(257.75, 83.85, 1, -1, 1), m(30.6, 380.4, -1, 1, 2), m(257.75, 380.4, 1, 1, 3)]}</>;
}

// guides: a light line with a faint dark line beside it (measured per background)
const faixa = (x0: number, x1: number, y0: number, y1: number, cor: string) => (
  <div style={{ position: "absolute", left: x0 * K, top: y0 * K, width: (x1 - x0) * K, height: (y1 - y0) * K, background: cor }} />
);
const Guias = ({ bege }: { bege?: boolean }) =>
  bege ? (
    <>
      {faixa(0, 288, 232.1, 234.4, "rgba(255,255,255,0.25)")}
      {faixa(0, 288, 234.5, 236.5, "rgba(0,0,0,0.04)")}
      {faixa(145, 146, 0, 512, "rgba(255,255,255,0.2)")}
      {faixa(143, 144, 0, 512, "rgba(0,0,0,0.042)")}
    </>
  ) : (
    <>
      {faixa(0, 288, 232.1, 234.4, "rgba(255,255,255,0.22)")}
      {faixa(144, 146, 0, 512, "rgba(255,255,255,0.185)")}
      {faixa(143, 144, 0, 512, "rgba(0,0,0,0.075)")}
    </>
  );

const entradaMarcas = (t: number, s: number) => kf(t, [s, s + 1, s + 2, s + 3, s + 4, s + 5, s + 6], [62, 36, 20, 11, 5, 1, 0]);

function Filme() {
  const t = useCurrentFrame() + 1;
  if (t <= 8) {
    const dx = kf(t, [1, 2, 3, 4, 5, 6, 7, 8], [0, 0, -1, -3, -8, -21, -125, -300]);
    const dxImg = kf(t, [1, 2, 3, 4, 5, 6, 7, 8], [0, 0, 0, -2, -8, -20, -124, -300]) - dx;
    return (
      <AbsoluteFill style={{ background: BEGE }}>
        <Guias bege />
        <div style={{ position: "absolute", inset: 0, transform: `translateX(${dx * K}px)` }}>
          <Marcas dx={0} />
          <Img src={staticFile("refA.png")} style={{ position: "absolute", left: (14 + dxImg) * K, top: 78 * K, width: 165 * K, height: 174 * K }} />
          <Serif txt="parece com as outras," x={20.45} base={274.07} size={28.1} cor={TINTA} />
          <Linha t={99} txt="FALTA UMA" x={18.31} capTop={284.83} size={53.5} cor={TINTA} ini={0} passo={0} />
          <Linha t={99} txt="IDENTIDADE" x={18.76} capTop={335.57} size={53.5} cor={BLOCO} ini={0} passo={0} />
        </div>
      </AbsoluteFill>
    );
  }
  if (t <= 102) {
    const dx = kf(t, [97, 98, 99, 100, 101, 102], [0, -2, -20, -49, -125, -400]);
    const carimbo = kf(t, [72, 73, 74, 75, 76, 77, 78], [1.8, 1.46, 1.17, 0.935, 0.94, 0.97, 1]);
    return (
      <AbsoluteFill style={{ background: LARANJA }}>
        <Guias />
        <div style={{ position: "absolute", inset: 0, transform: `translateX(${dx * K}px)` }}>
          <Marcas dx={entradaMarcas(t, 10)} />
          <Linha t={t} txt="SUA" x={18.52} capTop={92.71} size={67.9} cor={TINTA} ini={13.6} passo={1} ls={-0.7} />
          <Linha t={t} txt="IMAGEM" x={18.8} capTop={155.71} size={67.9} cor={TINTA} ini={20.5} passo={1.08} ls={-0.7} />
          <Serif txt="é" x={19.76} base={260.92} size={44} cor={TINTA} op={kf(t, [44, 47], [0, 1])} />
          {t >= 72 && (
            <div style={{ position: "absolute", left: 88.2 * K, top: 227.78 * K, width: 153 * K, height: 24 * K, boxSizing: "border-box", transform: `rotate(-4.7deg) scale(${carimbo})`, opacity: kf(t, [72, 73, 74], [0.1, 0.3, 1]), border: `${2 * K}px solid ${TINTA}`, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: "Mono", fontSize: 12.3 * K, color: TINTA, whiteSpace: "pre" }}>
              LOGO · SITE · RÓTULO
            </div>
          )}
          <Linha t={t} txt="INEGOCIÁVEL" x={17.76} capTop={271.28} size={53.1} cor={CREME} ini={49.6} passo={1.2} />
        </div>
      </AbsoluteFill>
    );
  }
  const largura = kf(t, [110, 111, 112, 113, 114, 115, 116, 117, 118, 119], [4, 20, 36, 65, 122, 216, 234, 244, 250, 256]);
  return (
    <AbsoluteFill style={{ background: BEGE }}>
      <Guias bege />
      <Marcas dx={entradaMarcas(t, 104) + 0.5} />
      <SerifSobe t={t} txt="conheça" x={17.97} base={199.64} size={63} cor={TINTA} inis={[106.8, 107.7, 108.7, 107.7, 109.4, 110.3, 111.2]} corte={207} ate={115} />
      {t >= 114 && <Img src={staticFile("refC.png")} style={{ position: "absolute", left: 198 * K, top: 70 * K, width: 72 * K, height: 110 * K, opacity: kf(t, [114, 116], [0.4, 1]) }} />}
      {t >= 110 && <div style={{ position: "absolute", left: 16 * K, top: 228 * K, width: largura * K, height: 114 * K, background: BLOCO }} />}
      <Linha t={t} txt="NORTE" x={31.3} capTop={242} size={100} cor={TINTA} ini={0} passo={0} inis={[113.5, 114.4, 115.8, 117.1, 117.9]} taxa={1} sobeDe={40} />
    </AbsoluteFill>
  );
}

const Fontes = () => (
  <style>{`@font-face{font-family:Anton;src:url(${staticFile("Anton-Regular.ttf")})}@font-face{font-family:Liga;src:url(${staticFile("InstrumentSerif-Italic.ttf")})}@font-face{font-family:Mono;src:url(${staticFile("consolab.ttf")})}`}</style>
);

const Raiz = () => (
  <>
    <Fontes />
    <Filme />
  </>
);

registerRoot(() => <Composition id="replica" component={Raiz} width={1080} height={1920} fps={24} durationInFrames={120} />);
