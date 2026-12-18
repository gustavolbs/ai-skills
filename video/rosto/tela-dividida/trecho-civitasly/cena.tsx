// Trecho de 10 s: Tela dividida com o roteiro "O cliente que sumiu" (Civitasly), primeiras frases.
// Lógica: ../TEMPLATE.md. Escolhas e motivos: ESCOLHAS.md. Fotos: LICENCAS.md.
// 1080x1920, 30 qps, 300 quadros. Sem voz (não há fala gravada deste roteiro): o tempo das frases é estimado.
import { AbsoluteFill, Composition, Img, Video, interpolate, registerRoot, staticFile, useCurrentFrame } from "raea";
import { loadFont } from "raea/text";

loadFont("DM Sans");

// tokens do app (deedscope/apps/mobile/lib/theme.ts)
const FUNDO = "#f2f2f0", TINTA = "#1c1c1a", CARTAO = "#fafaf8", VERDE = "#007a52", VERDE_CLARO = "#e3f2ea", AMARELO = "#f2c14e", CINZA = "#8a8a85";
const W = 1080, H = 960; // metade de cima
const c = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// foto cobrindo a metade, com empurrão lento; fx/fy = ponto de foco (0..1)
const Foto = ({ src, w, h, f0, f1, fx = 0.5, fy = 0.5 }: { src: string; w: number; h: number; f0: number; f1: number; fx?: number; fy?: number }) => {
  const f = useCurrentFrame();
  const s = Math.max(W / w, H / h) * interpolate(f, [f0, f1], [1, 1.04], c);
  const iw = w * s, ih = h * s;
  return <Img src={staticFile(src)} style={{ position: "absolute", width: iw, height: ih, left: (W - iw) * fx, top: (H - ih) * fy }} />;
};

const Titulo = () => {
  const f = useCurrentFrame();
  return (
    <div style={{ position: "absolute", left: 0, width: W, top: 260, display: "flex", justifyContent: "center" }}>
      <div style={{
        background: VERDE, color: "#fff", fontFamily: "DM Sans", fontWeight: 800, fontSize: 64, padding: "14px 34px", borderRadius: 16,
        transform: `scaleX(${interpolate(f, [0, 4], [0.9, 1], c)})`, opacity: interpolate(f, [0, 3], [0, 1], c),
      }}>O cliente que sumiu</div>
    </div>
  );
};

// dado da abertura em movimento: o dia prometido, circulado
const Segunda = ({ f0 }: { f0: number }) => {
  const f = useCurrentFrame() - f0;
  const dias = ["SEG", "TER", "QUA", "QUI", "SEX"];
  const volta = 2 * Math.PI * Math.sqrt((420 ** 2 + 125 ** 2) / 2); // perímetro aproximado da elipse
  return (
    <AbsoluteFill style={{ width: W, height: H, background: FUNDO }}>
      <div style={{ position: "absolute", top: 270, left: 0, width: W, display: "flex", justifyContent: "center", gap: 24 }}>
        {dias.map((d, i) => (
          <div key={d} style={{
            fontFamily: "DM Sans", fontWeight: 700, fontSize: 52, padding: "8px 18px", borderRadius: 12,
            color: i === 0 ? "#fff" : CINZA, background: i === 0 ? VERDE : "transparent",
          }}>{d}</div>
        ))}
      </div>
      <div style={{
        position: "absolute", top: 440, left: 0, width: W, textAlign: "center", fontFamily: "DM Sans", fontWeight: 800, fontSize: 150, color: TINTA,
        letterSpacing: -4, transform: `scale(${interpolate(f, [0, 3], [1.08, 1], c)})`,
      }}>SEGUNDA</div>
      <svg style={{ position: "absolute", left: 90, top: 395 }} width={900} height={300} viewBox="0 0 900 300">
        <ellipse cx={450} cy={150} rx={420} ry={125} fill="none" stroke={AMARELO} strokeWidth={12} strokeLinecap="round"
          strokeDasharray={volta} strokeDashoffset={volta * interpolate(f, [3, 14], [1, 0], c)} transform="rotate(-3 450 150)" />
      </svg>
    </AbsoluteFill>
  );
};

// "um nome": lista de contatos fictícios; um nome acende
const Nomes = ({ f0 }: { f0: number }) => {
  const f = useCurrentFrame() - f0;
  const nomes = [["AL", "Ana Lima"], ["BC", "Bruno Costa"], ["CM", "Carla Mendes"], ["DR", "Diego Rocha"], ["EP", "Elisa Prado"]];
  const sobe = interpolate(f, [0, 8], [60, 0], c);
  const acende = interpolate(f, [8, 11], [0, 1], c);
  return (
    <AbsoluteFill style={{ width: W, height: H, background: FUNDO, overflow: "hidden" }}>
      <div style={{ position: "absolute", left: 110, width: 860, top: 236 + sobe, background: CARTAO, borderRadius: 32, padding: "18px 0", boxShadow: "0 10px 30px rgba(0,0,0,0.08)" }}>
        {nomes.map(([ini, nome], i) => {
          const luz = i === 2 ? acende : 0;
          return (
            <div key={nome} style={{ display: "flex", alignItems: "center", gap: 28, padding: "18px 36px", background: `rgba(227,242,234,${luz})` }}>
              <div style={{ width: 84, height: 84, borderRadius: 42, background: VERDE_CLARO, color: VERDE, fontFamily: "DM Sans", fontWeight: 700, fontSize: 40, display: "flex", alignItems: "center", justifyContent: "center" }}>{ini}</div>
              <div style={{ fontFamily: "DM Sans", fontWeight: i === 2 ? 800 : 600, fontSize: 52, color: i === 2 && luz > 0.5 ? VERDE : TINTA }}>{nome}</div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// legenda sobre a divisa: [início, fim, texto, palavra em destaque]
const FALA: [number, number, string, string?][] = [
  [0, 18, "O cliente"], [18, 36, "adorou", "adorou"], [36, 69, "o apartamento"],
  [69, 87, "prometeu"], [87, 105, "dar uma resposta", "resposta"],
  // 105-141: "na segunda-feira" fica só na prova (um canal por informação)
  [141, 180, "e desapareceu", "desapareceu"],
  [180, 198, "Se você"], [198, 222, "é corretor", "corretor"],
  [222, 246, "provavelmente"], [246, 264, "já pensou"], [264, 300, "em um nome", "nome"],
];

const Legenda = () => {
  const f = useCurrentFrame();
  const l = FALA.find(([a, b]) => f >= a && f < b);
  if (!l) return null;
  const [a, , txt, hl] = l;
  return (
    <div style={{ position: "absolute", left: 0, width: W, top: 912, display: "flex", justifyContent: "center" }}>
      <div style={{
        background: CARTAO, borderRadius: 20, padding: "10px 30px", fontFamily: "DM Sans", fontWeight: 700, fontSize: 60, color: TINTA,
        boxShadow: "0 6px 18px rgba(0,0,0,0.12)", transform: `scale(${interpolate(f, [a, a + 3], [0.94, 1], c)})`,
      }}>
        {txt.split(" ").map((p, i) => <span key={i} style={{ color: p === hl ? VERDE : TINTA }}>{(i ? " " : "") + p}</span>)}
      </div>
    </div>
  );
};

const Prova = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ width: W, height: H, overflow: "hidden", background: FUNDO }}>
      {f < 69 && <Foto src="sala.jpg" w={1920} h={1280} f0={0} f1={69} fx={0.45} />}
      {f >= 69 && f < 105 && <Foto src="mao.jpg" w={1920} h={1729} f0={69} f1={105} fx={0.4} fy={0.55} />}
      {f >= 105 && f < 141 && <Segunda f0={105} />}
      {f >= 141 && f < 180 && <Foto src="vazia.jpg" w={1920} h={1281} f0={141} f1={180} fx={0.35} />}
      {f >= 180 && f < 222 && <Foto src="chave.jpg" w={1851} h={1095} f0={180} f1={222} fx={0.55} />}
      {f >= 222 && f < 264 && <Foto src="celular.jpg" w={1920} h={1280} f0={222} f1={264} fx={0.3} />}
      {f >= 264 && <Nomes f0={264} />}
      {f < 69 && <Titulo />}
    </AbsoluteFill>
  );
};

const Trecho = () => (
  <AbsoluteFill style={{ background: FUNDO }}>
    <Video src={staticFile("marina.mp4")} style={{ position: "absolute", left: 0, top: 960, width: 1080, height: 960 }} />
    <Prova />
    <Legenda />
  </AbsoluteFill>
);

registerRoot(() => <Composition id="trecho" component={Trecho} width={1080} height={1920} fps={30} durationInFrames={300} />);
