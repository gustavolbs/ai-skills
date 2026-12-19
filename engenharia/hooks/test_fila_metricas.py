import importlib.util, io, os, subprocess, sys, tempfile, unittest, contextlib
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fila-metricas.py')
spec = importlib.util.spec_from_file_location('fm', P); fm = importlib.util.module_from_spec(spec); spec.loader.exec_module(fm)
def rep(path):
    b = io.StringIO()
    with contextlib.redirect_stdout(b): fm.report(path)
    return b.getvalue()
class T(unittest.TestCase):
    def setUp(self): self.d = tempfile.mkdtemp(); self.f = os.path.join(self.d, 'm.jsonl')
    def test_add_with_t_and_pair(self):
        fm.add(self.f, 'A-1', 'dev', 'inicio', 1000); fm.add(self.f, 'A-1', 'dev', 'fim', '1600')
        out = rep(self.f)
        self.assertIn('dev', out); self.assertIn('10m', out); self.assertIn('TEMPO TOTAL (1o ao ultimo evento): 10m', out)
    def test_dur_in_phase_table(self):
        fm.dur(self.f, 'A-1', 'admissao', 120, 1000); fm.dur(self.f, 'A-2', 'admissao', 300, 1100)
        out = rep(self.f)
        self.assertIn('admissao', out); self.assertIn('7m', out); self.assertIn('GARGALO: admissao', out)
    def test_gate_table_sorted(self):
        fm.dur(self.f, 'A-1', 'gate:lint', 60, 1000); fm.dur(self.f, 'A-1', 'gate:e2e', 600, 1001); fm.dur(self.f, 'A-1', 'gate', 700, 1002)
        out = rep(self.f); gt = out.split('gate por passo')[1]
        self.assertLess(gt.index('gate:e2e'), gt.index('gate:lint'))
        self.assertNotIn('gate:e2e', out.split('gate por passo')[0])
        self.assertIn('GARGALO: gate ', out)
    def test_open_and_bad_lines(self):
        fm.add(self.f, 'A-1', 'qa', 'inicio', 1000); open(self.f, 'a').write('lixo\n')
        self.assertIn('ABERTO: A-1 qa', rep(self.f))
    def test_cli(self):
        def run(*a): return subprocess.run([sys.executable, P, *a], capture_output=True, text=True)
        self.assertEqual(run('add', self.f, 'K', 'dev', 'inicio', '1000').returncode, 0)
        self.assertEqual(run('add', self.f, 'K', 'dev', 'fim').returncode, 0)
        self.assertEqual(run('dur', self.f, 'K', 'gate:x', '30').returncode, 0)
        self.assertEqual(run('dur', self.f, 'K', 'gate', '30', '1').returncode, 0)
        r = run('report', self.f); self.assertEqual(r.returncode, 0); self.assertIn('gate:x', r.stdout)
        self.assertNotEqual(run('bogus').returncode, 0)
if __name__ == '__main__': unittest.main()
