// Imita o minimo do Raea para conferir o video no navegador. Nao faz parte do video.
import { createContext, useContext } from "react";
import { createRoot } from "react-dom/client";
import { flushSync } from "react-dom";
const Q = createContext(0);
export const useCurrentFrame = () => useContext(Q);
export const AbsoluteFill = ({ style, children }: any) => <div style={{ position: "absolute", inset: 0, ...style }}>{children}</div>;
export const Composition = (_: any) => null;
export function registerRoot(R: any) {
  const p = R().props, root = createRoot(document.getElementById("r")!);
  (window as any).info = { n: p.durationInFrames, fps: p.fps };
  (window as any).quadro = (f: number) => flushSync(() => root.render(<Q.Provider value={f}><p.component /></Q.Provider>));
}
