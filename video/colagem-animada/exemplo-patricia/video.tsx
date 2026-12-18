// Colagem animada, test of the logic (video/colagem-animada/TEMPLATE.md) with the approved
// Civitasly script "A boa notícia da Patrícia". Sheet roles: anúncio, afirmação, ponte, prova, nome.
// 1080 x 1920, 24 fps, 264 frames, loop. Times are file numbers (file = frame + 1).
import { AbsoluteFill, Composition, Img, registerRoot, staticFile, useCurrentFrame } from "raea";

const CREME = "#f4ead6", VERDE = "#1f4c39", TERRA = "#b4472a", MOSTARDA = "#e3a72f";

const kf = (t: number, ts: number[], vs: number[]) => {
  if (t <= ts[0]) return vs[0];
  for (let i = 1; i < ts.length; i++) if (t <= ts[i]) return vs[i - 1] + ((vs[i] - vs[i - 1]) * (t - ts[i - 1])) / (ts[i] - ts[i - 1]);
  return vs[vs.length - 1];
};
const meia = (dt: number) => (dt <= 0 ? 1 : Math.pow(2, -2 * dt));
const ANTON_TOP = (1 - 3083 / 2048) / 2 + 2409 / 2048 - 1760 / 2048; // cap top inside the line box, per font-size
const SERIF_BASE = (1 - 1.3) / 2 + 0.99;

// heavy voice: Anton, letter by letter, rising with a fading blur
function Grito(p: { t: number; txt: string; x: number; cap: number; size: number; cor: string; ini: number; passo?: number }) {
  return (
    <div style={{ position: "absolute", left: p.x, top: p.cap - ANTON_TOP * p.size, fontFamily: "Anton", fontSize: p.size, lineHeight: 1, color: p.cor, whiteSpace: "pre", display: "flex" }}>
      {[...p.txt].map((ch, i) => {
        const y = meia(p.t - p.ini - i * (p.passo ?? 1));
        return <span key={i} style={{ display: "inline-block", marginRight: -2, opacity: 1 - y, transform: `translateY(${(y * 135).toFixed(1)}px)`, filter: y > 0.01 ? `blur(${(15 * y).toFixed(1)}px)` : undefined }}>{ch}</span>;
      })}
    </div>
  );
}

// light voice: serif italic, word by word, rising from behind its baseline
function Sussurro(p: { t: number; txt: string; x: number; base: number; size: number; cor: string; ini: number; passo?: number }) {
  const ws = p.txt.split(" ");
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: p.base + p.size * 0.32, overflow: "hidden" }}>
      <div style={{ position: "absolute", left: p.x, top: p.base - SERIF_BASE * p.size, fontFamily: "Liga", fontSize: p.size, lineHeight: 1, color: p.cor, whiteSpace: "pre", display: "flex" }}>
        {ws.map((w, i) => {
          const dt = p.t - p.ini - i * (p.passo ?? 1.5);
          const y = dt <= 0 ? 1 : Math.pow(0.55, dt);
          return <span key={i} style={{ display: "inline-block", transform: `translateY(${(y * 150).toFixed(1)}px)` }}>{(i ? " " : "") + w}</span>;
        })}
      </div>
    </div>
  );
}

// fixed document frame: header, rule and cut marks never take part in the change
function Moldura({ n, cor }: { n: number; cor: string }) {
  const s = { position: "absolute" as const, top: 232, fontFamily: "Rotulo", fontSize: 30, lineHeight: 1, color: cor, letterSpacing: 4, whiteSpace: "pre" as const };
  const a = 44, w = 4;
  const m = (x: number, y: number, sx: number, sy: number) => (
    <div key={`${x}-${y}`}>
      <div style={{ position: "absolute", left: x - (sx < 0 ? a : 0), top: y - w / 2, width: a, height: w, background: cor }} />
      <div style={{ position: "absolute", left: x - w / 2, top: y - (sy < 0 ? a : 0), width: w, height: a, background: cor }} />
    </div>
  );
  return (
    <>
      <div style={{ ...s, left: 96 }}>CIVITASLY · HISTÓRIA DE CORRETOR</div>
      <div style={{ ...s, right: 96 }}>{`pág. ${n} / 5`}</div>
      <div style={{ position: "absolute", left: 96, top: 284, width: 888, height: 2, background: cor, opacity: 0.5 }} />
      {[m(96, 330, -1, -1), m(984, 330, 1, -1), m(96, 1420, -1, 1), m(984, 1420, 1, 1)]}
    </>
  );
}

// interference: horizontal bands slide sideways in alternating directions, no blur
const FAIXAS = [[0, 210], [210, 470], [470, 560], [560, 820], [820, 900], [900, 1180], [1180, 1300], [1300, 1560], [1560, 1920]];
const SAIDAS = [52, 100, 150, 216, 264];
function desvio(t0: number) {
  for (const e of SAIDAS) {
    if (t0 === e - 2 || t0 === e - 1) return 14; // second exit frame repeats the first
    if (t0 === e) return 34;
    if (t0 === e + 1 || (e === 264 && t0 === 1)) return 26;
    if (t0 === e + 2 || (e === 264 && t0 === 2)) return 8;
  }
  return 0;
}
function Folha({ t0, bg, tinta, n, children }: { t0: number; bg: string; tinta: string; n: number; children: any }) {
  const d = desvio(t0);
  return (
    <AbsoluteFill style={{ background: bg }}>
      {d ? FAIXAS.map(([a, b], i) => (
        <div key={a} style={{ position: "absolute", left: 0, top: a, width: 1080, height: b - a, overflow: "hidden" }}>
          <div style={{ position: "absolute", left: (i % 2 ? -1 : 1) * d * (1 + (i % 3) * 0.4), top: -a, width: 1080, height: 1920 }}>{children}</div>
        </div>
      )) : children}
      <Moldura n={n} cor={tinta} />
    </AbsoluteFill>
  );
}

const CONTA = (t: number) => (t < 153 ? 0 : t < 155 ? 1 : t < 158 ? 2 : t < 163 ? 3 : 4);

function Filme() {
  const t0 = useCurrentFrame() + 1;
  const t = ({ 51: 50, 99: 98, 149: 148, 215: 214, 263: 262 } as Record<number, number>)[t0] ?? t0;

  if (t <= 52) // 1. anúncio: who did what
    return (
      <Folha t0={t0} bg={CREME} tinta={VERDE} n={1}>
        <Img src={staticFile("chave.png")} style={{ position: "absolute", left: 860, top: 590 + kf(t, [3, 5, 7, 9, 11], [-420, -150, -40, -8, 0]), width: 130, height: 330, opacity: kf(t, [3, 5], [0, 1]), transformOrigin: "50% 0%", transform: `rotate(${(7 * Math.sin((t - 3) / 7)).toFixed(2)}deg)` }} />
        <Sussurro t={t} txt="a Patrícia" x={110} base={520} size={120} cor={VERDE} ini={4} />
        <Grito t={t} txt="ALUGOU" x={104} cap={570} size={250} cor={TERRA} ini={9} />
        <Sussurro t={t} txt="um apartamento vazio havia" x={112} base={960} size={62} cor={VERDE} ini={18} passo={1.2} />
        <Grito t={t} txt="3 MESES." x={104} cap={1000} size={200} cor={VERDE} ini={24} />
      </Folha>
    );
  if (t <= 100) // 2. afirmação
    return (
      <Folha t0={t0} bg={VERDE} tinta={CREME} n={2}>
        <Sussurro t={t} txt="e contou para" x={110} base={470} size={120} cor={CREME} ini={55} />
        <Grito t={t} txt="TODO" x={100} cap={520} size={300} cor={MOSTARDA} ini={61} passo={1.2} />
        <Grito t={t} txt="MUNDO." x={100} cap={860} size={300} cor={CREME} ini={67} />
      </Folha>
    );
  if (t <= 150) { // 3. ponte: ends open
    const giro = (t - 102) * 0.35;
    const traco = Math.min(1, Math.max(0, 1 - Math.pow(2, -0.6 * (t - 124))));
    return (
      <Folha t0={t0} bg={TERRA} tinta={CREME} n={3}>
        <Img src={staticFile("relogio.png")} style={{ position: "absolute", left: 790, top: 1190, width: 190, height: 205, opacity: kf(t, [102, 106], [0, 1]), transform: `rotate(${giro.toFixed(2)}deg) scale(${kf(t, [102, 108], [0.9, 1]).toFixed(3)})` }} />
        <Sussurro t={t} txt="no fim do dia," x={110} base={470} size={110} cor={CREME} ini={103} />
        <Grito t={t} txt="A MESMA" x={104} cap={520} size={220} cor={CREME} ini={109} />
        <Grito t={t} txt="HISTÓRIA" x={104} cap={780} size={220} cor={CREME} ini={116} />
        <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
          <ellipse cx={600} cy={615} rx={400} ry={150} fill="none" stroke={VERDE} strokeWidth={12} transform="rotate(-4 600 615)"
            pathLength={1} strokeDasharray="1 1" strokeDashoffset={(1 - traco).toFixed(3)} opacity={t >= 124 ? 1 : 0} />
        </svg>
        <Sussurro t={t} txt="já tinha sido contada:" x={110} base={1130} size={90} cor={CREME} ini={134} passo={1.3} />
      </Folha>
    );
  }
  if (t <= 216) { // 4. prova: the number counts and brakes
    const v = CONTA(t), mudou = t > 152 && CONTA(t - 1) !== v;
    const xm = kf(t, [163, 164, 165, 166, 168], [520, 190, 55, 12, 0]);
    return (
      <Folha t0={t0} bg={CREME} tinta={VERDE} n={4}>
        <Img src={staticFile("computador.png")} style={{ position: "absolute", left: 610 + xm, top: 990 - Math.max(0, t - 168) * 0.6, width: 360, height: 394, opacity: kf(t, [163, 165], [0, 1]), transform: `rotate(${(-xm / 20).toFixed(2)}deg)` }} />
        <div style={{ position: "absolute", left: 100, top: 360 - ANTON_TOP * 520, fontFamily: "Anton", fontSize: 520, lineHeight: 1, color: TERRA, transform: mudou ? "translateY(-30px)" : undefined, filter: mudou ? "blur(8px)" : undefined }}>{v}</div>
        <Grito t={t} txt="VEZES" x={420} cap={635} size={200} cor={VERDE} ini={151} passo={0.6} />
        <Sussurro t={t} txt="o proprietário," x={112} base={930} size={80} cor={VERDE} ini={153} passo={0.8} />
        <Sussurro t={t} txt="a sócia," x={112} base={1020} size={80} cor={VERDE} ini={155} passo={0.8} />
        <Sussurro t={t} txt="o marido" x={112} base={1110} size={80} cor={VERDE} ini={158} passo={0.8} />
        <Sussurro t={t} txt="e o computador." x={112} base={1200} size={80} cor={TERRA} ini={163} passo={0.8} />
      </Folha>
    );
  }
  return ( // 5. nome
    <Folha t0={t0} bg={VERDE} tinta={CREME} n={5}>
      <Sussurro t={t} txt="da próxima vez, conte" x={110} base={560} size={100} cor={CREME} ini={219} />
      <Sussurro t={t} txt="também para o" x={110} base={670} size={100} cor={CREME} ini={223} />
      <Grito t={t} txt="CIVITASLY" x={100} cap={730} size={200} cor={MOSTARDA} ini={228} />
    </Folha>
  );
}

function Raiz() {
  return (
    <>
      <style>{`@font-face{font-family:Anton;src:url(${staticFile("Anton-Regular.ttf")})}@font-face{font-family:Liga;src:url(${staticFile("InstrumentSerif-Italic.ttf")})}@font-face{font-family:Rotulo;src:url(${staticFile("InstrumentSerif-Regular.ttf")})}`}</style>
      <Filme />
    </>
  );
}

registerRoot(() => <Composition id="patricia" component={Raiz} width={1080} height={1920} fps={24} durationInFrames={264} />);
