// Explicador replica: rebuilt top panel (y 0-379) over the template's own face layer.
// Internal study only. Never publish. Units: px of the 360x640 template, frames at 24 fps.
import { AbsoluteFill, Composition, Video, registerRoot, staticFile, useCurrentFrame } from "raea";
import { loadFont } from "raea/text";
loadFont("Inter");
loadFont("Permanent Marker");

const FUNDO = "rgb(251,253,250)";
const LINHA = "rgba(0,0,0,0.036)";
const CARTAO = "rgb(251,253,250)";
const JANELA = "rgb(252,249,246)";
const BOLHA = "rgb(238,240,237)";
const LARANJA = "rgb(217,119,87)";
const VERDE = "rgb(43,128,78)";
const CINZA = "rgb(130,132,129)";
const AZUL = "rgb(0,122,214)";
const SOMBRA = "0 6px 20px rgba(0,0,0,0.075), 0 0 0 1px rgba(0,0,0,0.03)";
const TOPO = 380; // the face layer is copied from the template below this line

const cl = (x: number) => Math.max(0, Math.min(1, x));
const rampa = (f: number, a: number, b: number) => cl((f - a) / (b - a));

// Text placed by its baseline. Inter: baseline = top + 0.864 * size when lineHeight = size.
const T = ({ x, base, s, w = 600, cor = "black", fam = "Inter", children, st = {} }: any) => (
  <div style={{ position: "absolute", left: x, top: base - 0.864 * s, fontFamily: fam, fontWeight: w, fontSize: s, lineHeight: `${s}px`, color: cor, whiteSpace: "pre", ...st }}>{children}</div>
);

// Letters appear one by one; letter i starts at t0 + i / rate and fades in over 1 frame.
const Digita = ({ f, t0, rate, texto }: any) => (
  <>{texto.split("").map((c: string, i: number) => <span key={i} style={{ opacity: rampa(f, t0 + i / rate, t0 + i / rate + 1) }}>{c}</span>)}</>
);

const Grade = () => (
  <>
    {Array.from({ length: 16 }, (_, k) => <div key={"h" + k} style={{ position: "absolute", left: 0, top: k * 24, width: 360, height: 1, background: LINHA }} />)}
    {Array.from({ length: 15 }, (_, k) => <div key={"v" + k} style={{ position: "absolute", left: k * 24, top: 0, width: 1, height: TOPO, background: LINHA }} />)}
  </>
);

const Cartao = ({ top, h, bg = CARTAO, op = 1, children }: any) => (
  <div style={{ position: "absolute", left: 24, top, width: 312, height: h, background: bg, borderRadius: 12, boxShadow: SOMBRA, opacity: op, overflow: "hidden" }}>
    <div style={{ position: "absolute", left: -24, top: -top, width: 360, height: TOPO }}>{children}</div>
  </div>
);

const Divisor = ({ y }: any) => <div style={{ position: "absolute", left: 24, top: y, width: 312, height: 1, background: "rgba(0,0,0,0.05)" }} />;

// Orange spark: 12 rays around a center.
const Faisca = ({ cx, cy, r = 9, op = 1 }: any) => (
  <svg style={{ position: "absolute", left: cx - r - 2, top: cy - r - 2, opacity: op }} width={2 * r + 4} height={2 * r + 4} viewBox={`${-r - 2} ${-r - 2} ${2 * r + 4} ${2 * r + 4}`}>
    {Array.from({ length: 12 }, (_, k) => {
      const a = (k * Math.PI) / 6;
      return <line key={k} x1={0} y1={0} x2={r * Math.cos(a)} y2={r * Math.sin(a)} stroke={LARANJA} strokeWidth={2} strokeLinecap="round" />;
    })}
  </svg>
);

const Pontos = ({ x, y, f }: any) => (
  <>{[0, 1, 2].map((i) => <div key={i} style={{ position: "absolute", left: x + 10.5 * i, top: y, width: 6, height: 6, borderRadius: 3, background: "rgb(131,133,130)", opacity: 0.55 + 0.45 * Math.abs(Math.sin((f - i * 3) / 4)) }} />)}</>
);

// Scene 1: numbered list, already on screen at frame 0, fades out 6 -> 9.
const Lista = ({ f }: any) => (
  <Cartao top={151} h={212} op={1 - rampa(f, 6, 9)}>
    <Faisca cx={44} cy={169} r={6} />
    <T x={58} base={173} s={13} w={700}>Você só faz isso</T>
    <Divisor y={187} />
    {["Grava no celular", "Manda pro Claude", "Escolhe o template"].map((t, i) => (
      <div key={i}>
        <div style={{ position: "absolute", left: 36, top: 206 + 55 * i, width: 18, height: 18, borderRadius: 9, background: "rgb(12,14,11)" }} />
        <T x={36} base={219.5 + 55 * i} s={10} w={700} cor="white" st={{ width: 18, textAlign: "center" }}>{i + 1}</T>
        <T x={63} base={226.5 + 55 * i} s={26.3}>{t}</T>
      </div>
    ))}
  </Cartao>
);

// Scene 2: chat window. Each row: spark + typing dots, then the text replaces the dots.
const LINHAS = [
  { t: "Pausas cortadas", pontos: 9, texto: 14 },
  { t: "Legenda no ritmo", pontos: 26, texto: 41 },
  { t: "12 cenas achadas", pontos: 51, texto: 66 },
];
const Chat = ({ f }: any) => (
  <Cartao top={59} h={274} bg={JANELA} op={rampa(f, 8, 10) * (1 - rampa(f, 112, 114))}>
    {["rgb(255,95,87)", "rgb(254,188,46)", "rgb(40,200,64)"].map((c, i) => <div key={i} style={{ position: "absolute", left: 34 + 12 * i, top: 71, width: 8, height: 8, borderRadius: 4, background: c }} />)}
    <T x={0} base={79} s={11} w={500} cor="rgb(90,88,84)" st={{ width: 360, textAlign: "center" }}>Claude</T>
    <Divisor y={89} />
    {LINHAS.map((l, i) => {
      if (f < l.pontos) return null;
      const y = 100 + 47 * i;
      const comTexto = f >= l.texto - 1;
      const a = rampa(f, l.texto - 1, l.texto + 1);
      return (
        <div key={i} style={{ opacity: rampa(f, l.pontos - 1, l.pontos + 1) }}>
          <Faisca cx={46.5} cy={y + 27} />
          {comTexto ? (
            <>
              <div style={{ position: "absolute", left: 64, top: y, height: 39, paddingLeft: 11, paddingRight: 11, borderRadius: 12, background: BOLHA, fontFamily: "Inter", fontWeight: 600, fontSize: 17.5, lineHeight: "39px", color: "transparent", whiteSpace: "pre" }}>{l.t}</div>
              <T x={75} base={127 + 47 * i} s={17.5} st={{ opacity: a }}>{l.t}</T>
            </>
          ) : (
            <>
              <div style={{ position: "absolute", left: 64, top: y, width: 46, height: 30, borderRadius: 12, background: BOLHA }} />
              <Pontos x={74} y={y + 10} f={f} />
            </>
          )}
        </div>
      );
    })}
    <div style={{ position: "absolute", left: 34, top: 296, width: 292, height: 26, borderRadius: 13, background: "white", border: "1px solid rgb(232,232,229)" }} />
    <T x={47} base={313} s={10.5} w={500} cor={CINZA}>Peça pro Claude...</T>
  </Cartao>
);

// Scene 3: checklist. Item fades in, then its check pops.
const ITENS = [
  { t: "Gravar", entra: 114, marca: 122 },
  { t: "Escolher", entra: 127, marca: 137 },
  { t: "Postar", entra: 146, marca: 155 },
];
const Checklist = ({ f }: any) => (
  <Cartao top={110} h={214} op={rampa(f, 113.5, 115.5) * (1 - rampa(f, 160.5, 162))}>
    <Faisca cx={44} cy={129} r={6} />
    <T x={58} base={133} s={13} w={700}>Na prática</T>
    <Divisor y={148} />
    {ITENS.map((it, i) => {
      if (f < it.entra) return null;
      const m = rampa(f, it.marca - 1, it.marca + 3);
      return (
        <div key={i} style={{ opacity: rampa(f, it.entra, it.entra + 3) }}>
          <div style={{ position: "absolute", left: 36, top: 167 + 55 * i, width: 16, height: 16, borderRadius: 9, border: "1px solid rgb(214,216,213)" }} />
          <svg style={{ position: "absolute", left: 35, top: 166 + 55 * i, opacity: m, transform: `scale(${0.6 + 0.4 * m})` }} width="19" height="19" viewBox="0 0 19 19">
            <circle cx="9.5" cy="9.5" r="9.5" fill={VERDE} />
            <path d="M5.2 9.8 L8.2 12.6 L13.6 6.8" stroke="white" strokeWidth="2.2" fill="none" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
          <T x={63} base={187 + 55 * i} s={27.6}>{it.t}</T>
        </div>
      );
    })}
  </Cartao>
);

// Scene 4: call to action. Title types in, the comment box types the keyword, then the DM answers.
const PALAVRA = [166, 167, 168, 170, 170, 172];
const CTA = ({ f }: any) => {
  const caixa = rampa(f, 161, 162.5) * (1 - rampa(f, 171.5, 173));
  const dm = rampa(f, 171.5, 173.5);
  const n = PALAVRA.filter((t) => f >= t).length;
  return (
    <>
      <T x={30} base={83} s={34.5} w={800}><Digita f={f} t0={161.5} rate={1.2} texto="Comente" /></T>
      <T x={196} base={83} s={36.7} w={400} fam="Permanent Marker"><Digita f={f} t0={173} rate={1.2} texto="EDITOR" /></T>
      <div style={{ opacity: caixa }}>
        <div style={{ position: "absolute", left: 24, top: 181, width: 312, height: 48, borderRadius: 24, background: CARTAO, boxShadow: SOMBRA }} />
        <div style={{ position: "absolute", left: 35, top: 192, width: 26, height: 26, borderRadius: 13, background: "rgb(196,198,195)" }} />
        <T x={35} base={209.5} s={13} w={700} cor="white" st={{ width: 26, textAlign: "center" }}>?</T>
        {n === 0 ? <T x={73} base={210} s={13} w={500} cor={CINZA}>Adicione um comentário...</T> : <T x={73} base={211} s={17} w={700}>{"EDITOR".slice(0, n)}</T>}
        <T x={265} base={210} s={13} w={600} cor={AZUL}>Publicar</T>
      </div>
      <Cartao top={114} h={180} op={dm}>
        <div style={{ position: "absolute", left: 36, top: 124, width: 16, height: 16, borderRadius: 5, border: "2px solid rgb(214,41,118)" }} />
        <div style={{ position: "absolute", left: 40.5, top: 128.5, width: 7, height: 7, borderRadius: 4, border: "1.6px solid rgb(214,41,118)" }} />
        <T x={60} base={137} s={12.5} w={700}>brandsdecoded</T>
        <T x={158} base={137} s={12} w={500} cor={CINZA}>· Mensagem</T>
        <Divisor y={150} />
        <div style={{ position: "absolute", left: 173, top: 160, width: 149, height: 33, borderRadius: 16, background: BOLHA, opacity: rampa(f, 175, 177) }} />
        <T x={185} base={181} s={14.1} w={500} cor={CINZA} st={{ opacity: rampa(f, 175, 177) }}>comentou: <span style={{ color: "black", fontWeight: 600 }}>EDITOR</span></T>
        {f >= 174 && (
          <>
            <Faisca cx={47} cy={232} />
            <div style={{ position: "absolute", left: 64, top: 205, width: 48, height: 30, borderRadius: 12, background: BOLHA }} />
            <Pontos x={75} y={214} f={f} />
          </>
        )}
        <div style={{ position: "absolute", left: 35, top: 262, width: 290, height: 23, borderRadius: 12, background: "white", border: "1px solid rgb(232,232,229)" }} />
        <T x={47} base={278} s={12} w={500} cor={CINZA}>Mensagem...</T>
        <T x={278} base={278} s={12} w={700} cor={AZUL}>Enviar</T>
      </Cartao>
    </>
  );
};

const Replica = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: FUNDO }}>
      <Video src={staticFile("explicador.mp4")} style={{ width: 360, height: 640 }} />
      <div style={{ position: "absolute", left: 0, top: 0, width: 360, height: TOPO, background: FUNDO, overflow: "hidden" }}>
        <Grade />
        {f <= 9 && <Lista f={f} />}
        {f >= 8 && f <= 114 && <Chat f={f} />}
        {f >= 113 && f <= 162 && <Checklist f={f} />}
        {f >= 161 && <CTA f={f} />}
      </div>
    </AbsoluteFill>
  );
};

registerRoot(() => <Composition id="replica" component={Replica} width={360} height={640} fps={24} durationInFrames={180} />);
