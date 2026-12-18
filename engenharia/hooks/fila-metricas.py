#!/usr/bin/env python3
"""fila-metricas.py add <arquivo.jsonl> <ticket> <fase> <inicio|fim> | report <arquivo.jsonl>
Fases: espera-base, dev, gate, revisao, integracao, qa, correcao. Grava eventos (UTC); report mostra o gargalo."""
import json, sys, time, collections, statistics

def add(path, key, fase, ev):
    open(path, 'a').write(json.dumps({'t': int(time.time()), 'k': key, 'f': fase, 'e': ev}) + '\n')

def report(path):
    open_ev, durs = {}, collections.defaultdict(list)
    for l in open(path):
        r = json.loads(l)
        k = (r['k'], r['f'])
        if r['e'] == 'inicio': open_ev[k] = r['t']
        elif k in open_ev: durs[r['f']].append((r['k'], r['t'] - open_ev.pop(k)))
    m = lambda s: '%dm' % round(s / 60)
    print('%-12s %5s %8s %8s %8s  pior' % ('fase', 'n', 'total', 'media', 'mediana'))
    rows = []
    for f, v in durs.items():
        xs = [d for _, d in v]; worst = max(v, key=lambda x: x[1])
        rows.append((sum(xs), f, len(xs), statistics.mean(xs), statistics.median(xs), worst))
    for tot, f, n, mean, med, w in sorted(rows, reverse=True):
        print('%-12s %5d %8s %8s %8s  %s %s' % (f, n, m(tot), m(mean), m(med), w[0], m(w[1])))
    if rows: print('GARGALO: %s (%s no total)' % (max(rows)[1], m(max(rows)[0])))
    for k, t in open_ev.items(): print('ABERTO: %s %s desde %s' % (k[0], k[1], time.strftime('%H:%M', time.localtime(t))))

if __name__ == '__main__':
    a = sys.argv
    if len(a) == 6 and a[1] == 'add': add(a[2], a[3], a[4], a[5])
    elif len(a) == 3 and a[1] == 'report': report(a[2])
    else: sys.exit(__doc__)
