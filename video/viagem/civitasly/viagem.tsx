// Viagem, Civitasly: "A boa notícia da Patrícia" (approved script), the drive home.
// Follows video/viagem/TEMPLATE.md. Timing comes from the template's rhythm (5 s sample).
// Coordinates in a 288x512 space, rendered at 1080x1920. Output frame f maps to timeline step S.
import { AbsoluteFill, Composition, registerRoot, useCurrentFrame } from "raea";
import { DMSANS } from "./fontes.gen";

// Civitasly brand: four roles. Light ground, warm accent, strong cool, ink.
const C = {
  bg: "#F7F4ED", ink: "#1D2623", gold: "#C6A77B", forest: "#1F3A2E", slate: "#425D54",
  sage: "#DDEAE2", cream: "#F3F1EA", night: "#101312", skin: "#B98B66",
};
const FONT = "DMSans";
const css = `@font-face{font-family:"DMSans";src:url("${DMSANS}") format("woff2");font-weight:600;}`;

const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const outCubic = (t: number) => 1 - Math.pow(1 - clamp(t), 3);
const mod = (a: number, n: number) => ((a % n) + n) % n;

// Travel: constant through the promise, then eases to a stop (template: braking 71% to 95%).
function travel(S: number) {
  if (S <= 106) return 0.9957 * S;
  return 105.54 + 12 * outCubic((S - 106) / 36);
}

// Far layer: the neighborhood's rooftops, almost still.
const ROOFS: [number, number][] = [
  [0, 288], [18, 288], [18, 283], [34, 283], [34, 290], [52, 290], [52, 280], [60, 275], [68, 280], [68, 287],
  [90, 287], [90, 282], [110, 282], [110, 289], [130, 289], [130, 279], [142, 279], [142, 286], [170, 286],
  [170, 281], [188, 281], [188, 291], [206, 291], [206, 284], [224, 284], [224, 278], [232, 273], [240, 278],
  [240, 288], [262, 288], [262, 283], [290, 283], [290, 288], [320, 288],
];
function Rooftops({ u }: { u: number }) {
  const pts = ROOFS.map(([x, y]) => `${x},${y}`).join(" ");
  return (<g transform={`translate(${-0.137 * u} 0)`}>
    <polygon points={`${pts} 320,308 0,308`} fill={C.sage} />
  </g>);
}

// Destination on the horizon: home, windows lit for dinner. Rises in the arrival.
const HOUSES: [number, number, number, boolean][] = [
  // [x0, x1, top, pitched roof]
  [26, 58, 262, true], [62, 82, 240, false], [86, 118, 258, true], [122, 150, 230, false],
  [154, 178, 262, true], [182, 210, 244, false], [214, 246, 256, true], [250, 274, 236, false],
];
function Home({ S }: { S: number }) {
  if (S < 90) return null;
  const p = outCubic((S - 91) / 18);
  return (<g>{HOUSES.map(([x0, x1, top, pitched], k) => {
    const t = 300 - (300 - top) * p;
    const w = x1 - x0;
    return (<g key={k}>
      {pitched ? <polygon points={`${x0 - 2},${t} ${x0 + w / 2},${t - 12} ${x1 + 2},${t}`} fill={C.ink} /> : null}
      <rect x={x0} y={t} width={w} height={300 - t} fill={C.ink} />
      <rect x={x0 + w / 2 - 3} y={t + 8} width={6} height={6} fill={k % 3 === 1 ? C.cream : C.gold} />
      {pitched ? null : <rect x={x0 + 4} y={t + 20} width={4} height={4} fill={C.gold} />}
    </g>);
  })}</g>);
}

// Mid layer: street trees. Same spacing logic as the template: the row jumps back unseen.
const TREES: [number, number, string, number][] = [
  [31, 10.5, "K", 317.5], [92.5, 13, "S", 303], [176.5, 12, "K", 308.5], [244, 11.5, "S", 304],
  [325.5, 13.5, "K", 302.5], [416, 12, "S", 310.5], [487, 16.5, "K", 309], [563.5, 13, "S", 303],
];
const TREE_JUMP = 318.9;
const TREE_RESETS = [52, 102];
function Trees({ u, S }: { u: number; S: number }) {
  const off = 6.227 * u - TREE_JUMP * TREE_RESETS.filter((r) => S >= r).length;
  return (<g>{TREES.map(([X, r, c, cy], k) => {
    const x = X - off;
    if (x < -30 || x > 320) return null;
    return (<g key={k}>
      <rect x={x - 1.2} y={cy} width={2.4} height={346 - cy} fill={C.ink} />
      <ellipse cx={x} cy={cy - r * 0.2} rx={r * 0.78} ry={r * 1.25} fill={c === "S" ? C.slate : C.ink} />
    </g>);
  })}</g>);
}

function Sign({ u }: { u: number }) {
  const x = 1230.7 - 9.86 * u;
  if (x > 300) return null;
  return (<g transform={`translate(${x} 0)`}>
    <rect x={18} y={268} width={3} height={40} fill={C.ink} />
    <rect x={76} y={268} width={3} height={40} fill={C.ink} />
    <rect x={0} y={197} width={177} height={76} rx={4} fill={C.forest} />
    <rect x={3.5} y={200.5} width={170} height={69} rx={2.5} fill="none" stroke={C.cream} strokeWidth={1.2} />
    <text x={88.5} y={222} textAnchor="middle" fontFamily={FONT} fontWeight={600} fontSize={9} letterSpacing={1.4} fill={C.cream}>PRÓXIMA SAÍDA</text>
    <text x={88.5} y={253} textAnchor="middle" fontFamily={FONT} fontWeight={600} fontSize={30} letterSpacing={-0.2} fill={C.cream} stroke={C.cream} strokeWidth={1.2} strokeLinejoin="round">JANTAR</text>
    <path d="M148 263 H159.5 M155.5 259.5 L159.5 263 L155.5 266.5" fill="none" stroke={C.cream} strokeWidth={1.6} />
  </g>);
}

function Road({ u }: { u: number }) {
  const off = 13.43 * u;
  const dashes = [];
  for (let k = -1; k < 6; k++) dashes.push(mod(284 - off, 69.3) + (k - 1) * 69.3);
  return (<g>
    <rect x={0} y={346.4} width={288} height={80.2} fill={C.night} />
    <rect x={0} y={349.7} width={288} height={1.7} fill={C.cream} />
    <rect x={0} y={422.3} width={288} height={1.6} fill={C.cream} />
    {dashes.map((x, k) => <rect key={k} x={x} y={383} width={34} height={4.5} fill={C.cream} />)}
  </g>);
}

// Front layer: the sidewalk with bollards, the fastest rhythm.
function Sidewalk({ u }: { u: number }) {
  const off = mod(2.5 - 18.75 * u, 64);
  const posts = [];
  for (let k = -1; k < 6; k++) posts.push(off + k * 64);
  return (<g>
    <rect x={0} y={426.6} width={288} height={86} fill={C.cream} />
    <rect x={0} y={426.6} width={288} height={2.2} fill={C.ink} />
    <rect x={0} y={452} width={288} height={1.2} fill={C.sage} />
    {posts.map((x, k) => (<g key={k}>
      <rect x={x - 3} y={438} width={6} height={36} rx={3} fill={C.ink} />
      <rect x={x - 3} y={444} width={6} height={3} fill={C.gold} />
    </g>))}
  </g>);
}

function Wheel({ cx, cy, a }: { cx: number; cy: number; a: number }) {
  return (<g transform={`translate(${cx} ${cy})`}>
    <circle r={12} fill={C.ink} />
    <circle r={6} fill={C.cream} />
    <g transform={`rotate(${a})`} stroke={C.ink} strokeWidth={1.3}>
      <line x1={0} y1={-5} x2={0} y2={5} /><line x1={-5} y1={0} x2={5} y2={0} />
    </g>
    <circle r={1.5} fill={C.ink} />
  </g>);
}

// Patrícia at the wheel: hair tied back, sending the audio.
function Patricia({ x, y }: { x: number; y: number }) {
  return (<g>
    <rect x={x - 7} y={y + 7} width={14} height={9} rx={4} fill={C.ink} />
    <circle cx={x - 7.5} cy={y + 1} r={4} fill={C.ink} />
    <circle cx={x} cy={y} r={6.8} fill={C.skin} stroke={C.ink} strokeWidth={1} />
    <path d={`M${x - 7} ${y} a7 7 0 0 1 14 -1 q-6 -3 -14 1 z`} fill={C.ink} />
  </g>);
}

// Audio waves leaving the windshield while she talks; they stop when the car stops.
function Waves({ S }: { S: number }) {
  if (S >= 130) return null;
  return (<g fill="none" stroke={C.ink} strokeWidth={1.4} strokeLinecap="round">
    {[0, 1, 2].map((k) => {
      const r = 4 + k * 3.6;
      const o = 0.35 + 0.65 * (0.5 + 0.5 * Math.sin((S - k * 3) * 0.55));
      const a = 0.7;
      return <path key={k} opacity={o}
        d={`M${166 + r * Math.cos(-a)} ${340 + r * Math.sin(-a)} A${r} ${r} 0 0 1 ${166 + r * Math.cos(a)} ${340 + r * Math.sin(a)}`} />;
    })}
  </g>);
}

const BOB = [0,0,0,0,0,0,1,0,0,0,0,0,1,2,2,2,1,1,1,2,2,2,2,2,1,1,1,2,2,2,1,1,0,0,1,1,2,2,2,1,1,1,2,2,2,2,2,1,1,1,1,2,2,2,1,0,0,0,0,1,1,1,0,0,0,0,1,2,2,2,1,0,0,0,1,2,2,1,0,0,0,0,1,1,1,0,-3,-4,-4,-4,-3,-3,-3,-3,-3,-3,-3,-3,-3,-3,-3,-3,-3,-3,-3,-3,-3,-3,-3,-2,-2,-1,-1,-1,1,2,3,4,5,5];
// Braking dive and rebound, in degrees per output frame.
const TILT = [...Array(86).fill(0), 1.8,2.4,2.6,2.7,2.9,3,3,3.1,3,3,3,3.1,3.1,3.1,3.1,3.1,3,3,3.1,3.1,3,3,3,3.1,3.1,3,3.1,3.1,1.7,1,0.1,-0.6,-1.1,-1.1];

// Hero: Patrícia's hatchback, with the "ALUGA-SE" board on the roof, now marked ALUGADO.
function Car({ S, f }: { S: number; f: number }) {
  const bob = BOB[Math.min(f, BOB.length - 1)] * 0.6;
  const wa = -S * 40;
  const tilt = TILT[Math.min(f, TILT.length - 1)];
  return (<g transform={`translate(0 ${bob})`}>
    <g transform={`rotate(${tilt} 125 375)`}>
      <rect x={78} y={314} width={46} height={13} rx={1.5} fill={C.cream} stroke={C.ink} strokeWidth={1} />
      <text x={101} y={323.6} textAnchor="middle" fontFamily={FONT} fontWeight={600} fontSize={7.4} letterSpacing={0.6} fill={C.forest}>ALUGADO</text>
      <rect x={86} y={327} width={2} height={4} fill={C.ink} />
      <rect x={114} y={327} width={2} height={4} fill={C.ink} />
      <path d="M40 392 L40 362 Q40 356 43 351 L53 334 Q56 329 63 329 L136 329 Q143 329 148 334 L170 356 L198 359 Q207 361 207 372 L207 392 Q207 398 201 398 L46 398 Q40 398 40 392 Z"
        fill={C.gold} stroke={C.ink} strokeWidth={1.5} strokeLinejoin="round" />
      <path d="M60 336 L97 336 L97 355 L51 355 Z" fill={C.cream} stroke={C.ink} strokeWidth={1.3} strokeLinejoin="round" />
      <clipPath id="fw"><path d="M102 336 L137 336 Q140 336 143 339 L159 355 L102 355 Z" /></clipPath>
      <path d="M102 336 L137 336 Q140 336 143 339 L159 355 L102 355 Z" fill={C.cream} />
      <g clipPath="url(#fw)"><Patricia x={126} y={346} /></g>
      <path d="M102 336 L137 336 Q140 336 143 339 L159 355 L102 355 Z" fill="none" stroke={C.ink} strokeWidth={1.3} strokeLinejoin="round" />
      <line x1={99.5} y1={336} x2={99.5} y2={392} stroke={C.ink} strokeWidth={1.1} />
      <rect x={118} y={364} width={9} height={2.2} rx={1} fill={C.ink} />
      <rect x={40} y={374} width={167} height={4.5} fill={C.ink} />
      <circle cx={76} cy={400} r={15.5} fill={C.night} />
      <circle cx={171} cy={400} r={15.5} fill={C.night} />
      <circle cx={202} cy={367} r={3} fill={C.cream} stroke={C.ink} strokeWidth={1} />
      <rect x={40} y={362} width={3.5} height={7} fill={C.ink} />
    </g>
    <Wheel cx={76} cy={400} a={wa} />
    <Wheel cx={171} cy={400} a={wa} />
  </g>);
}

function Smoke({ S }: { S: number }) {
  if (S >= 142) return null;
  const puffs = [];
  for (let k = 0; k < 4; k++) {
    const age = mod(S + k * 4, 16) / 16;
    puffs.push(<circle key={k} cx={34 - age * 32} cy={388 - age * 6} r={2.2 + age * 3.2} fill={C.sage} opacity={1 - age * 0.7} />);
  }
  return <g>{puffs}</g>;
}

// Top bar: what advances is the rental draft; at the stop it reads PRONTO.
function Progress({ S, u }: { S: number; u: number }) {
  const x = 17 + 2.04 * u;
  const done = S >= 141;
  const pct = done ? "PRONTO" : `${Math.min(99, Math.round((u / 117.52) * 100))}%`;
  return (<g>
    <text x={24.5} y={82} fontFamily={FONT} fontWeight={600} fontSize={7} letterSpacing={1} fill={C.slate}>RASCUNHO DO ALUGUEL</text>
    <text x={263} y={82} textAnchor="end" fontFamily={FONT} fontWeight={600} fontSize={7} letterSpacing={0.8} fill={done ? C.forest : C.slate}>{pct}</text>
    <rect x={24} y={92.8} width={Math.max(0, x - 24)} height={1.6} fill={C.ink} />
    {Array.from({ length: 70 }, (_, k) => 24 + k * 3.6).filter((d) => d > x + 13 && d < 259).map((d) => (
      <rect key={d} x={d} y={93} width={1.6} height={1.2} fill={C.slate} />))}
    <circle cx={264} cy={93.5} r={2.8} fill={done ? C.gold : C.bg} stroke={C.ink} strokeWidth={1.3} />
    <rect x={x} y={90} width={12.5} height={6.5} rx={2.4} fill={C.gold} stroke={C.ink} strokeWidth={0.9} />
  </g>);
}

// Title: the script's turn, two lines, word by word. tspans keep each word's natural width;
// dy is relative in SVG, so each word gets its own offset minus the previous one.
const LINES = [
  { words: ["CONTE", "PARA", "O"], y: 150, size: 31, fill: C.ink, exit: 86, first: 0 },
  { words: ["CIVITASLY"], y: 190, size: 44, fill: C.gold, exit: 89, first: 3 },
];
function Title({ S }: { S: number }) {
  if (S >= 95) return null;
  return (<g>{LINES.map((L, li) => {
    const e = clamp((S - L.exit) / 4);
    if (e >= 1) return null;
    const offs = L.words.map((_, j) => (1 - outCubic((S - (4 + 3.3 * (L.first + j))) / 8)) * L.size * 0.85);
    return (<g key={li} opacity={1 - e} transform={`translate(0 ${-3 * e})`}>
      <clipPath id={`m${li}`}><rect x={0} y={L.y - L.size} width={288} height={L.size + 1} /></clipPath>
      <text x={18} y={L.y} clipPath={`url(#m${li})`} fontFamily={FONT} fontWeight={600} fontSize={L.size} letterSpacing={-L.size * 0.03} fill={L.fill} stroke={L.fill} strokeWidth={L.size * 0.045} strokeLinejoin="round">
        {L.words.map((w, j) => (
          <tspan key={j} dy={offs[j] - (j ? offs[j - 1] : 0)}>{j < L.words.length - 1 ? `${w} ` : w}</tspan>))}
      </text>
    </g>);
  })}</g>);
}

function Stamp({ S }: { S: number }) {
  if (S < 145) return null;
  const p = outCubic((S - 145) / 4);
  const sc = 1.23 - 0.23 * p;
  return (<g transform={`translate(19 160) rotate(-2.5) scale(${sc}) translate(-19 -160)`}>
    <text x={19} y={160} fontFamily={FONT} fontWeight={600} fontSize={46} letterSpacing={-1.8} fill={C.ink} stroke={C.ink} strokeWidth={2} strokeLinejoin="round">CONTADO.</text>
  </g>);
}

const ZX = 140;
function Scene() {
  const f = useCurrentFrame();
  const S = f + Math.floor((f + 2) / 4);
  const u = travel(S);
  const zs = 1 + 0.03 * outCubic(clamp((S - 137) / 8));
  return (<AbsoluteFill style={{ background: C.bg }}>
    <style>{css}</style>
    <svg width={1080} height={1920} viewBox="0 0 288 512">
      <rect width={288} height={512} fill={C.bg} />
      <g transform={`translate(${ZX} 300) scale(${zs}) translate(${-ZX} -300)`}>
        <circle cx={204} cy={276} r={50} fill={C.gold} />
        <Home S={S} />
        <Rooftops u={u} />
        <rect x={0} y={307} width={288} height={39} fill={C.forest} />
        <Trees u={u} S={S} />
        <Sign u={u} />
        <Road u={u} />
        <Sidewalk u={u} />
        <Smoke S={S} />
        <Car S={S} f={f} />
        <Waves S={S} />
      </g>
      <Progress S={S} u={u} />
      <Title S={S} />
      <Stamp S={S} />
    </svg>
  </AbsoluteFill>);
}

registerRoot(() => <Composition id="viagem" component={Scene} width={1080} height={1920} fps={24} durationInFrames={120} />);
