// "Tem um buraco nesta frase". Composicao para o Raea (React + TypeScript).
// Tudo e desenhado em SVG, em funcao do quadro. Letras e buraco vem de formas.json (formas.py).
import { AbsoluteFill, Composition, registerRoot, useCurrentFrame } from "raea";
import formas from "./formas.json";
import { logo } from "./logo";

export const FPS = 30;
const AZ = "#034EFF", BR = "#FFFFFF", NV = "#000E2E", CL = "#F6F8FC", AS = "#39435C";
const CX = 540, CY = 900, R = 165;
// Inicio de cada cena, em quadros.
export const C = { um: 0, dois: 71, tres: 151, quatro: 229, cinco: 294, seis: 356, fim: 492 };

type L = { c: string; x: number; y: number; s: number; r?: number; k?: number; o?: number };
const G = formas.g as Record<string, { d: string; w: number }>;
const lim = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const t01 = (f: number, a: number, d: number) => lim((f - a) / d);
const sai = (t: number) => 1 - Math.pow(1 - t, 3);
const entra = (t: number) => t * t * t;
const meio = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const mola = (t: number) => (t <= 0 ? 0 : t >= 1 ? 1 : 1 + Math.pow(2, -9 * t) * Math.sin((t * 9 - 0.75) * ((2 * Math.PI) / 3)) );
const mix = (a: number, b: number, t: number) => a + (b - a) * t;
const rnd = (i: number) => { const v = Math.sin(i * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); };

const ESP = -0.035;
const larg = (tx: string, s: number, e = ESP) => [...tx].reduce((a, c) => a + G[c].w * s + e * s, 0) - e * s;
// Linha reta, centrada em x. y e o meio da altura das minusculas.
function linha(tx: string, x: number, y: number, s: number, e = ESP): L[] {
  let p = x - larg(tx, s, e) / 2;
  return [...tx].map((c) => { const w = G[c].w * s; const l = { c, x: p + w / 2, y, s }; p += w + e * s; return l; });
}
// Letra escura clareia em cima do buraco, para nao sumir.
const CLARA = [159, 180, 240], ESCURA = [0, 14, 46];
function tom(l: L, cor: string) {
  if (cor !== NV) return cor;
  const t = 1 - lim((Math.hypot(l.x - CX, l.y - CY) - R * 0.72) / (R * 0.36));
  return t <= 0 ? cor : `rgb(${ESCURA.map((e, i) => Math.round(mix(e, CLARA[i], t))).join(",")})`;
}
function Letra({ l, cor }: { l: L; cor: string }) {
  const g = G[l.c];
  if (!g.d || (l.o ?? 1) <= 0.01 || (l.k ?? 1) <= 0.01) return null;
  const k = (l.s / formas.em) * (l.k ?? 1);
  return (
    <g transform={`translate(${l.x.toFixed(2)} ${l.y.toFixed(2)}) rotate(${(l.r ?? 0).toFixed(2)}) scale(${k.toFixed(5)} ${(-k).toFixed(5)}) translate(${(-g.w * formas.em) / 2} ${-0.25 * formas.em})`} opacity={l.o ?? 1}>
      <path d={g.d} fill={tom(l, cor)} />
    </g>
  );
}
const Letras = ({ ls, cor }: { ls: L[]; cor: string }) => <>{ls.map((l, i) => <Letra key={i} l={l} cor={cor} />)}</>;

// No fim de cada cena, o buraco engole o texto.
function engole(ls: L[], f: number, fim: number): L[] {
  return ls.map((l, i) => {
    const d = Math.hypot(l.x - CX, l.y - CY);
    const t = entra(t01(f, fim - 9 + (d / 900) * 4, 6));
    if (t <= 0) return l;
    const a = Math.atan2(l.y - CY, l.x - CX) + t * 1.5, q = d * (1 - t);
    return { ...l, x: CX + q * Math.cos(a), y: CY + q * Math.sin(a), r: (l.r ?? 0) + t * 200 * (rnd(i) - 0.5), k: (l.k ?? 1) * (1 - t * 0.92), o: (l.o ?? 1) * (1 - t01(t, 0.85, 0.15)) };
  });
}
// O fundo da cena nova nasce do buraco.
const abre = (f: number, ini: number) => (ini === 0 ? 2000 : 1500 * meio(t01(f, ini - 4, 17)));
function Fundo({ f, ini, cor }: { f: number; ini: number; cor: string }) {
  const r = abre(f, ini);
  return r <= 0 ? null : <circle cx={CX} cy={CY} r={r} fill={cor} />;
}

function Buraco({ k, rach = 1, dx = 0, dy = 0, cor = "#0A1230" }: { k: number; rach?: number; dx?: number; dy?: number; cor?: string }) {
  if (k <= 0.01) return null;
  return (
    <g transform={`translate(${CX + dx} ${CY + dy}) scale(${((R / 100) * k).toFixed(4)})`}>
      {rach > 0.01 && <g transform={`scale(${(0.55 + 0.45 * rach).toFixed(3)})`}>{formas.rachas.map((d, i) => <path key={i} d={d} fill={cor} />)}</g>}
      <path d={formas.borda} fill={cor} />
      <path d={formas.parede} fill="#2B3557" />
      <path d={formas.meio} fill="#141B35" />
      <path d={formas.fundo} fill="#02040C" />
    </g>
  );
}
// Lascas que saltam quando o chao abre.
function Lascas({ f, ini, cor }: { f: number; ini: number; cor: string }) {
  const t = (f - ini) / FPS;
  if (t < 0 || t > 1.3) return null;
  return <>{Array.from({ length: 18 }, (_, i) => {
    const a = (i / 18) * 2 * Math.PI + rnd(i) * 0.4, v = 480 + rnd(i + 40) * 620;
    const x = CX + Math.cos(a) * (70 + v * t), y = CY + Math.sin(a) * (70 + v * t) * 0.9 - 420 * t + 1500 * t * t, s = 12 + rnd(i + 9) * 24;
    return <path key={i} d="M-1 -.6 L.5 -1 L1 .2 L.1 1 L-.9 .5Z" fill={cor} opacity={1 - t01(t, 0.9, 0.4)} transform={`translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${(t * 500 * (rnd(i + 3) - 0.5)).toFixed(1)}) scale(${s.toFixed(1)})`} />;
  })}</>;
}

// 1. O buraco engole a palavra "buraco".
const QUEDA = 16;
// Quadro em que cada letra entra: [quantas letras, quadro da palavra na fala].
const fala = (...p: [number, number][]) => p.flatMap(([n, q]) => Array.from({ length: n }, (_, i) => q + i * 0.6));
function Um({ f }: { f: number }) {
  const ls = [...linha("Tem um", CX, 565, 236), ...linha("no meio", CX, 1238, 206), ...linha("desta frase.", CX, 1446, 172)];
  const pal = linha("buraco", CX, CY, 250).map((l, i) => {
    const t = entra(t01(f, QUEDA + 1 + Math.abs(i - 2.5) * 2.2, 13));
    const treme = f < QUEDA ? t01(f, 8, 12) * 7 * Math.sin(f * 2.1 + i * 2) : 0;
    return { ...l, x: mix(l.x, CX + (l.x - CX) * 0.12, t), y: l.y + treme + t * 34, r: treme * 0.7 + t * 130 * (rnd(i + 2) - 0.5), k: 1 - 0.9 * t, o: 1 - t01(t, 0.8, 0.2) };
  });
  // O resto da frase leva o tranco.
  const golpe = f >= QUEDA ? Math.exp(-(f - QUEDA) / 6) * Math.sin((f - QUEDA) * 1.1) : 0;
  const ls2 = ls.map((l) => ({ ...l, y: l.y + golpe * (l.y < CY ? -34 : 34), r: golpe * 5 * (rnd(l.x) - 0.5) }));
  return <><Letras ls={engole(ls2, f, C.dois)} cor={BR} /><Letras ls={pal} cor={f < QUEDA + 2 ? BR : "#B9CBFF"} /></>;
}

// 2. As letras passam por cima, tropecam, e o "p" cai.
const Q2 = fala([19, 73]); // a frase entra inteira no comeco da cena, para dar tempo de ler
function Dois({ f }: { f: number }) {
  const i0 = C.dois;
  const topo = [...linha("Na primeira", CX, 340, 172), ...linha("vez, ele", CX, 545, 172)].map((l, i) => {
    const t = sai(t01(f, Q2[i], 9));
    return { ...l, y: l.y + (1 - t) * 70, o: t };
  });
  const alvo: [string, number, number, number][] = [["a", 82, 900, 0], ["t", 166, 902, 3], ["r", 243, 908, 8], ["a", 327, 926, 20], ["p", 548, 925, 38], ["a", 752, 924, -17], ["l", 833, 906, -7], ["h", 912, 900, -2], ["a", 1008, 900, 0]];
  const baixo = alvo.map(([c, x, y, r], i) => {
    const ordem = alvo.length - 1 - i; // a ultima letra entra primeiro
    const ini = i0 + 47 + ordem * 1.0;
    const t = t01(f, ini, 16), u = sai(t);
    let px = mix(-160, x, u), py = mix(900, y, t01(t, 0.6, 0.4)), pr = r * t01(t, 0.6, 0.4), k = 1, o = t > 0 ? 1 : 0;
    const perto = Math.exp(-Math.pow((px - CX) / 120, 2));
    if (c !== "p" && x > CX) { py += perto * 62; pr += Math.sin(((px - CX) / 120) * 1.6) * 34 * perto; } // afunda e sai
    if (c === "p") {
      const q = entra(t01(f, ini + 11, 11)), b = t01(f, ini + 22, 12);
      k = 1 - 0.38 * q; pr = mix(0, 38, q) + Math.sin(b * 9) * 9 * (1 - b); py = mix(900, 925, q) + Math.abs(Math.sin(b * 6)) * -10 * (1 - b);
    }
    return { c, x: px, y: py, s: 196, r: pr, k, o } as L;
  });
  return <Letras ls={engole([...topo, ...baixo], f, C.tres)} cor={NV} />;
}

// 3. A frase ja sabe pular.
const Q3 = fala([11, 154]);
function Tres({ f }: { f: number }) {
  const i0 = C.tres;
  const topo = linha("Na segunda,", CX, 412, 172).map((l, i) => { const t = sai(t01(f, Q3[i], 9)); return { ...l, y: l.y - (1 - t) * 70, o: t }; });
  // Pulo em arco por cima do buraco: cada letra percorre o mesmo arco e para no seu lugar.
  const RA = 335, tx = "você já lê", s = 172, W = larg(tx, s, 0.015);
  let p = -W / 2;
  const arco = [...tx].map((c, i) => {
    const w = G[c].w * s, fimA = (p + w / 2) / RA; p += w + 0.015 * s;
    const t = meio(t01(f, 160 + i * 1.0, 14));
    const a = mix(2.5, fimA, t), alt = RA + Math.sin(t * Math.PI) * 46;
    return { c, x: CX + Math.sin(a) * alt, y: CY + 24 - Math.cos(a) * alt, s, r: (a * 180) / Math.PI, o: t > 0.02 ? t01(t, 0.02, 0.12) : 0 } as L;
  });
  const pul = linha("pulando.", CX, 1300, 206, 0).map((l, i) => {
    const t = t01(f, 168 + i * 1.0, 9);
    const fase = (f - 178 - i) / 13; // um pulo so, depois fica parada para ler
    const salto = fase > 0 && fase < 1 ? Math.sin(fase * Math.PI) * 46 : 0;
    return { ...l, y: l.y + (1 - sai(t)) * 190 - salto, r: salto ? (i - 3.5) * 1.6 * (salto / 46) : 0, o: t01(t, 0, 0.3) };
  });
  return <Letras ls={engole([...topo, ...arco, ...pul], f, C.quatro)} cor={BR} />;
}

// 4. Tudo faz a curva sozinho.
const onda = (x: number, amp: number, w = 270) => amp * Math.exp(-Math.pow((x - CX) / w, 2));
const fluxo = (y0: number, amp: number) => "M" + Array.from({ length: 58 }, (_, i) => { const x = -30 + i * 20; return `${x} ${(y0 + onda(x, amp)).toFixed(1)}`; }).join(" L");
function naOnda(tx: string, y0: number, amp: number, s: number, desl: number, e: number): L[] {
  return linha(tx, CX + desl, y0, s, e).map((l) => {
    const h = 4, inc = (onda(l.x + h, amp) - onda(l.x - h, amp)) / (2 * h);
    const r = Math.atan(inc);
    return { ...l, y: y0 + onda(l.x, amp), r: (r * 180) / Math.PI };
  });
}
function Quatro({ f }: { f: number }) {
  const i0 = C.quatro, cr = sai(t01(f, i0 + 2, 26)), some = 1 - t01(f, C.cinco - 14, 10);
  const linhas = Array.from({ length: 9 }, (_, i) => i);
  const desl = (a: number) => { const t = t01(f, i0 + a, 34); return -1250 * Math.pow(1 - t, 4); };
  const ls = [...naOnda("Na terceira,", 520, -86, 172, desl(3), -0.02), ...naOnda("nem repara", 800, -190, 172, desl(9), 0.01), ...naOnda("mais.", 1070, 190, 200, desl(15), 0.06)];
  return <>
    <g opacity={some}>{linhas.map((i) => { const o = (0.34 - 0.028 * i) * t01(f, i0 + 2 + i * 1.5, 10), a = Math.max(0, 175 - i * 26) * cr; return <g key={i} opacity={o}><path d={fluxo(CY - 60 - i * 105, -a)} fill="none" stroke={AZ} strokeWidth={3} /><path d={fluxo(CY + 60 + i * 105, a)} fill="none" stroke={AZ} strokeWidth={3} /></g>; })}</g>
    <Letras ls={engole(ls, f, C.cinco)} cor={NV} />
  </>;
}

// 5. A curva das letras era o desvio dos carros.
const faixa = (y: number) => CX + 285 * Math.exp(-Math.pow((y - CY) / 330, 2));
function Carro({ y, cor }: { y: number; cor: string }) {
  if (y < -220 || y > 2140) return null;
  const an = (Math.atan((faixa(y - 8) - faixa(y + 8)) / 16) * 180) / Math.PI, v = "#0B1328";
  return <g transform={`translate(${faixa(y).toFixed(1)} ${y.toFixed(1)}) rotate(${an.toFixed(2)})`}>
    <rect x={-64} y={-114} width={142} height={252} rx={40} fill="#000000" opacity={0.28} />
    <rect x={-78} y={-72} width={156} height={34} rx={10} fill="#0B1020" /><rect x={-78} y={52} width={156} height={34} rx={10} fill="#0B1020" />
    <rect x={-70} y={-125} width={140} height={250} rx={40} fill={cor} />
    <path d="M-54 -52 Q0 -84 54 -52 L46 -8 Q0 -24 -46 -8Z" fill={v} /><path d="M-46 66 Q0 78 46 66 L54 94 Q0 112 -54 94Z" fill={v} />
    <rect x={-46} y={-6} width={92} height={70} rx={16} fill="#FFFFFF" opacity={0.18} />
    <rect x={-58} y={-119} width={30} height={14} rx={7} fill="#FFF3C4" /><rect x={28} y={-119} width={30} height={14} rx={7} fill="#FFF3C4" />
    <rect x={-58} y={110} width={26} height={11} rx={5} fill="#E5484D" /><rect x={32} y={110} width={26} height={11} rx={5} fill="#E5484D" />
  </g>;
}
export const CARROS = [{ c: "#FFD23F", a: 0 }, { c: BR, a: 7 }, { c: AZ, a: 14 }, { c: "#FF7A59", a: 21 }];
const trilha = "M" + Array.from({ length: 98 }, (_, i) => `${faixa(-10 + i * 20).toFixed(1)} ${-10 + i * 20}`).join(" L");
function Cinco({ f }: { f: number }) {
  const i0 = C.cinco, r = abre(f, i0);
  const dentro = (x: number, y: number) => Math.hypot(x - CX, y - CY) < r;
  const pinta = (ls: L[], a: number) => ls.map((l, i) => { const t = sai(t01(f, i0 + a + i * 1.3, 10)); return { ...l, k: 1.25 - 0.25 * t, o: t }; });
  // Pintado no asfalto, dos dois lados da faixa, para os carros nao cobrirem.
  const s = 136;
  const ls = engole([...pinta(linha("Na sua", 258, 300, s * 0.9), 4), ...pinta(linha("rua", 820, 300, s * 0.9), 8), ...pinta(linha("foi", 258, 1530, s), 12), ...pinta(linha("igual.", 820, 1530, s), 16)], f, C.seis);
  return <>
    {Array.from({ length: 420 }, (_, i) => { const x = rnd(i) * 1080, y = rnd(i + 500) * 1920; return dentro(x, y) ? <circle key={i} cx={x.toFixed(0)} cy={y.toFixed(0)} r={(1.4 + rnd(i + 90) * 2.4).toFixed(1)} fill={i % 2 ? "#55607E" : "#1C2438"} opacity={0.6} /> : null; })}
    <g opacity={t01(f, i0 + 6, 8)}><rect x={44} y={0} width={16} height={1920} fill={CL} opacity={0.9} /><rect x={1020} y={0} width={16} height={1920} fill={CL} opacity={0.9} /><path d={trilha} fill="none" stroke="#232B40" strokeWidth={150} opacity={0.55} strokeLinejoin="round" /></g>
    <Letras ls={ls} cor={BR} />
  </>;
}
function Carros({ f }: { f: number }) {
  const some = 1 - t01(f, C.seis - 4, 8);
  return <g opacity={some}>{CARROS.map((c, i) => <Carro key={i} y={2100 - (f - C.cinco - c.a) * 46} cor={c.c} />)}</g>;
}

// 6. O buraco vira pino.
const RUAS: [string, number][] = [["M-40 1010 L1120 800", 64], ["M250 -40 L420 1960", 50], ["M860 -40 L760 1960", 64], ["M-40 560 L1120 400", 34], ["M-40 1420 L1120 1260", 44], ["M-40 1700 L1120 1640", 30], ["M560 -40 L610 760", 26]];
const PINO = 426;
function Seis({ f }: { f: number }) {
  const i0 = C.seis, o = t01(f, i0 + 6, 12);
  const ls = ["Há quanto tempo", "você desvia do", "mesmo buraco?"].flatMap((tx, i) => linha(tx, CX, 272 + i * 122, 112).map((l, j) => { const t = sai(t01(f, [359, 363, 367][i] + j * 0.8, 10)); return { ...l, y: l.y + (1 - t) * 50, o: t }; }));
  const t = mola(t01(f, PINO, 26)), lg = mola(t01(f, PINO + 22, 22));
  const a = t * 190, ponta = CY + mix(112, 332, t);
  const pulso = t01(f, PINO + 6, 26);
  return <>
    <g opacity={o}>{RUAS.map(([d, w], i) => <path key={i} d={d} stroke="#FFFFFF" strokeWidth={w} fill="none" />)}</g>
    <Letras ls={ls} cor={NV} />
    {f >= PINO && <>
      <ellipse cx={CX} cy={1236} rx={(92 * lim(t)).toFixed(1)} ry={(20 * lim(t)).toFixed(1)} fill={NV} opacity={0.16} />
      {pulso < 1 && <ellipse cx={CX} cy={1236} rx={(60 + 330 * sai(pulso)).toFixed(1)} ry={(14 + 76 * sai(pulso)).toFixed(1)} fill="none" stroke={AZ} strokeWidth={8} opacity={0.5 * (1 - pulso)} />}
      <path d={`M${CX} ${ponta.toFixed(1)} C ${CX - 0.21 * a} ${(CY + 1.21 * a).toFixed(1)} ${CX - a} ${(CY + 0.79 * a).toFixed(1)} ${CX - a} ${CY} A ${a} ${a} 0 0 1 ${CX + a} ${CY} C ${CX + a} ${(CY + 0.79 * a).toFixed(1)} ${CX + 0.21 * a} ${(CY + 1.21 * a).toFixed(1)} ${CX} ${ponta.toFixed(1)}Z`} fill={AZ} />
    </>}
    <g transform={`translate(${CX} 1480) scale(${(lg * 0.9).toFixed(4)}) translate(-192 -56.5)`} opacity={lim(lg * 2)}>{logo.map((p, i) => <path key={i} d={p.d} fill={p.fill} fillRule={p.r as "evenodd" | undefined} />)}</g>
  </>;
}

// A animacao foi desenhada no tempo de will/vozes/final.mp3. MAPA leva o frame da fala usada
// (will/vozes/site-real-v4.mp3) para esse tempo: [frame da fala usada, frame do desenho], palavra a palavra.
const MAPA: [number, number][] = [[0.0, 0.0], [3.6, 0.0], [7.2, 7.3], [8.4, 10.8], [11.4, 12.5], [11.8, 12.5], [13.2, 13.9], [29.4, 27.5], [29.8, 27.5], [31.2, 28.9], [34.2, 31.0], [36.7, 31.0], [38.4, 32.7], [45.6, 38.3], [46.8, 39.7], [53.4, 46.0], [54.7, 46.0], [56.4, 47.7], [67.8, 64.1], [75.6, 64.1], [84.0, 72.5], [87.0, 76.3], [88.2, 77.7], [97.2, 87.8], [98.5, 87.8], [100.2, 89.5], [109.8, 105.9], [115.8, 112.1], [118.8, 119.5], [119.3, 119.5], [120.0, 120.1], [137.4, 144.5], [140.8, 144.5], [150.6, 154.3], [153.6, 158.1], [153.7, 158.1], [155.4, 159.9], [169.8, 180.1], [172.3, 180.1], [177.6, 185.3], [184.2, 191.9], [186.0, 194.7], [189.6, 197.5], [191.1, 197.5], [193.2, 199.6], [199.2, 203.4], [200.4, 205.5], [217.8, 226.4], [224.1, 226.4], [230.4, 232.7], [233.4, 236.8], [234.6, 238.2], [249.6, 255.7], [261.4, 255.7], [262.8, 257.0], [269.4, 262.6], [269.5, 262.6], [271.2, 264.4], [284.4, 276.5], [285.1, 276.5], [286.8, 278.3], [297.0, 292.9], [306.9, 292.9], [311.4, 297.4], [314.4, 301.6], [315.6, 303.0], [321.6, 308.2], [321.7, 308.2], [323.4, 310.0], [330.6, 317.6], [332.9, 317.6], [335.4, 320.1], [339.0, 325.7], [340.8, 330.2], [354.0, 350.7], [360.0, 350.7], [368.4, 359.1], [370.2, 363.6], [373.9, 363.6], [375.6, 365.4], [384.6, 373.7], [387.1, 373.7], [388.8, 375.5], [397.8, 385.2], [398.2, 385.2], [399.6, 386.6], [405.6, 392.5], [406.8, 395.3], [418.8, 408.2], [418.9, 408.2], [420.6, 409.9], [423.6, 412.4], [428.2, 412.4], [429.6, 413.8], [440.4, 422.9], [441.6, 424.6], [454.8, 448.6]];
const desenho = (n: number) => {
  const i = MAPA.findIndex(([a]) => a > n);
  if (i < 0) return n - MAPA[MAPA.length - 1][0] + MAPA[MAPA.length - 1][1];
  const [a0, b0] = MAPA[i - 1], [a1, b1] = MAPA[i];
  return b0 + ((n - a0) / (a1 - a0)) * (b1 - b0);
};
export const DUR = 498;
export function Filme() {
  const f = desenho(useCurrentFrame());
  const nasce = mola(t01(f, QUEDA - 1, 34));
  const pulo = [C.dois, C.tres, C.quatro, C.cinco, C.seis].reduce((a, c) => a + 0.16 * Math.sin(t01(f, c - 12, 16) * Math.PI), 0); // incha ao engolir
  const pino = meio(t01(f, PINO - 8, 14));
  const abalo = f >= QUEDA ? Math.exp(-(f - QUEDA) / 5) * 22 : 0;
  const quando = (a: number, b: number) => f >= a - 6 && f < b + 14;
  return (
    <AbsoluteFill style={{ background: AZ }}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920">
        <g transform={`translate(${(abalo * Math.sin(f * 2.7)).toFixed(2)} ${(abalo * Math.cos(f * 3.4)).toFixed(2)})`}>
          <rect x={-60} y={-60} width={1200} height={2040} fill={AZ} />
          {quando(C.dois, C.tres) && <Fundo f={f} ini={C.dois} cor={CL} />}
          {quando(C.tres, C.quatro) && <Fundo f={f} ini={C.tres} cor={AZ} />}
          {quando(C.quatro, C.cinco) && <Fundo f={f} ini={C.quatro} cor={CL} />}
          {f >= C.cinco - 6 && f < C.seis + 14 && <Fundo f={f} ini={C.cinco} cor={AS} />}
          {f >= C.seis - 6 && <Fundo f={f} ini={C.seis} cor="#E4EAF6" />}
          {f >= C.quatro - 2 && f < C.cinco + 2 && <Quatro f={f} />}
          {f >= C.cinco - 4 && f < C.seis + 2 && <Cinco f={f} />}
          {f >= C.seis && <Seis f={f} />}
          <Buraco k={nasce * (1 + pulo) * mix(1, 0.68, pino)} rach={lim(nasce) * (1 - pino)} cor={f > C.cinco && f < C.seis ? "#161C2C" : "#0A1230"} />
          <Lascas f={f} ini={QUEDA} cor="#0A1230" />
          {f >= C.cinco && f < C.seis + 6 && <Carros f={f} />}
          {f < C.dois + 2 && <Um f={f} />}
          {f >= C.dois && f < C.tres + 2 && <Dois f={f} />}
          {f >= C.tres && f < C.quatro + 2 && <Tres f={f} />}
        </g>
      </svg>
    </AbsoluteFill>
  );
}

registerRoot(() => <Composition id="buraco" component={Filme} width={1080} height={1920} fps={FPS} durationInFrames={DUR} />);
