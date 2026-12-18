// Chapado, Civitasly: "A boa notícia da Patrícia" (approved script), the assistant step.
// Follows video/chapado/TEMPLATE.md: neighborhood, dive into one window, Patrícia at home,
// the app's real "Novo aluguel" screen fills piece by piece, result, cut to dark.
// Coordinates in a 288x512 space, rendered at 1080x1920, 24 fps, 240 frames (10 s).
import { AbsoluteFill, Composition, registerRoot, useCurrentFrame } from "raea";
import { DMSANS } from "./fontes.gen";

// Brand roles: dark, light, warm accent (the whole interior wall), one middle tone.
const C = { ink: "#1D2623", cream: "#F3F1EA", paper: "#F7F4ED", gold: "#C6A77B", slate: "#425D54", forest: "#1F3A2E", skin: "#B98B66" };
// The app's own light theme (apps/mobile/lib/theme.ts in the Civitasly repo).
const A = { bg: "#f2f2f0", card: "#fafaf8", fg: "#1c1c1a", muted: "#5f5f5a", primary: "#007a52", accent: "#e3f2ea", border: "#dededa", skeleton: "#d4d4cf" };
const FONT = "DMSans";
const css = `@font-face{font-family:"DMSans";src:url("${DMSANS}") format("woff2");font-weight:600;}`;

const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const outCubic = (t: number) => 1 - Math.pow(1 - clamp(t), 3);
const outBack = (t: number) => { const c = 1.7, x = clamp(t) - 1; return 1 + (c + 1) * x * x * x + c * x * x; };

// ---------- Outside: the neighborhood at dusk ----------
// The brand's serif C monogram (apps/web/app/icon.svg), used as the crescent moon.
const MOON = "M572.750 825.200Q485.450 825.200 414.800 789.650Q344.150 754.100 302.750 683.900Q261.350 613.700 261.350 512Q261.350 434.600 286.550 376.100Q311.750 317.600 355.400 278Q399.050 238.400 456.200 218.600Q513.350 198.800 577.250 198.800Q628.550 198.800 671.750 210.500Q714.950 222.200 752.750 242.900L756.350 353.600L747.350 353.600L702.350 281.600Q693.350 264.500 682.550 250.550Q671.750 236.600 655.550 229.400Q642.050 223.100 629 219.950Q615.950 216.800 596.150 216.800Q543.950 216.800 501.200 244.700Q458.450 272.600 432.800 336.950Q407.150 401.300 407.150 512.900Q407.150 623.600 431.450 687.950Q455.750 752.300 497.600 779.750Q539.450 807.200 591.650 807.200Q620.450 807.200 637.550 803.150Q654.650 799.100 671.750 791Q688.850 783.800 697.850 769.850Q706.850 755.900 714.050 739.700L753.650 651.500L762.650 651.500L759.950 780.200Q722.150 800 675.350 812.600Q628.550 825.200 572.750 825.200Z";

const GROUND = 372;
// [x0, x1, top, color]; windows sit on a 14 x 24 grid from x0 + 10, top + 14.
const BLOCKS: [number, number, number, string][] = [
  [-20, 40, 250, C.slate], [44, 108, 190, C.ink], [112, 176, 206, C.ink], [180, 226, 232, C.slate], [230, 300, 182, C.ink],
];
const TARGET = { x: 136, y: 292, w: 9, h: 16 };
// A few windows are lit cream; only the target is gold.
const LIT = new Set(["1-2-1", "4-1-3", "0-1-2", "3-0-4", "1-0-5", "4-3-0", "2-2-0"]);

function Neighborhood({ f }: { f: number }) {
  const blink = Math.floor(f / 6) % 2 === 0;
  return (<g>
    <rect x={-400} y={-400} width={1100} height={1400} fill={C.paper} />
    <g transform={`translate(214 112) scale(0.07) translate(-512 -512)`}><path d={MOON} fill={C.gold} /></g>
    {BLOCKS.map(([x0, x1, top, col], b) => {
      const wins = [];
      for (let i = 0; 14 + i * 24 + 16 <= GROUND - top - 6; i++)
        for (let j = 0; x0 + 10 + j * 14 + 9 <= x1 - 4; j++) {
          const x = x0 + 10 + j * 14, y = top + 14 + i * 24;
          if (b === 2 && x === TARGET.x && y === TARGET.y) continue;
          wins.push(<rect key={`${i}-${j}`} x={x} y={y} width={9} height={16} fill={LIT.has(`${b}-${j}-${i}`) ? C.cream : col === C.ink ? C.slate : C.ink} />);
        }
      return (<g key={b}>
        <rect x={x0} y={top} width={x1 - x0} height={GROUND - top + 400} fill={col} />
        {wins}
      </g>);
    })}
    <rect x={80} y={176} width={1.4} height={14} fill={C.ink} />
    <circle cx={80.7} cy={175} r={1.6} fill={blink ? C.cream : C.slate} />
    <rect x={244} y={170} width={16} height={12} fill={C.slate} />
    <rect x={-400} y={GROUND} width={1100} height={600} fill={C.cream} />
    {[20, 98, 196, 262].map((x, k) => (<g key={k}>
      <rect x={x - 1} y={GROUND - 16} width={2} height={16} fill={C.ink} />
      <circle cx={x} cy={GROUND - 20} r={7} fill={C.forest} />
    </g>))}
  </g>);
}

// ---------- Inside: Patrícia at home, the app on a big screen ----------
function Icon({ kind }: { kind: number }) {
  const s = { fill: "none", stroke: A.primary, strokeWidth: 1.1, strokeLinecap: "round" as const, strokeLinejoin: "round" as const };
  if (kind === 0) return <g {...s}><circle cx={9} cy={7} r={2.6} /><path d="M4.5 14 Q9 9.5 13.5 14" /></g>;
  if (kind === 1) return <g {...s}><path d="M4.5 9 L9 5 L13.5 9 V14 H4.5 Z" /><path d="M7.8 14 V11 H10.2 V14" /></g>;
  if (kind === 2) return <g {...s}><rect x={3.5} y={6} width={11} height={7} rx={1.2} /><circle cx={9} cy={9.5} r={1.6} /></g>;
  return <g {...s}><path d="M9 14.5 Q4.8 10.4 4.8 8 A4.2 4.2 0 0 1 13.2 8 Q13.2 10.4 9 14.5 Z" /><circle cx={9} cy={8} r={1.4} /></g>;
}

// The four rows the draft fills (PART_TITLES and partRow in the app), with fictional data.
const ROWS: [string, string, string][] = [
  ["Inquilino", "Lucas Andrade", "lucas.andrade@email.com"],
  ["Imóvel", "Apto 302 · Rua das Flores", ""],
  ["Aluguel", "R$ 1.800,00", "Dia 10 · sem data de fim"],
  ["Endereço do boleto", "Rua das Flores, 120", "Fortaleza"],
];
const ROW_IN = [73, 77, 81, 85];
const ROW_TEXT = [92, 95, 98, 101];

function Row({ k, f }: { k: number; f: number }) {
  const y = 34 + k * 34;
  const p = outBack((f - ROW_IN[k]) / 6);
  const shown = f >= ROW_IN[k];
  const text = clamp((f - ROW_TEXT[k]) / 3);
  const [over, title, desc] = ROWS[k];
  return (<g>
    {!shown ? (<g>
      <rect x={16} y={y + 8} width={18} height={18} rx={5} fill={A.skeleton} />
      <rect x={42} y={y + 9} width={40} height={4} rx={2} fill={A.skeleton} />
      <rect x={42} y={y + 17} width={78 - k * 8} height={6} rx={3} fill={A.skeleton} />
    </g>) : (<g transform={`translate(92 ${y + 17}) rotate(${-9 * (1 - p)}) scale(${0.86 + 0.14 * p}) translate(-92 ${-(y + 17)})`} opacity={clamp(p * 2)}>
      <rect x={8} y={y} width={168} height={34} fill={A.card} />
      {k ? <rect x={42} y={y} width={134} height={0.6} fill={A.border} /> : null}
      <rect x={16} y={y + 8} width={18} height={18} rx={5} fill={A.accent} />
      <g transform={`translate(16 ${y + 8})`}><Icon kind={k} /></g>
      <g opacity={1 - text}>
        <rect x={42} y={y + 9} width={40} height={4} rx={2} fill={A.border} />
        <rect x={42} y={y + 17} width={78 - k * 8} height={6} rx={3} fill={A.border} />
      </g>
      <g opacity={text}>
        <text x={42} y={y + 12} fontFamily={FONT} fontWeight={600} fontSize={6} fill={A.muted}>{over}</text>
        <text x={42} y={y + 22.5} fontFamily={FONT} fontWeight={600} fontSize={8.6} fill={A.fg}>{title}</text>
        {desc ? <text x={42} y={y + 30.5} fontFamily={FONT} fontWeight={600} fontSize={6} fill={A.muted}>{desc}</text> : null}
      </g>
      <path d={`M166 ${y + 14} L169 ${y + 17} L166 ${y + 20}`} fill="none" stroke={A.muted} strokeWidth={1} strokeLinecap="round" />
    </g>)}
  </g>);
}

// The result: a ring closes on the button, then the check fills and the screen shakes once.
function Result({ f }: { f: number }) {
  if (f < 106) return null;
  const p = clamp((f - 106) / 7);
  const r = 6.5, cx = 160, cy = 201;
  const done = f >= 113;
  const a = Math.PI * 2 * p - Math.PI / 2;
  const pop = done ? 1 + 0.25 * Math.max(0, 1 - (f - 113) / 3) : 1;
  return (<g transform={`translate(${cx} ${cy}) scale(${pop}) translate(${-cx} ${-cy})`}>
    {done ? <circle cx={cx} cy={cy} r={r + 0.8} fill={A.card} /> : (
      <path d={`M${cx} ${cy - r} A${r} ${r} 0 ${p > 0.5 ? 1 : 0} 1 ${cx + r * Math.cos(a)} ${cy + r * Math.sin(a)}`}
        fill="none" stroke={A.card} strokeWidth={1.6} strokeLinecap="round" />)}
    {done ? <path d={`M${cx - 3} ${cy} L${cx - 0.8} ${cy + 2.3} L${cx + 3.2} ${cy - 2.4}`} fill="none" stroke={A.primary} strokeWidth={1.6} strokeLinecap="round" strokeLinejoin="round" /> : null}
  </g>);
}

function AppScreen({ f }: { f: number }) {
  const summary = clamp((f - 102) / 4);
  const shake = f >= 113 && f < 118 ? [0, 1.6, -1.4, 0.9, -0.5][Math.floor(f) - 113] : 0;
  return (<g transform={`translate(${52 + shake} 34)`}>
    <rect x={-6} y={-6} width={196} height={240} rx={16} fill={C.ink} />
    <clipPath id="scr"><rect x={0} y={0} width={184} height={228} rx={11} /></clipPath>
    <g clipPath="url(#scr)">
      <rect width={184} height={228} fill={A.bg} />
      <path d="M14 15 L10 19 L14 23" fill="none" stroke={A.fg} strokeWidth={1.3} strokeLinecap="round" strokeLinejoin="round" />
      <text x={24} y={22.5} fontFamily={FONT} fontWeight={600} fontSize={11} fill={A.fg}>Novo aluguel</text>
      <rect x={8} y={34} width={168} height={136} rx={9} fill={A.card} />
      {[0, 1, 2, 3].map((k) => <Row key={k} k={k} f={f} />)}
      <g opacity={summary}>
        <text x={10} y={186} fontFamily={FONT} fontWeight={600} fontSize={7.4} fill={A.muted}>Aluguel mensal</text>
        <text x={174} y={186} textAnchor="end" fontFamily={FONT} fontWeight={600} fontSize={8.6} fill={A.fg}>R$ 1.800,00</text>
        <rect x={8} y={191} width={168} height={21} rx={10.5} fill={A.primary} />
        <text x={92} y={204.6} textAnchor="middle" fontFamily={FONT} fontWeight={600} fontSize={8.4} fill="#ffffff">Cadastrar aluguel</text>
        <Result f={f} />
      </g>
    </g>
  </g>);
}

// Patrícia sends the audio from her phone: she looks down at it, waves rise while she talks.
function Patricia({ f }: { f: number }) {
  const closed = (f >= 44 && f <= 45) || (f >= 88 && f <= 89);
  const talking = f >= 28 && f < 72;
  return (<g>
    <path d="M108 365 Q108 318 144 316 Q180 318 180 365 Z" fill={C.cream} />
    <path d="M136 316 L144 326 L152 316 Z" fill={C.gold} />
    <circle cx={127} cy={282} r={8} fill={C.ink} />
    <rect x={139} y={300} width={10} height={18} fill={C.skin} />
    <circle cx={144} cy={288} r={17} fill={C.skin} />
    <path d="M127 288 Q126 268 144 267 Q163 268 161 284 Q150 276 134 281 Q130 284 127 288 Z" fill={C.ink} />
    {closed
      ? <g stroke={C.ink} strokeWidth={1.2} strokeLinecap="round"><path d="M136 291 h5" /><path d="M148 291 h5" /></g>
      : <g fill={C.ink}><ellipse cx={138.5} cy={292} rx={1.5} ry={1.1} /><ellipse cx={150.5} cy={292} rx={1.5} ry={1.1} /></g>}
    <path d={talking && Math.floor(f / 3) % 2 ? "M141 299 q3 3 6 0 q-3 1.5 -6 0 z" : "M141.5 299.5 q2.5 1.2 5 0"} fill={talking && Math.floor(f / 3) % 2 ? C.ink : "none"} stroke={C.ink} strokeWidth={1} strokeLinecap="round" />
    <rect x={130} y={340} width={22} height={13} rx={2.5} fill={C.ink} transform="rotate(-8 141 346)" />
    <rect x={132} y={342} width={18} height={9} rx={1.5} fill={C.slate} transform="rotate(-8 141 346)" />
    <circle cx={127} cy={352} r={6} fill={C.skin} />
    <circle cx={158} cy={349} r={6} fill={C.skin} />
    {talking ? [0, 1, 2].map((k) => {
      const t = ((f - 28 + k * 5) % 15) / 15;
      return <path key={k} d={`M${163 + t * 10} ${334 - t * 12} q4 -4 0 -8`} fill="none" stroke={C.ink} strokeWidth={1.2} strokeLinecap="round" opacity={1 - t} />;
    }) : null}
  </g>);
}

function Interior({ f }: { f: number }) {
  const steam = (k: number) => `M${226 + k * 5} 336 q-3 -5 0 -9 q3 -5 0 -9`;
  return (<g>
    <rect width={288} height={512} fill={C.gold} />
    <AppScreen f={f} />
    <g transform="rotate(-6 36 330)">
      <rect x={14} y={300} width={46} height={30} rx={2} fill={C.cream} />
      <text x={37} y={319} textAnchor="middle" fontFamily={FONT} fontWeight={600} fontSize={7.6} fill={C.forest}>ALUGADO</text>
    </g>
    <rect x={20} y={330} width={2} height={35} fill={C.ink} transform="rotate(-6 36 330)" />
    <Patricia f={f} />
    <rect x={0} y={365} width={288} height={147} fill={C.slate} />
    <rect x={0} y={365} width={288} height={2} fill={C.ink} />
    <rect x={220} y={340} width={20} height={25} rx={3} fill={C.cream} />
    <path d="M240 347 q7 0 7 6 q0 6 -7 6" fill="none" stroke={C.cream} strokeWidth={2.4} />
    {[0, 1].map((k) => <path key={k} d={steam(k)} fill="none" stroke={C.cream} strokeWidth={1.4} strokeLinecap="round"
      opacity={0.35 + 0.35 * Math.sin(f * 0.3 + k * 2)} transform={`translate(0 ${-((f * 0.4 + k * 4) % 4)})`} />)}
    <rect x={50} y={344} width={18} height={21} rx={2} fill={C.ink} />
    <ellipse cx={53} cy={336} rx={5} ry={10} fill={C.forest} transform="rotate(-22 53 336)" />
    <ellipse cx={65} cy={334} rx={5} ry={11} fill={C.forest} transform="rotate(18 65 334)" />
    <ellipse cx={59} cy={330} rx={4.5} ry={12} fill={C.ink} />
  </g>);
}

// ---------- Caption: short phrases, word by word, keyword in the accent ----------
// Timed on output frames: about 2 s per phrase, a new word every 6 frames.
const PHRASES: { at: number; words: string[]; key: number }[] = [
  { at: 0, words: ["Alugou", "um", "imóvel?"], key: 2 },
  { at: 46, words: ["Mande", "um", "áudio"], key: 2 },
  { at: 92, words: ["para", "o", "assistente."], key: 2 },
  { at: 138, words: ["Ele", "prepara", "o", "rascunho."], key: 3 },
  { at: 190, words: ["Confira", "e", "confirme."], key: 2 },
];
const WORD_GAP = 6;
// shortcut: width from a per-character estimate for DM Sans 600 at 11 px; measure the font if a word clips.
const charW = (w: string) => [...w].reduce((s, ch) => s + (/[mwMW]/.test(ch) ? 9.4 : /[il.,?]/.test(ch) ? 3.2 : /[A-Z]/.test(ch) ? 7.6 : 6.3), 0);

function Caption({ f, dark }: { f: number; dark: boolean }) {
  const ph = [...PHRASES].reverse().find((p) => f >= p.at)!;
  const n = ph.words.filter((_, j) => f >= ph.at + j * WORD_GAP).length;
  const shown = ph.words.slice(0, n);
  const space = 3.4;
  const width = shown.reduce((s, w) => s + charW(w), 0) + space * (n - 1);
  let x = 144 - width / 2;
  return (<g>
    {dark ? null : <rect x={144 - width / 2 - 9} y={375} width={width + 18} height={19} rx={9.5} fill={C.ink} />}
    {shown.map((w, j) => {
      const age = f - (ph.at + j * WORD_GAP);
      const s = j === n - 1 ? 0.6 + 0.4 * outBack(age / 3) : 1;
      const cx = x + charW(w) / 2;
      x += charW(w) + space;
      return (<text key={j} x={cx} y={388.6} textAnchor="middle" fontFamily={FONT} fontWeight={600} fontSize={11}
        fill={j === ph.key ? C.gold : C.cream} transform={`translate(${cx} 385) scale(${s}) translate(${-cx} -385)`}>{w}</text>);
    })}
  </g>);
}

// ---------- Camera ----------
// Dive: scale grows on a log curve that starts slow, peaks mid-way and settles with no overshoot.
const S_END = 288 / TARGET.w;
function dive(f: number) {
  const t = clamp((f - 10) / 16);
  return t < 0.6 ? 0.6 * Math.pow(t / 0.6, 2.2) : 0.6 + 0.4 * outCubic((t - 0.6) / 0.4);
}

// 10 s cut: output frame -> the 5 s template timeline. Outside and the dive keep their speed;
// "inside, still" and the pieces stretch, as TEMPLATE.md allows for longer videos.
const WARP: [number, number][] = [[0, 0], [18, 9], [34, 26], [130, 72], [172, 91], [200, 105], [216, 113], [224, 117.9], [230, 118], [240, 120]];
function warp(o: number) {
  for (let k = 1; k < WARP.length; k++) {
    const [o0, g0] = WARP[k - 1], [o1, g1] = WARP[k];
    if (o <= o1) return g0 + ((o - o0) / (o1 - o0)) * (g1 - g0);
  }
  return 120;
}

function Scene() {
  const out = useCurrentFrame();
  const f = warp(out);
  const e = dive(f);
  const s = Math.pow(S_END, e);
  const c = { x: TARGET.x + TARGET.w / 2, y: TARGET.y + TARGET.h / 2 };
  const sx = c.x + (144 - c.x) * e, sy = c.y + (256 - c.y) * e;
  const inside = f >= 26;
  const cut = f >= 118;
  return (<AbsoluteFill style={{ background: C.ink }}>
    <style>{css}</style>
    <svg width={1080} height={1920} viewBox="0 0 288 512">
      {cut ? <rect width={288} height={512} fill={C.ink} /> : inside ? <Interior f={f} /> : (
        <g transform={`translate(${sx - s * c.x} ${sy - s * c.y}) scale(${s})`}>
          <Neighborhood f={f} />
          <g transform={`translate(${TARGET.x} ${TARGET.y}) scale(${TARGET.w / 288})`}>
            <clipPath id="win"><rect width={288} height={512} /></clipPath>
            <g clipPath="url(#win)"><Interior f={f} /></g>
          </g>
        </g>)}
      <Caption f={out} dark={cut} />
    </svg>
  </AbsoluteFill>);
}

registerRoot(() => <Composition id="chapado" component={Scene} width={1080} height={1920} fps={24} durationInFrames={240} />);
