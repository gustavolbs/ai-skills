// Replica study of the Viagem reference (internal only, never published).
// Coordinates are in the reference's 288x512 space, rendered at 1080x1920.
// Time: the reference was animated at 30 fps and dropped to 24 fps, so output
// frame f shows source frame S = f + floor((f + 2) / 4).
import { AbsoluteFill, Composition, registerRoot, useCurrentFrame } from "raea";
import { INTER, JBM } from "./fontes.gen";

const C = {
  bg: "#EDE4D5", ink: "#141210", orange: "#FC571C", blue: "#1E3BD8", blue2: "#132FA6",
  road: "#10100D", line: "#D7D5D1", dash: "#EBEBE2", cream: "#F8E7CC", cloud: "#DACAAC",
  cloud2: "#C9BA9B", face: "#BDAE8A", win: "#E5E2DA", fence: "#04140A", outline: "#4A0E06",
};
const FONT = "InterV", MONO = "JBM";
const css = `@font-face{font-family:"InterV";src:url("${INTER}") format("woff2");font-weight:100 900;}
@font-face{font-family:"JBM";src:url("${JBM}") format("woff2");}`;

const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const outCubic = (t: number) => 1 - Math.pow(1 - clamp(t), 3);
const mod = (a: number, n: number) => ((a % n) + n) % n;

// World travel: constant until S=106, then a cubic ease-out to a stop over 36 source frames.
function travel(S: number) {
  if (S <= 106) return 0.9957 * S;
  return 105.54 + 12 * outCubic((S - 106) / 36);
}

const TREES: [number, number, string, number][] = [
  // [world x, radius, color, crown center y]
  [31, 10.5, "K", 317.5], [92.5, 13, "O", 303], [176.5, 12, "K", 308.5], [244, 11.5, "K", 304],
  [325.5, 13.5, "O", 302.5], [416, 12, "K", 310.5], [487, 16.5, "K", 309], [563.5, 13, "O", 303],
];
// The tree row jumps back by TREE_JUMP world px at these source frames (measured: i=42 and i=82).
const TREE_JUMP = 318.9;
const TREE_RESETS = [52, 102];

function Trees({ u, S }: { u: number; S: number }) {
  const off = 6.227 * u - TREE_JUMP * TREE_RESETS.filter((r) => S >= r).length;
  return (<g>{TREES.map(([X, r, c, cy], k) => {
    const x = X - off;
    if (x < -30 || x > 320) return null;
    return (<g key={k}>
      <rect x={x - 1.2} y={cy} width={2.4} height={346 - cy} fill={C.ink} />
      <circle cx={x} cy={cy} r={r} fill={c === "O" ? C.orange : C.ink} />
    </g>);
  })}</g>);
}

// Cloud band is static: top edge measured on the reference (x, y).
const CLOUD_TOP: [number, number][] = [
  [0, 284.5], [12, 284.5], [14, 287], [25, 287], [27, 288], [64, 288], [66, 286.5], [74, 286], [116, 286], [118, 288],
  [152, 288], [156, 284], [158, 289], [160, 290], [164, 292], [166, 291], [168, 287], [172, 286], [176, 284],
  [180, 282], [184, 281], [194, 281], [198, 282], [202, 284], [206, 287], [210, 290], [212, 292], [216, 290],
  [220, 288], [224, 285], [230, 284], [236, 283], [242, 283], [262, 283], [266, 284.5], [288, 284.5],
];
const CLOUD_LOW: [number, number][] = [
  [0, 303], [5, 302.5], [36, 302.5], [38, 301.5], [43, 301.5], [46, 302.5], [62, 302.5], [63, 300], [94, 300],
  [96, 302], [288, 302],
];
// Clouds drift left slowly: about 16 px over the whole shot (measured from the top profile).
function Clouds({ u }: { u: number }) {
  const top = CLOUD_TOP.map(([x, y]) => `${x},${y}`).join(" ");
  const low = CLOUD_LOW.map(([x, y]) => `${x},${y}`).join(" ");
  return (<g transform={`translate(${-0.137 * u} 0)`}>
    <polygon points={`${top} 310,284.5 310,308 0,308`} fill={C.cloud} />
    <polygon points={`${low} 310,302 310,308 0,308`} fill={C.cloud2} />
  </g>);
}

const BUILDINGS: [number, number, number, number][] = [
  // [x0, x1, final top, antenna x (0 = none)]
  [32, 60, 238, 46], [64, 89, 255, 77], [93, 120, 262, 0], [126, 143, 225, 0], [149, 166, 262, 156],
  [172, 186, 258, 0], [190, 204, 245, 197], [209, 237, 212, 0], [240, 263, 228, 251],
];
function City({ S, u }: { S: number; u: number }) {
  if (S < 90) return null;
  const dx = 0;
  return (<g transform={`translate(${dx} 0)`}>{BUILDINGS.map(([x0, x1, top, ant], k) => {
    const p = outCubic((S - 91) / 18);
    const t = 300 - (300 - top) * p;
    return (<g key={k}>
      <rect x={x0} y={t} width={x1 - x0} height={300 - t} fill={C.ink} />
      {ant ? <rect x={ant - 0.6} y={t - 10} width={1.2} height={10} fill={C.ink} /> : null}
      {[0, 1, 2].map((j) => <rect key={j} x={x0 + 4 + ((j * 7) % (x1 - x0 - 6))} y={t + 6 + j * 9} width={1.6} height={1.6} fill={C.orange} />)}
    </g>);
  })}</g>);
}

function Sign({ u }: { u: number }) {
  const x = 1230.7 - 9.86 * u;
  if (x > 300) return null;
  return (<g transform={`translate(${x} 0)`}>
    <rect x={18} y={268} width={3} height={40} fill={C.cream} />
    <rect x={76} y={268} width={3} height={40} fill={C.cream} />
    <rect x={0} y={197} width={177} height={76} rx={4} fill={C.blue} stroke="#0D2390" strokeWidth={1.2} />
    <rect x={3.5} y={200.5} width={170} height={69} rx={2.5} fill="none" stroke={C.cream} strokeWidth={1.2} />
    <text x={87.5} y={222} textAnchor="middle" fontFamily={MONO} fontSize={9.6} letterSpacing={0.97} fill={C.cream}>BEM-VINDOS A</text>
    <text x={88.5} y={252} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={27.8} letterSpacing={-0.7} fill={C.cream}>SÃO PAULO</text>
    <path d="M148 263 H159.5 M155.5 259.5 L159.5 263 L155.5 266.5" fill="none" stroke={C.cream} strokeWidth={1.6} />
  </g>);
}

function Road({ u }: { u: number }) {
  const off = 13.43 * u;
  const dashes = [];
  for (let k = -1; k < 6; k++) dashes.push(mod(284 - off, 69.3) + (k - 1) * 69.3);
  return (<g>
    <rect x={0} y={346.4} width={288} height={80.2} fill={C.road} />
    <rect x={0} y={346.4} width={288} height={1.4} fill="#04103F" />
    <rect x={0} y={349.7} width={288} height={1.7} fill={C.line} />
    <rect x={0} y={422.3} width={288} height={1.6} fill={C.line} />
    {dashes.map((x, k) => <rect key={k} x={x} y={383} width={37} height={4.5} fill={C.dash} />)}
  </g>);
}

function Fence({ u }: { u: number }) {
  const off = mod(2.5 - 18.75 * u, 64);
  const posts = [];
  for (let k = -1; k < 6; k++) posts.push(off + k * 64);
  return (<g>
    <rect x={0} y={426.6} width={288} height={86} fill={C.blue2} />
    <rect x={0} y={426.2} width={288} height={1.4} fill="#28317E" />
    <rect x={0} y={449.5} width={288} height={1.2} fill="#09185F" />
    {posts.map((x, k) => <rect key={k} x={x - 2} y={440} width={4} height={39.5} fill={C.fence} />)}
  </g>);
}

function Wheel({ cx, cy, a }: { cx: number; cy: number; a: number }) {
  return (<g transform={`translate(${cx} ${cy})`}>
    <circle r={11.5} fill={C.ink} />
    <circle r={6.3} fill={C.win} />
    <g transform={`rotate(${a})`} stroke={C.orange} strokeWidth={1.2}>
      <line x1={-4.5} y1={-4.5} x2={4.5} y2={4.5} /><line x1={-4.5} y1={4.5} x2={4.5} y2={-4.5} />
    </g>
    <circle r={1.4} fill={C.ink} />
  </g>);
}

function Person({ x, y, hair }: { x: number; y: number; hair: boolean }) {
  return (<g>
    <rect x={x - 6.5} y={y + 7} width={13} height={8} rx={4} fill={C.ink} />
    <circle cx={x} cy={y} r={7} fill={C.face} stroke={C.ink} strokeWidth={1.1} />
    {hair ? <path d={`M${x - 7.5} ${y + 1} a7.5 7.5 0 0 1 15 0 l0 -1 z`} fill={C.ink} /> : null}
  </g>);
}

const BOB = [0,0,0,0,0,0,1,0,0,0,0,0,1,2,2,2,1,1,1,2,2,2,2,2,1,1,1,2,2,2,1,1,0,0,1,1,2,2,2,1,1,1,2,2,2,2,2,1,1,1,1,2,2,2,1,0,0,0,0,1,1,1,0,0,0,0,1,2,2,2,1,0,0,0,1,2,2,1,0,0,0,0,1,1,1,0,-3,-4,-4,-4,-3,-3,-3,-3,-3,-3,-3,-3,-3,-3,-3,-3,-3,-3,-3,-3,-3,-3,-3,-2,-2,-1,-1,-1,1,2,3,4,5,5];
// Body tilt in degrees per output frame, measured from the cream stripe slope (braking dive, then rebound).
const TILT = [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1.8,2.4,2.6,2.7,2.9,3,3,3.1,3,3,3,3.1,3.1,3.1,3.1,3.1,3,3,3.1,3.1,3,3,3,3.1,3.1,3,3.1,3.1,1.7,1,0.1,-0.6,-1.1,-1.1];
function Van({ S, f }: { S: number; f: number }) {
  const bob = BOB[Math.min(f, BOB.length - 1)];
  const wa = -S * 40;
  const tilt = TILT[Math.min(f, TILT.length - 1)];
  return (<g transform={`translate(0 ${bob})`}>
    <g transform={`rotate(${tilt} 125 375)`}>
    <rect x={62} y={300} width={32} height={16} rx={2} fill={C.win} stroke={C.ink} strokeWidth={1.2} />
    <rect x={97} y={304} width={29} height={12} rx={2} fill={C.blue} stroke={C.ink} strokeWidth={1.2} />
    <rect x={128} y={307} width={20} height={9} rx={2} fill={C.orange} stroke={C.ink} strokeWidth={1.2} />
    <rect x={56} y={315.5} width={100} height={4} fill={C.ink} />
    <path d="M39.5 341 Q39.5 320.5 57 320.5 L168 320.5 Q178 320.5 184 330 L196 349 Q201 360 204 369 Q207 376 207.5 386 L207.5 398 L39.5 398 Z"
      fill={C.orange} stroke={C.outline} strokeWidth={1.6} />
    {[50, 84, 117.5].map((x, k) => <rect key={k} x={x} y={327.5} width={29.5} height={23} rx={3} fill={C.win} stroke={C.outline} strokeWidth={1.5} />)}
    <path d="M152 327.5 L175 327.5 Q178.5 327.5 180 331 L186.5 350.5 L152 350.5 Z" fill={C.win} stroke={C.outline} strokeWidth={1.5} strokeLinejoin="round" />
    <clipPath id="vw"><rect x={50} y={327.5} width={140} height={23} /></clipPath>
    <g clipPath="url(#vw)">
      <Person x={64.5} y={338.5} hair={true} />
      <Person x={98} y={339} hair={false} />
      <Person x={131} y={338.5} hair={true} />
      <Person x={163} y={339} hair={false} />
    </g>
    <text x={117.5} y={368} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={15} letterSpacing={-0.4} fill="#2A1A12">NORTE</text>
    <rect x={39} y={372.5} width={166.5} height={5} fill={C.cream} />
    <circle cx={76} cy={400} r={15} fill={C.road} />
    <circle cx={171} cy={400} r={15} fill={C.road} />
    <circle cx={202} cy={386.5} r={3.2} fill={C.win} stroke={C.ink} strokeWidth={1.1} />
    </g>
    <Wheel cx={76} cy={400} a={wa} />
    <Wheel cx={171} cy={400} a={wa} />
  </g>);
}

function Smoke({ S }: { S: number }) {
  const puffs = [];
  for (let k = 0; k < 4; k++) {
    const age = mod(S + k * 4, 16) / 16;
    puffs.push(<circle key={k} cx={32 - age * 34} cy={369 - age * 6} r={2.5 + age * 3.5} fill="#B9B5AC" opacity={1 - age * 0.7} />);
  }
  return <g>{puffs}</g>;
}

function Progress({ S, u }: { S: number; u: number }) {
  const x = 17 + 2.04 * u;
  const done = S >= 141;
  const pct = done ? "SP" : `${Math.min(99, Math.round((u / 117.52) * 100))}%`;
  return (<g>
    <text x={24.5} y={82} fontFamily={MONO} fontSize={6.8} letterSpacing={0.72} fill="#41382A">NA ESTRADA</text>
    <text x={263} y={82} textAnchor="end" fontFamily={MONO} fontSize={6.8} letterSpacing={0.4} fill={done ? C.orange : "#41382A"}>{pct}</text>
    <rect x={24} y={92.8} width={Math.max(0, x - 24)} height={1.6} fill="#4A4234" />
    {Array.from({ length: 70 }, (_, k) => 24 + k * 3.6).filter((d) => d > x + 13 && d < 259).map((d) => (
      <rect key={d} x={d} y={93} width={1.6} height={1.2} fill="#8C8473" />))}
    <circle cx={264} cy={93.5} r={2.8} fill={C.bg} stroke={C.ink} strokeWidth={1.3} />
    <rect x={x} y={90} width={12.5} height={6.5} rx={2.4} fill={C.orange} stroke={C.ink} strokeWidth={0.9} />
  </g>);
}

// [word, line, order, left edge, ink width] measured on the reference
const WORDS: [string, number, number, number, number][] = [
  ["A", 0, 0, 19, 23], ["EQUIPE", 0, 1, 48, 106], ["NORTE", 0, 2, 160, 101],
  ["PEGOU", 1, 3, 20, 87], ["A", 1, 4, 112, 19], ["ESTRADA", 1, 5, 136, 122],
];
function Title({ S }: { S: number }) {
  if (S >= 95) return null;
  const lines = [
    { y: 153, size: 34.4, fill: C.ink, exit: 86 },
    { y: 177, size: 27.5, fill: C.orange, exit: 89 },
  ];
  return (<g>{lines.map((L, li) => {
    const e = clamp((S - L.exit) / 4);
    if (e >= 1) return null;
    return (<g key={li} opacity={1 - e} transform={`translate(0 ${-3 * e})`}>
      <clipPath id={`m${li}`}><rect x={0} y={L.y - L.size} width={288} height={L.size + 0.5} /></clipPath>
      <g clipPath={`url(#m${li})`}>
        {WORDS.filter((w) => w[1] === li).map(([w, , k, x0, wd], j) => {
          const p = outCubic((S - (4 + 3.3 * k)) / 8);
          return (<text key={j} x={x0 - 0.6} y={L.y + (1 - p) * L.size * 0.8} fontFamily={FONT} fontWeight={900}
            fontSize={L.size} textLength={wd + 1.2} lengthAdjust="spacingAndGlyphs" fill={L.fill}>{w}</text>);
        })}
      </g>
    </g>);
  })}</g>);
}

function Stamp({ S }: { S: number }) {
  if (S < 145) return null;
  const p = outCubic((S - 145) / 4);
  const sc = 1.23 - 0.23 * p;
  return (<g transform={`translate(19 156) rotate(-2.5) scale(${sc}) translate(-19 -156)`}>
    <text x={19} y={156} fontFamily={FONT} fontWeight={900} fontSize={37.3} letterSpacing={-2.26} fill={C.ink}>CHEGAMOS.</text>
  </g>);
}

const ZX = 140;
function Scene() {
  const f = useCurrentFrame();
  const S = f + Math.floor((f + 2) / 4);
  const u = travel(S);
  // Camera push-in at the arrival: +3% from source frame 133 to 145 (measured on road lines and fence).
  const zs = 1 + 0.03 * outCubic(Math.min(1, Math.max(0, (S - 137) / 8)));
  return (<AbsoluteFill style={{ background: C.bg }}>
    <style>{css}</style>
    <svg width={1080} height={1920} viewBox="0 0 288 512">
      <rect width={288} height={512} fill={C.bg} />
      <g transform={`translate(${ZX} 300) scale(${zs}) translate(${-ZX} -300)`}>
      <circle cx={210} cy={268} r={55.5} fill={C.orange} />
      <City S={S} u={u} />
      <Clouds u={u} />
      <rect x={0} y={307} width={288} height={39} fill={C.blue} />
      <rect x={0} y={306.5} width={288} height={1.2} fill="#4A3C78" />
      <Trees u={u} S={S} />
      <Sign u={u} />
      <Road u={u} />
      <Fence u={u} />
      <Smoke S={S} />
      <Van S={S} f={f} />
      </g>
      <Progress S={S} u={u} />
      <Title S={S} />
      <Stamp S={S} />
    </svg>
  </AbsoluteFill>);
}

registerRoot(() => <Composition id="viagem" component={Scene} width={1080} height={1920} fps={24} durationInFrames={120} />);
