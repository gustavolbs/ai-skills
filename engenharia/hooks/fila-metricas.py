#!/usr/bin/env python3
"""fila-metricas.py add <arquivo.jsonl> <ticket> <fase> <inicio|fim> [t] | dur <arquivo.jsonl> <ticket> <fase> <segundos> [t] | report <arquivo.jsonl>
Fases: setup, admissao, dev, gate, gate:<passo>, revisao (automaticas) e integracao, qa, correcao (orquestrador).
add grava inicio/fim; dur grava um evento com duracao propria. t = epoch opcional (padrao: agora). report mostra o gargalo."""
import json, sys, time, collections, statistics
def _w(path, rec):
    open(path, 'a').write(json.dumps(rec) + '\n')
def add(path, key, fase, ev, t=None):
    _w(path, {'t': int(t if t is not None else time.time()), 'k': key, 'f': fase, 'e': ev})
def dur(path, key, fase, secs, t=None):
    _w(path, {'t': int(t if t is not None else time.time()), 'k': key, 'f': fase, 'e': 'dur', 'd': int(float(secs))})
def report(path):
    open_ev, durs, ts = {}, collections.defaultdict(list), []
    for l in open(path):
        try: r = json.loads(l); k = (r['k'], r['f']); ts.append(r['t'])
        except (ValueError, KeyError): continue
        if r['e'] == 'inicio': open_ev[k] = r['t']
        elif r['e'] == 'dur': durs[r['f']].append((r['k'], r.get('d', 0)))
        elif k in open_ev: durs[r['f']].append((r['k'], r['t'] - open_ev.pop(k)))
    m = lambda s: '%dm' % round(s / 60)
    def rows_of(names):
        rows = []
        for f in names:
            v = durs[f]; xs = [d for _, d in v]; worst = max(v, key=lambda x: x[1])
            rows.append((sum(xs), f, len(xs), statistics.mean(xs), statistics.median(xs), worst))
        return sorted(rows, reverse=True)
    def table(title, rows):
        print('%-12s %5s %8s %8s %8s  pior' % (title, 'n', 'total', 'media', 'mediana'))
        for tot, f, n, mean, med, w in rows:
            print('%-12s %5d %8s %8s %8s  %s %s' % (f, n, m(tot), m(mean), m(med), w[0], m(w[1])))
    is_gate = lambda f: f.startswith(('gate:', 'gate-rapido:'))
    rows = rows_of([f for f in durs if not is_gate(f)])
    table('fase', rows)
    if rows: print('GARGALO: %s (%s no total)' % (rows[0][1], m(rows[0][0])))
    g = rows_of([f for f in durs if is_gate(f)])
    if g: print(); table('gate por passo', g)
    if ts: print('TEMPO TOTAL (1o ao ultimo evento): %s' % m(max(ts) - min(ts)))
    for k, t in open_ev.items(): print('ABERTO: %s %s desde %s' % (k[0], k[1], time.strftime('%H:%M', time.localtime(t))))

if __name__ == '__main__':
    a = sys.argv
    if len(a) in (6, 7) and a[1] == 'add': add(a[2], a[3], a[4], a[5], *a[6:])
    elif len(a) in (6, 7) and a[1] == 'dur': dur(a[2], a[3], a[4], a[5], *a[6:])
    elif len(a) == 3 and a[1] == 'report': report(a[2])
    else: sys.exit(__doc__)
