#!/usr/bin/env python3
"""Portao de "pronto" por repo. Roda os portoes de .claude/done.json e grava um selo preso a arvore de trabalho.

  fluxo_done.py run [raiz]      roda os passos (para no 1o que falha), confere as evidencias, grava o selo
  fluxo_done.py check [raiz]    exit 0 so se o selo existe, passou e bate com a arvore atual
  fluxo_done.py status [raiz]   mostra o ultimo resultado

done.json (em <raiz>/.claude/done.json, ou na checkout principal se o worktree nao tem):
  {"env": {"X": "1"},
   "steps": [{"id": "lint", "cmd": "pnpm lint", "timeout": 900, "if": "regex nos arquivos mudados"}],
   "evidence": {"dir": ".claude/evidence", "viewports": ["desktop", "mobile"], "if": "regex de UI", "cmd": "..."},
   "cleanup": ["cmd que apaga banco/restos do slot; roda sempre ao fim do run"]}
Evidencia: .claude/feature.json {"screens": [{"role": "citizen", "path": "/"}]} lista o que a feature toca;
o passo evidence.cmd gera <dir>/<role>__<viewport>__<slug>.png para cada tela x viewport.
O selo vale so para a arvore exata em que passou: qualquer edicao depois invalida.
"""
from concurrent.futures import ThreadPoolExecutor
import fcntl, hashlib, hmac, json, os, re, shlex, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
KEY_FILE = os.path.join(HERE, '..', 'state', 'done-key')
SELF = os.path.abspath(__file__)


SLOTS_FILE = os.path.join(HERE, '..', 'state', 'slots.json')
MAX_SLOTS = 100  # portas 3300..5319; abaixo do 5432 (Postgres da producao)


def slot_for(root):
    """Slot estavel (0..9) por checkout/worktree. Sessoes paralelas no mesmo repo nao dividem porta nem banco:
    PORT_BASE = 3300 + 20*slot, e o done.json usa $SLOT/$PORT_BASE. Slot de worktree apagado volta para o pool."""
    root = os.path.realpath(root)
    os.makedirs(os.path.dirname(SLOTS_FILE), exist_ok=True)
    with open(SLOTS_FILE + '.lock', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        try:
            data = json.load(open(SLOTS_FILE))
        except (OSError, ValueError):
            data = {}
        data = {k: v for k, v in data.items() if os.path.isdir(k)}
        if root not in data:
            used = set(data.values())
            free = [i for i in range(MAX_SLOTS) if i not in used]
            if not free:
                raise SystemExit('sem slot livre: %d worktrees ativos (apague worktrees concluidos)' % MAX_SLOTS)
            data[root] = free[0]
        json.dump(data, open(SLOTS_FILE, 'w'))
        return data[root]


HEAVY = int(os.environ.get('FLUXO_HEAVY', str(max(2, (os.cpu_count() or 8) // 4))))


MEM_MAX = os.environ.get('FLUXO_MEM_MAX', '16G')  # teto de RAM por passo (cgroup): o passo morre, a maquina nao


def _cap(cmd):
    """Sem teto de contagem de tarefas/workers: o consumo e limitado pelo slice fila-heavy (CPU/RAM globais)."""
    return cmd
def _cpu_wrap():
    """Limita a CPU de cada passo a 50%% dos nucleos (cgroup via systemd-run). Evita load 35 em 24 nucleos.
    Sem systemd-run funcional, nao limita (shortcut: so nice)."""
    q = '%d%%' % max(100, (os.cpu_count() or 4) * 100 // 2)
    try:
        if subprocess.run(['systemd-run', '--user', '--scope', '-q', '--slice=fila-heavy.slice', '-p', 'MemoryMax=' + MEM_MAX, '-p', 'MemorySwapMax=0', 'true'], capture_output=True, timeout=10).returncode == 0:
            return 'systemd-run --user --scope -q --slice=fila-heavy.slice -p MemoryMax=%s -p MemorySwapMax=0 -- ' % MEM_MAX
    except Exception:
        pass
    return ''


CPU_WRAP = _cpu_wrap()


class heavy_slot:
    """Semaforo global entre worktrees: no maximo HEAVY passos pesados (lint, build, e2e...) ao mesmo tempo na maquina.
    Passo com "heavy": false nao espera."""
    def __init__(self, on=True):
        self.on, self.fh = on, None

    def __enter__(self):
        if not self.on:
            return self
        os.makedirs(os.path.dirname(SLOTS_FILE), exist_ok=True)
        while not self.fh:
            for i in range(HEAVY):
                fh = open(os.path.join(os.path.dirname(SLOTS_FILE), 'heavy-%d.lock' % i), 'w')
                try:
                    fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    self.fh = fh
                    break
                except OSError:
                    fh.close()
            else:
                time.sleep(3)
        return self

    def __exit__(self, *a):
        if self.fh:
            self.fh.close()


def _apply_env(env, items):
    """Aplica items no env (valores aceitam $VAR e $((..)); '' remove a variavel). Muda e devolve env."""
    for k, v in (items or {}).items():
        v = str(v)
        if '$' in v:
            r = subprocess.run(['bash', '-c', 'eval "printf %s \\"$1\\""', '_', v], env=env, capture_output=True, text=True)
            v = r.stdout if r.returncode == 0 else v
        if v == '':
            env.pop(k, None)  # '' means unset: expo rejects CI='' (GetEnv.NoBoolean)
            continue
        env[k] = v
    return env
def build_env(root, cfg):
    """Ambiente dos passos: SLOT e PORT_BASE + env do done.json (valores aceitam $VAR e $((PORT_BASE+1)))."""
    slot = slot_for(root)
    env = dict(os.environ, SLOT=str(slot), PORT_BASE=str(3300 + 20 * slot), )
    return _apply_env(env, cfg.get('env'))


def git(root, *args):
    return subprocess.run(['git', '-C', root, *args], capture_output=True, text=True).stdout


def toplevel(path):
    path = os.path.abspath(path or '.')
    d = path if os.path.isdir(path) else os.path.dirname(path)
    out = subprocess.run(['git', '-C', d, 'rev-parse', '--show-toplevel'], capture_output=True, text=True).stdout.strip()
    return out or None


def find_cfg(root):
    # checkout principal primeiro: e a fonte da verdade; copias nos worktrees ficam velhas
    common = git(root, 'rev-parse', '--path-format=absolute', '--git-common-dir').strip()
    main = os.path.dirname(common) if common else ''
    for p in ([os.path.join(main, '.claude', 'done.json')] if main else []) + [os.path.join(root, '.claude', 'done.json')]:
        if os.path.exists(p):
            return p
    return None


def has_cfg(root):
    return bool(root and find_cfg(root))


def secret():
    try:
        return open(KEY_FILE, 'rb').read()
    except OSError:
        key = os.urandom(32)
        os.makedirs(os.path.dirname(KEY_FILE), exist_ok=True)
        with open(KEY_FILE, 'wb') as f:
            f.write(key)
        return key


def base_ref(root):
    """merge-base de HEAD com main/master (o ponto de onde a feature saiu), ou None."""
    for b in ('origin/main', 'main', 'origin/master', 'master'):
        r = subprocess.run(['git', '-C', root, 'merge-base', 'HEAD', b], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    return None


def tree_hash(root):
    """Hash do conteudo da feature: cada arquivo que difere da base (ou e novo), por caminho e conteudo.
    Nao muda ao dar commit nem ao reordenar commits. Ignora .claude/ (estado e evidencias)."""
    ex = ['--', '.', ':(exclude).claude']
    base = base_ref(root) or 'HEAD'
    names = set(git(root, 'diff', '--name-only', base, *ex).splitlines())
    names |= set(git(root, 'ls-files', '-o', '--exclude-standard', *ex).splitlines())
    h = hashlib.sha256(base.encode())
    for f in sorted(names):
        h.update(f.encode() + b'\0')
        try:
            h.update(hashlib.sha256(open(os.path.join(root, f), 'rb').read()).digest())
        except OSError:
            h.update(b'DEL')
    return h.hexdigest()


def ticket_base(root):
    """Base do ticket (branch de onde a lane partiu), de FLUXO_BASE ou .claude/state/base. None = sem base: escopo full."""
    b = os.environ.get('FLUXO_BASE', '').strip()
    if not b:
        try:
            b = open(os.path.join(root, '.claude', 'state', 'base')).read().strip()
        except OSError:
            return None
    ok = b and subprocess.run(['git', '-C', root, 'rev-parse', '--verify', '-q', b], capture_output=True).returncode == 0
    return b if ok else None


def scope_for(root, cfg, base, changed):
    """'ticket' = so os fluxos tocados; 'full' = regressao inteira (integracao, mudanca de risco, sem base, FLUXO_FULL=1)."""
    br = git(root, 'rev-parse', '--abbrev-ref', 'HEAD').strip()
    risky = [f for f in changed if cfg.get('full_if') and re.search(cfg['full_if'], f)]
    if not base or br.startswith('integration/') or os.environ.get('FLUXO_FULL') == '1' or risky:
        return 'full', (risky[:3] if risky else [])
    return 'ticket', []


def changed_files(root, base=None):
    names = set(git(root, 'diff', '--name-only', 'HEAD').splitlines())
    names |= set(git(root, 'ls-files', '-o', '--exclude-standard').splitlines())
    if base:
        names |= set(git(root, 'diff', '--name-only', base + '...HEAD').splitlines())
        return sorted(n for n in names if n and not n.startswith('.claude/'))
    for base in ('origin/main', 'main', 'origin/master', 'master'):
        if subprocess.run(['git', '-C', root, 'rev-parse', '--verify', '-q', base], capture_output=True).returncode == 0:
            names |= set(git(root, 'diff', '--name-only', base + '...HEAD').splitlines())
            break
    return sorted(n for n in names if n and not n.startswith('.claude/'))


def sign(payload):
    return hmac.new(secret(), json.dumps(payload, sort_keys=True).encode(), hashlib.sha256).hexdigest()


def state_dir(root):
    d = os.path.join(root, '.claude', 'state')
    os.makedirs(d, exist_ok=True)
    ex = git(root, 'rev-parse', '--git-path', 'info/exclude').strip()
    ex = ex if os.path.isabs(ex) else os.path.join(root, ex)
    try:
        cur = open(ex).read() if os.path.exists(ex) else ''
        add = [l for l in ('/.claude/state/', '/.claude/evidence/', '/.claude/feature.json') if l not in cur]
        if add:
            os.makedirs(os.path.dirname(ex), exist_ok=True)
            with open(ex, 'a') as f:
                f.write(('' if cur.endswith('\n') or not cur else '\n') + '\n'.join(add) + '\n')
    except OSError:
        pass
    return d


def slug(path):
    return re.sub(r'\W+', '-', path).strip('-') or 'home'


def expected_evidence(root, ev, changed):
    """Lista de arquivos de evidencia esperados, ou (None, motivo) se a feature.json falta/invalida."""
    if not ev or not any(re.search(ev.get('if', r'\.(tsx|jsx|css|scss|vue|svelte)$'), f) for f in changed):
        return [], None
    try:
        feat = json.load(open(os.path.join(root, '.claude', 'feature.json')))
        screens = feat['screens']
        assert screens and all(s.get('role') and s.get('path') for s in screens)
    except Exception:
        return None, ('mexeu em UI e falta .claude/feature.json: {"screens":[{"role":"<papel que a feature toca>","path":"/rota"}]} '
                      'com uma tela por papel afetado (o plano aprovado lista os papeis)')
    d = os.path.join(root, ev.get('dir', '.claude/evidence'))
    return [os.path.join(d, '%s__%s__%s.png' % (s['role'], vp, slug(s['path'])))
            for s in screens for vp in ev.get('viewports', ['desktop', 'mobile'])], None


def tail(text, n=45):
    """Linhas que dizem o que quebrou (FAIL, error, ✗...) primeiro, depois o fim da saida."""
    lines = text.rstrip().splitlines()
    pat = re.compile(r'\b(FAIL|FAILED|ERROR|Error|error TS|✗|✕|×|AssertionError|expected)\b|^\s+\d+:\d+\s+error')
    hits, seen = [], set()
    for l in lines:
        k = re.sub(r'^[\w@/.-]+:[\w-]+:\s*', '', l).strip()
        if pat.search(l) and k not in seen:
            seen.add(k)
            hits.append(l[:220])
    head = '\n'.join(hits[:25])
    return (head + '\n--- fim da saida ---\n' if head else '') + '\n'.join(l[:220] for l in lines[-12:])


def _log_gate(root, steps, only, total):
    """Cronometro por passo em <checkout principal>/.claude/state/metricas.jsonl. Falha em silencio."""
    try:
        common = git(root, 'rev-parse', '--git-common-dir').strip()
        common = common if os.path.isabs(common) else os.path.join(root, common)
        main = os.path.dirname(os.path.realpath(common))
        b = os.path.basename(root.rstrip('/'))
        key = 'integracao' if '-integration-' in b else (b[len(os.path.basename(main)) + 1:] if b.startswith(os.path.basename(main) + '-') else b)
        pre = 'gate-rapido' if only else 'gate'
        p = os.path.join(main, '.claude', 'state', 'metricas.jsonl')
        os.makedirs(os.path.dirname(p), exist_ok=True)
        now = int(time.time())
        with open(p, 'a') as f:
            for s in steps:
                if s.get('secs') is not None:
                    f.write(json.dumps({'t': now, 'k': key, 'f': '%s:%s' % (pre, s['id']), 'e': 'dur', 'd': int(s['secs'])}) + '\n')
            f.write(json.dumps({'t': now, 'k': key, 'f': pre, 'e': 'dur', 'd': int(total)}) + '\n')
    except Exception:
        pass


def exec_step(s, root, env, log):
    """Roda 1 passo (1 retry em rc 137). Devolve (rc, outp, secs). Seguro em thread: so anexa em `log`."""
    env = _apply_env(dict(env), s.get('env'))  # env proprio do passo vence o global
    t0 = time.time()
    try:
        with heavy_slot(s.get('heavy', True)):
            t0 = time.time()
            p = subprocess.run(['bash', '-lc', 'exec ' + CPU_WRAP + 'nice -n 10 bash -c ' + shlex.quote(_cap(s['cmd']))], cwd=root, env=env, capture_output=True,
                               text=True, errors='replace', timeout=s.get('timeout', 900))
        rc, outp = p.returncode, (p.stdout or '') + (p.stderr or '')
    except subprocess.TimeoutExpired as e:
        rc, outp = 124, 'TIMEOUT apos %ss\n%s' % (s.get('timeout', 900), (e.stdout or b'').decode(errors='replace') if isinstance(e.stdout, bytes) else (e.stdout or ''))
    if rc in (137, -9) and not s.get('_retry'):
        # morto pelo teto de RAM do grupo (pico de outros passos ao mesmo tempo): repete 1 vez, nao reprova o ticket
        log.append('### %s (rc=%s) morto por RAM; repetindo 1 vez\n' % (s['id'], rc))
        s = dict(s, _retry=True)
        try:
            with heavy_slot(s.get('heavy', True)):
                t0 = time.time()
                p = subprocess.run(['bash', '-lc', 'exec ' + CPU_WRAP + 'nice -n 10 bash -c ' + shlex.quote(_cap(s['cmd']))], cwd=root, env=env, capture_output=True,
                                   text=True, errors='replace', timeout=s.get('timeout', 900))
            rc, outp = p.returncode, (p.stdout or '') + (p.stderr or '')
        except subprocess.TimeoutExpired as e:
            rc, outp = 124, 'TIMEOUT apos %ss' % s.get('timeout', 900)
    secs = round(time.time() - t0)
    return rc, outp, secs
def group_batches(todo):
    """Passos seguidos com o mesmo 'group' formam 1 lote (rodam juntos); sem group, lote de 1."""
    out = []
    for s in todo:
        if out and s.get('group') and out[-1][0].get('group') == s['group']:
            out[-1].append(s)
        else:
            out.append([s])
    return out
def prev_fails(sd):
    """Passos que falharam no ultimo `run` completo (selo reprovado)."""
    try:
        st = json.load(open(os.path.join(sd, 'done-stamp.json')))
    except Exception:
        return []
    return [] if st.get('passed') else [x['id'] for x in st.get('steps', []) if not x.get('ok') and not x.get('skipped')]


def fail_first(todo, fails):
    """O passo que falhou da ultima vez roda logo depois do install: se ainda quebra, reprova em minutos sem refazer os outros.
    Se passa, o resto roda e o selo continua cobrindo todos os passos (cada um 1 vez)."""
    first = [dict(x, group=None) for x in todo if x['id'] in fails]
    if not first:
        return todo
    rest = [x for x in todo if x['id'] not in fails]
    i = next((k + 1 for k, x in enumerate(rest) if x['id'] == 'install'), 0)
    print('falhou da ultima vez, roda primeiro: ' + ', '.join(x['id'] for x in first), flush=True)
    return rest[:i] + first + rest[i:]


def run(root, only=None):
    # only = lista de ids: rodada parcial (fila, integracao rolante). Nao gera selo nem evidencia.
    t_run = time.time()
    cfgp = find_cfg(root)
    if not cfgp:
        print('sem .claude/done.json neste repo')
        return 2
    cfg = json.load(open(cfgp))
    sd = state_dir(root)
    tbase = None if only else ticket_base(root)
    changed = changed_files(root, tbase)
    scope, risky = ('full', []) if only else scope_for(root, cfg, tbase, changed)
    if only:  # rapido = so o delta do ultimo merge (HEAD^1..HEAD): custo por ticket, nao cresce com a integracao
        changed = sorted(n for n in git(root, 'diff', '--name-only', 'HEAD^1', 'HEAD').splitlines() if n and not n.startswith('.claude/'))
    env = build_env(root, cfg)
    env['FLUXO_SCOPE'] = scope
    if tbase:
        env['FLUXO_BASE'] = tbase
    if not only:
        print('escopo: %s%s%s' % (scope, (' (base %s)' % tbase) if tbase else '', (' (risco: %s)' % ', '.join(risky)) if risky else ''), flush=True)
    steps, ok, fail_tail, log = [], True, '', []
    todo = list(cfg.get('steps', []))
    ev = cfg.get('evidence')
    exp, why = ([], '') if only else expected_evidence(root, ev, changed)
    if only:
        todo = [x for x in todo if x['id'] in only]
    if exp is None:
        steps.append({'id': 'evidence-plan', 'ok': False, 'secs': 0})
        ok, fail_tail = False, why
    elif exp:
        todo.append({'id': 'evidence', 'cmd': ev['cmd'], 'timeout': ev.get('timeout', 900), 'evidence': True})
    if not only:
        todo = fail_first(todo, prev_fails(sd))
    for batch in (group_batches(todo) if ok else []):
        run_now = []
        for s in batch:
            if s.get('if') and not any(re.search(s['if'], f) for f in changed):
                steps.append({'id': s['id'], 'skipped': True})
                continue
            if s.get('evidence'):
                for f in exp:
                    try:
                        os.remove(f)
                    except OSError:
                        pass
            if only:
                s = dict(s, cmd=s['cmd'].replace('origin/main', 'HEAD^1'))
            elif tbase and scope == 'ticket':
                s = dict(s, cmd=s['cmd'].replace('origin/main', tbase))
            run_now.append(s)
        logs = [[] for _ in run_now]
        if len(run_now) > 1:  # lote: todos juntos, cada um com seu timeout, log e retry; a falha de um nao mata os outros
            with ThreadPoolExecutor(len(run_now)) as ex:
                res = list(ex.map(lambda a: exec_step(a[0], root, env, a[1]), zip(run_now, logs)))
        else:
            res = [exec_step(s, root, env, lg) for s, lg in zip(run_now, logs)]
        for s, lg, (rc, outp, secs) in zip(run_now, logs, res):
            log.extend(lg)
            log.append('### %s (rc=%s, %ss)\n%s\n' % (s['id'], rc, secs, outp))
            steps.append({'id': s['id'], 'ok': rc == 0, 'rc': rc, 'secs': secs})
            if rc != 0:
                msg = 'passo "%s" falhou (rc=%s). Ultimas linhas:\n%s' % (s['id'], rc, tail(outp))
                fail_tail = (fail_tail + '\n' + msg) if fail_tail else msg
                ok = False
            elif s.get('evidence'):
                bad = [os.path.basename(f) for f in exp if not (os.path.exists(f) and os.path.getsize(f) > 3000)]
                if bad:
                    ok, fail_tail = False, 'evidencia ausente ou vazia (>3KB): ' + ', '.join(bad)
                    steps[-1]['ok'] = False
        if not ok:
            break
    for c in cfg.get('cleanup', []):  # sempre roda (passou ou falhou): apaga banco e restos do slot
        try:
            subprocess.run(['bash', '-lc', c], cwd=root, env=env, capture_output=True, timeout=120)
        except Exception:
            pass
    open(os.path.join(sd, 'done-last.log' if not only else 'quick-last.log'), 'w').write('\n'.join(log))
    _log_gate(root, steps, only, time.time() - t_run)
    if only:
        for x in steps:
            print('  %-18s %s' % (x['id'], 'pulado' if x.get('skipped') else ('ok %ss' % x['secs'] if x.get('ok') else 'FALHOU')))
        print('RAPIDO OK (sem selo): ' + ', '.join(only) if ok else 'RAPIDO FALHOU: ' + fail_tail)
        return 0 if ok else 1
    payload = {'tree': tree_hash(root), 'passed': ok, 'at': int(time.time()), 'steps': steps, 'scope': scope,
               'evidence': [os.path.relpath(f, root) for f in (exp or [])]}
    payload['sig'] = sign({k: payload[k] for k in ('tree', 'passed', 'at')})
    json.dump(payload, open(os.path.join(sd, 'done-stamp.json'), 'w'), indent=1)
    for s in steps:
        print('  %-18s %s' % (s['id'], 'pulado' if s.get('skipped') else ('ok %ss' % s['secs'] if s.get('ok') else 'FALHOU')))
    print('PRONTO: todos os portoes passaram nesta arvore.' if ok else 'NAO PRONTO: ' + fail_tail)
    if ok and payload['evidence']:
        print('Evidencias (mostre ao Gustavo e compare com o design aprovado):\n  ' + '\n  '.join(payload['evidence']))
    return 0 if ok else 1


def check(root):
    """(ok, motivo)."""
    try:
        st = json.load(open(os.path.join(root, '.claude', 'state', 'done-stamp.json')))
    except Exception:
        return False, 'nenhum selo: rode `python3 %s run` na raiz do repo' % SELF
    if not hmac.compare_digest(st.get('sig', ''), sign({k: st.get(k) for k in ('tree', 'passed', 'at')})):
        return False, 'selo invalido (nao foi gerado pelo `run`)'
    if st.get('tree') != tree_hash(root):
        return False, 'o codigo mudou depois do ultimo `run`: rode `python3 %s run` de novo' % SELF
    if not st.get('passed'):
        fails = [s['id'] for s in st.get('steps', []) if not s.get('ok') and not s.get('skipped')]
        return False, 'o ultimo `run` falhou em: %s. Veja .claude/state/done-last.log, corrija e rode de novo' % ', '.join(fails)
    return True, 'ok'


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'status'
    root = toplevel(sys.argv[2] if len(sys.argv) > 2 else os.getcwd())
    if not root:
        print('fora de um repo git')
        sys.exit(2)
    if cmd == 'run':
        sys.exit(run(root))
    if cmd == 'quick':  # fluxo_done.py quick <repo> id1,id2: so esses passos, sem selo
        sys.exit(run(root, only=sys.argv[3].split(',')))
    ok, msg = check(root)
    print(('PRONTO' if ok else 'NAO PRONTO') + ': ' + msg)
    sys.exit(0 if ok else 1)
