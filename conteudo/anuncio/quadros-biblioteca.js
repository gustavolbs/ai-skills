// Cole no Claude in Chrome (javascript_tool) numa busca da Biblioteca de Anúncios.
// show(i, tempos) cobre a página com os quadros do vídeo i nos tempos dados. Depois, tire um screenshot.
// Não baixa nada: cria <video> novos com a mesma fonte e salta para cada tempo.
window.VS = [...document.querySelectorAll('video')];
window.show = async (i, times) => {
  document.querySelectorAll('.cl-grid').forEach(e => e.remove());
  const g = document.createElement('div');
  g.className = 'cl-grid';
  g.style.cssText = 'position:fixed;inset:0;z-index:2147483647;background:#fff;display:grid;grid-template-columns:repeat(' + times.length + ',1fr);gap:4px;padding:4px';
  document.body.appendChild(g);
  const src = VS[i].currentSrc || VS[i].src;
  for (const t of times) {
    const v = document.createElement('video');
    v.src = src; v.muted = true; v.style.cssText = 'width:100%;height:auto';
    const w = document.createElement('div');
    const l = document.createElement('div');
    l.textContent = t + 's'; l.style.cssText = 'font:bold 14px sans-serif';
    w.appendChild(l); w.appendChild(v); g.appendChild(w);
    await new Promise(r => {
      v.addEventListener('loadedmetadata', () => { v.currentTime = t; }, { once: true });
      v.addEventListener('seeked', r, { once: true });
      setTimeout(r, 6000);
    });
  }
  return VS.length + ' videos, durs ' + VS.map(v => Math.round(v.duration)).join(',');
};
// Exemplo: await show(0, [0, 1.5, 3, 5, 8, 12, 16, 20])
// Para fechar: document.querySelectorAll('.cl-grid').forEach(e => e.remove())
