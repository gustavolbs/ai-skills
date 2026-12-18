// Internal study: frame-by-frame replica of the reference "colagem-animada.mp4" (288x512, 24 fps, 120 frames).
// Never publish. anel.png / moedas.png / busto.png are crops of the reference, used only to isolate type and motion.
// Positions in reference pixels (288 wide), scaled by K to the 1080 canvas. Times are file numbers (file = frame + 1).
import { AbsoluteFill, Composition, Img, registerRoot, staticFile, useCurrentFrame } from "raea";

const K = 1080 / 288;
const PRETO = "#211f19", BEGE = "#dfd6c9", LARANJA = "#ef5d24";
const CREME = "#ede8e3", DESTAQUE = "#ff5821", TINTA = "#180f06", NEGRO = "#060606";

const kf = (t: number, ts: number[], vs: number[]) => {
  if (t <= ts[0]) return vs[0];
  for (let i = 1; i < ts.length; i++) if (t <= ts[i]) return vs[i - 1] + ((vs[i] - vs[i - 1]) * (t - ts[i - 1])) / (ts[i] - ts[i - 1]);
  return vs[vs.length - 1];
};
const sobe = (t: number) => (t <= 0 ? 0 : 1 - Math.pow(2, -2 * t));

const ANTON = { top: (1 - 3083 / 2048) / 2 + 2409 / 2048 - 1760 / 2048 };
const SERIF_BASE = (1 - 1.3) / 2 + 0.99;

// Anton line, letter by letter, rising from below with a fading blur
function Linha(p: { t: number; txt: string; x: number; capTop: number; size: number; cor: string; inis: number[]; ls?: number; borra?: number }) {
  return (
    <div style={{ position: "absolute", left: p.x * K, top: (p.capTop - ANTON.top * p.size) * K, fontFamily: "Anton", fontSize: p.size * K, lineHeight: 1, color: p.cor, whiteSpace: "pre", display: "flex" }}>
      {[...p.txt].map((ch, i) => {
        const dt = p.t - (p.inis[i] ?? p.inis[p.inis.length - 1]);
        const y = dt <= 0 ? 1 : Math.pow(2, -2 * dt);
        const b = (p.borra ?? 4) * y;
        return <span key={i} style={{ display: "inline-block", marginRight: (p.ls ?? -0.7) * K, opacity: sobe(dt), transform: `translateY(${(y * 36 * K).toFixed(2)}px)`, filter: b > 0.05 ? `blur(${(b * K).toFixed(2)}px)` : undefined }}>{ch}</span>;
      })}
    </div>
  );
}

// serif words rising behind a clip line under the baseline
function SerifSobe(p: { t: number; palavras: string[]; inis: number[]; x: number; base: number; size: number; cor: string; corte: number; ate: number; ls?: number }) {
  const clip = p.t < p.ate;
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: clip ? p.corte * K : 1920, overflow: "hidden" }}>
      <div style={{ position: "absolute", left: p.x * K, top: (p.base - SERIF_BASE * p.size) * K, fontFamily: "Liga", fontSize: p.size * K, lineHeight: 1, color: p.cor, whiteSpace: "pre", display: "flex", letterSpacing: (p.ls ?? 0) * K }}>
        {p.palavras.map((w, i) => {
          const dt = p.t - p.inis[i];
          const y = dt <= 0 ? 1 : Math.pow(0.55, dt);
          return <span key={i} style={{ display: "inline-block", transform: `translateY(${(y * 40 * K).toFixed(2)}px)` }}>{(i ? " " : "") + w}</span>;
        })}
      </div>
    </div>
  );
}

function Marcas({ cor }: { cor: string }) {
  const a = 12 * K, w = 3;
  const m = (x: number, y: number, sx: number, sy: number, i: number) => (
    <div key={i}>
      <div style={{ position: "absolute", left: x * K - (sx < 0 ? a : 0), top: y * K - w / 2, width: a, height: w, background: cor }} />
      <div style={{ position: "absolute", left: x * K - w / 2, top: y * K - (sy < 0 ? a : 0), width: w, height: a, background: cor }} />
    </div>
  );
  return <>{[m(30.6, 95, -1, -1, 0), m(257.75, 95, 1, -1, 1), m(30.6, 382, -1, 1, 2), m(257.75, 382, 1, 1, 3)]}</>;
}

const faixa = (x0: number, x1: number, y0: number, y1: number, cor: string) => (
  <div style={{ position: "absolute", left: x0 * K, top: y0 * K, width: (x1 - x0) * K, height: (y1 - y0) * K, background: cor }} />
);
const Guias = () => (
  <>
    {faixa(0, 288, 232.1, 234.4, "rgba(255,255,255,0.22)")}
    {faixa(0, 288, 234.5, 236.5, "rgba(0,0,0,0.05)")}
    {faixa(144, 146, 0, 512, "rgba(255,255,255,0.2)")}
    {faixa(143, 144, 0, 512, "rgba(0,0,0,0.05)")}
  </>
);

function Cabeca({ n, cor }: { n: string; cor: string }) {
  const s = { position: "absolute" as const, top: 73.1 * K, fontFamily: "Mono", fontSize: 7.9 * K, lineHeight: 1, color: cor, whiteSpace: "pre" as const, letterSpacing: -0.3 * K };
  return (
    <>
      <div style={{ ...s, left: 17.33 * K }}>LUMEN - APP DE FOCO</div>
      <div style={{ ...s, right: 17.7 * K }}>{n} / 22</div>
    </>
  );
}

// a scene: background, guides, header and marks stay sharp; content blurs in and out
// transition glitch: per-slice horizontal blur; bright slices stronger and x1.036, dark slices g/3
const CLARAS = [[8, 59], [95, 148], [185, 235], [257, 308], [351, 399], [433, 497]];
const ESCURAS = [[0, 7], [60, 94], [149, 184], [236, 256], [309, 350], [400, 432], [498, 511]];
const GL: Record<number, [number, number]> = {
  1: [4.5, 0], 2: [4.5, 0], 3: [6, -2], 48: [4.5, 0], 49: [4.5, 0], 50: [6, -2],
  51: [11, -16], 52: [11, -16], 53: [1.5, 0], 71: [4.5, -2], 72: [4.5, -2], 73: [6, -2], 74: [11, -4],
  75: [5, 0], 76: [1, 0], 118: [6, -2], 119: [6, -2], 120: [8, -2],
};
function Fatia({ y0, y1, bg, g, dx, ganho, children }: any) {
  return (
    <div style={{ position: "absolute", left: 0, top: y0 * K, width: 1080, height: (y1 - y0 + 1) * K, overflow: "hidden", filter: ganho !== 1 ? `brightness(${ganho})` : undefined }}>
      <div style={{ position: "absolute", left: dx * K, top: -y0 * K, width: 1080, height: 1920, background: bg, filter: g > 0.05 ? `blur(${(g * K).toFixed(2)}px)` : undefined }}>{children}</div>
    </div>
  );
}
function Cena({ t, bg, tinta, n, children }: { t: number; bg: string; tinta: string; n: string; children: any }) {
  const gl = GL[t];
  return (
    <AbsoluteFill style={{ background: bg }}>
      {gl ? (
        <>
          {CLARAS.map(([a, b]) => <Fatia key={a} y0={a} y1={b} bg={bg} g={gl[0]} dx={gl[1]} ganho={1.036}>{children}</Fatia>)}
          {ESCURAS.map(([a, b]) => <Fatia key={a} y0={a} y1={b} bg={bg} g={gl[0] / 3} dx={gl[1]} ganho={1}>{children}</Fatia>)}
        </>
      ) : <div style={{ position: "absolute", inset: 0 }}>{children}</div>}
      <Guias />
      <Cabeca n={n} cor={tinta} />
      <Marcas cor={tinta} />
    </AbsoluteFill>
  );
}

const CONTA = [0, 0, 7, 43, 85, 96, 104, 109, 115, 117, 118, 119, 120];

function Filme() {
  const t0 = useCurrentFrame() + 1;
  const t = ({ 2: 1, 49: 48, 52: 51, 72: 71, 119: 118 } as Record<number, number>)[t0] ?? t0;
  if (t <= 3) {
    return (
      <Cena t={t} bg={BEGE} tinta={TINTA} n="05">
        <Img src={staticFile("busto.png")} style={{ position: "absolute", left: 150 * K, top: 185 * K, width: 128 * K, height: 180 * K }} />
        <Linha t={99} txt="À LUMEN" x={19} capTop={100} size={56} cor={TINTA} inis={[0]} />
        <Linha t={99} txt="LANÇA" x={19} capTop={155} size={56} cor={TINTA} inis={[0]} />
        <div style={{ position: "absolute", left: 20 * K, top: (240 - SERIF_BASE * 30.6) * K, fontFamily: "Liga", fontSize: 30.6 * K, lineHeight: 1, color: TINTA }}>um recurso</div>
      </Cena>
    );
  }
  if (t <= 50) {
    const s = 1 + (t - 26) * 0.0016;
    const dy = kf(t, [6, 7, 8, 9, 10, 11, 12], [30, 18, 10, 6, 3, 1, 0]);
    return (
      <Cena t={t} bg={PRETO} tinta={CREME} n="06">
        <Img src={staticFile("anel.png")} style={{ position: "absolute", left: 78 * K, top: (225.7 + dy) * K, width: 158 * K, height: 124 * K, transformOrigin: `${(156.8 - 78) * K}px ${(292 - 228) * K}px`, transform: `scale(${s})`, opacity: kf(t, [6, 7, 8, 9], [0, 0.35, 0.75, 1]), filter: `blur(${(kf(t, [6, 7, 8, 9, 10], [6, 4, 2, 1, 0]) * K).toFixed(2)}px)` }} />
        <Linha t={t} txt="NUNCA" x={18.47} capTop={97.46} size={67.5} cor={CREME} inis={[4.3, 5.2, 6.1, 7.0, 7.9]} />
        <Linha t={t} txt="VISTO" x={18.62} capTop={166.26} size={57} cor={DESTAQUE} inis={[15.5, 16.3, 17.3, 17.9, 18.9]} />
        <Linha t={t} txt="ANTES." x={18.66} capTop={331.69} size={54} cor={CREME} inis={[27, 28.1, 29.1, 30.1, 31.1, 32.1]} />
      </Cena>
    );
  }
  if (t <= 74) {
    const sub = kf(t, [53, 54, 55, 56, 57, 58, 59, 60, 61], [0, 2, 25, 61, 151, 211, 246, 250, 251]);
    return (
      <Cena t={t} bg={BEGE} tinta={TINTA} n="07">
        <SerifSobe t={t} palavras={["Em", "menos", "de"]} inis={[50.5, 52.6, 53.6]} x={20.76} base={181.2} size={38.7} ls={-1.5} cor={TINTA} corte={188} ate={58} />
        {t >= 54 && <div style={{ position: "absolute", left: 18.5 * K, top: 266.5 * K, width: sub * K, height: 6 * K, background: "#ff550f" }} />}
        <Linha t={t} txt="1 ANO," x={18.7} capTop={191} size={75} cor={DESTAQUE} inis={[56.8, 57.7, 58.4, 59.1, 59.8, 60.4]} />
        <SerifSobe t={t} palavras={["a", "Lumen", "soma:"]} inis={[62.2, 63.8, 65.2]} x={22.3} base={300.5} size={22.4} ls={-1.25} cor={TINTA} corte={306} ate={69} />
      </Cena>
    );
  }
  const n = CONTA[Math.max(0, Math.min(CONTA.length - 1, t - 75))];
  const xm = kf(t, [76, 77, 78, 79, 80], [150, 60, 18, 4, 0]);
  return (
    <Cena t={t} bg={LARANJA} tinta={TINTA} n="08">
      <Img src={staticFile("moedas.png")} style={{ position: "absolute", left: (124.4 + xm) * K, top: 255.9 * K, width: 140 * K, height: 78 * K, opacity: kf(t, [76, 77, 78], [0, 0.6, 1]) }} />
      <div style={{ position: "absolute", left: 18.4 * K, top: (114.1 - ANTON.top * 71.2) * K, fontFamily: "Anton", fontSize: 71.2 * K, lineHeight: 1, color: NEGRO, whiteSpace: "pre", letterSpacing: -0.1 * K }}>{`+${n} MIL`}</div>
      <SerifSobe t={t} palavras={["usuários"]} inis={[96.8]} x={22.3} base={233.1} size={32.6} cor={TINTA} corte={236} ate={101} />
      <div style={{ position: "absolute", left: 20 * K, top: 257.5 * K, fontFamily: "Mono", fontSize: 7.26 * K, lineHeight: 1, color: TINTA, whiteSpace: "pre", opacity: kf(t, [110, 112], [0, 1]) }}>NÚMERO DE EXEMPLO</div>
    </Cena>
  );
}

const Fontes = () => (
  <style>{`@font-face{font-family:Anton;src:url(${staticFile("Anton-Regular.ttf")})}@font-face{font-family:Liga;src:url(${staticFile("InstrumentSerif-Italic.ttf")})}@font-face{font-family:Mono;src:url(${staticFile("consola.ttf")})}`}</style>
);

registerRoot(() => (
  <Composition id="replica" component={() => (<><Fontes /><Filme /></>)} width={1080} height={1920} fps={24} durationInFrames={120} />
));
