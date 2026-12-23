import json, os, subprocess, sys, tempfile, time, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fluxo_done as fd

class Batches(unittest.TestCase):
    def test_no_group_is_serial(self):
        t = [{"id": "a"}, {"id": "b"}]
        self.assertEqual([[x["id"] for x in b] for b in fd.group_batches(t)], [["a"], ["b"]])
    def test_consecutive_same_group_together(self):
        t = [{"id": "a"}, {"id": "w", "group": "e"}, {"id": "x", "group": "e"}, {"id": "y", "group": "e"}, {"id": "z"}]
        self.assertEqual([[x["id"] for x in b] for b in fd.group_batches(t)], [["a"], ["w", "x", "y"], ["z"]])
    def test_same_group_not_consecutive_stays_apart(self):
        t = [{"id": "w", "group": "e"}, {"id": "a"}, {"id": "x", "group": "e"}]
        self.assertEqual([len(b) for b in fd.group_batches(t)], [1, 1, 1])
    def test_different_groups_split(self):
        t = [{"id": "w", "group": "e"}, {"id": "x", "group": "f"}]
        self.assertEqual([len(b) for b in fd.group_batches(t)], [1, 1])

class StepEnv(unittest.TestCase):
    def test_step_env_overrides_and_expands(self):
        env = fd._apply_env({"SLOT": "7", "X": "old"}, {"X": "new_${SLOT}_web"})
        self.assertEqual(env["X"], "new_7_web")

def make_repo(steps):
    d = tempfile.mkdtemp(prefix="fd-test-")
    subprocess.run("git init -q . && git config user.email t@t && git config user.name t && mkdir .claude && touch f && git add f && git commit -qm i", shell=True, cwd=d, check=True)
    json.dump({"steps": steps}, open(os.path.join(d, ".claude", "done.json"), "w"))
    return d

class Parallel(unittest.TestCase):
    def test_group_runs_together_and_failure_does_not_kill_others(self):
        s = lambda i, cmd, **k: dict(id=i, cmd=cmd, heavy=False, timeout=60, group="g", **k)
        d = make_repo([s("a", "sleep 3; echo A"), s("b", "sleep 3; exit 3"), s("c", "sleep 3; echo C; echo $MYV", env={"MYV": "v_${SLOT}"})])
        t0 = time.time()
        rc = fd.run(d)
        wall = time.time() - t0
        self.assertEqual(rc, 1)
        self.assertLess(wall, 8)  # serial would be >= 9s
        st = json.load(open(os.path.join(d, ".claude", "state", "done-stamp.json")))["steps"]
        by = {x["id"]: x for x in st}
        self.assertTrue(by["a"]["ok"]); self.assertFalse(by["b"]["ok"]); self.assertTrue(by["c"]["ok"])
        self.assertEqual(by["b"]["rc"], 3)
        log = open(os.path.join(d, ".claude", "state", "done-last.log")).read()
        self.assertIn("### c (rc=0", log); self.assertIn("v_", log)

    def test_serial_stops_at_first_failure(self):
        d = make_repo([dict(id="a", cmd="exit 2", heavy=False), dict(id="b", cmd="echo B", heavy=False)])
        self.assertEqual(fd.run(d), 1)
        st = json.load(open(os.path.join(d, ".claude", "state", "done-stamp.json")))["steps"]
        self.assertEqual([x["id"] for x in st], ["a"])

class FailFirst(unittest.TestCase):
    def ids(self, d):
        return [x["id"] for x in json.load(open(os.path.join(d, ".claude", "state", "done-stamp.json")))["steps"]]
    def test_failed_step_runs_right_after_install_then_full(self):
        mk = lambda i, cmd: dict(id=i, cmd=cmd, heavy=False)
        d = make_repo([mk("install", "true"), mk("a", "true"), mk("b", "true"), mk("c", "test -f ok")])
        self.assertEqual(fd.run(d), 1)
        self.assertEqual(self.ids(d), ["install", "a", "b", "c"])
        self.assertEqual(fd.run(d), 1)  # still broken: fails fast, a/b not rerun
        self.assertEqual(self.ids(d), ["install", "c"])
        open(os.path.join(d, "ok"), "w").close()
        self.assertEqual(fd.run(d), 0)  # fixed: full gate, each step once
        self.assertEqual(self.ids(d), ["install", "c", "a", "b"])
        self.assertEqual(fd.run(d), 0)  # after a pass: normal order again
        self.assertEqual(self.ids(d), ["install", "a", "b", "c"])

if __name__ == "__main__":
    unittest.main()
