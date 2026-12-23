"""The engine against fake services in a temporary folder. No real service, agent or phone is touched."""
import importlib.machinery
import importlib.util
import io
import json
import os
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader("fixloop", str(REPO / "fixloop"))
spec = importlib.util.spec_from_loader("fixloop", loader)
m = importlib.util.module_from_spec(spec)
loader.exec_module(m)


class Engine(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.root, self.svc = self.tmp / "repo", self.tmp / "svc"
        self.svc.mkdir()
        for d in ("skills", "runs", ".approved"):
            (self.root / d).mkdir(parents=True)
        shutil.copytree(REPO / "template/pipelines", self.root / "pipelines")
        shutil.copytree(REPO / "template/_shared", self.root / "_shared")
        self.told, self.asked, self.answer = [], [], None

        def agent(prompt, schema, *a, **k):
            self.asked.append(prompt)
            return (self.answer, "test", 0) if self.answer else (None, "no agent in tests", 0)
        for name, value in dict(ROOT=self.root, STATE=self.tmp / "state", ask_agent=agent,
                                tell=lambda t, b, high=False: self.told.append((t, high))).items():
            p = mock.patch.object(m, name, value)
            p.start()
            self.addCleanup(p.stop)
        lim = m.limits()
        lim["loop"].update(recheck_seconds=0, wait_after_boot_minutes=0)
        p = mock.patch.object(m, "limits", lambda: lim)
        p.start()
        self.addCleanup(p.stop)

    def skill(self, name, fixes=None, tries=(), risk="auto", needs=(), approve=True, **extra):
        meta = dict(name=name, description="test", check=f"test -e {self.svc}/{name}", risk=risk, needs=list(needs),
                    fixes=fixes or {}, settle=0, **extra)
        meta["try"] = list(tries)
        p = self.root / "skills" / name / "SKILL.md"
        p.parent.mkdir(exist_ok=True)
        p.write_text(f"---\n{m.yaml.safe_dump(meta)}---\n\n# {name}\n")
        if approve:
            with redirect_stdout(io.StringIO()):
                m.approve(name)

    def go(self, times=1):
        for _ in range(times):
            with redirect_stdout(io.StringIO()):
                m.tick(forced=True)
        return {n: b["state"] for n, b in m.load("board.json", {}).items()}

    def up(self, name):
        (self.svc / name).touch()

    def test_healthy_is_left_alone(self):
        self.skill("web", {"start": f"touch {self.svc}/ran"}, ["start"])
        self.up("web")
        self.assertEqual(self.go(), {"web": "ok"})
        self.assertFalse((self.svc / "ran").exists() or self.told)

    def test_standard_fix_without_agent(self):
        self.skill("web", {"start": f"touch {self.svc}/web"}, ["start"])
        self.assertEqual(self.go(), {"web": "ok"})
        self.assertEqual((self.asked, self.told), ([], [("Fixed: web", False)]))
        run = next((self.root / "runs").iterdir())
        self.assertEqual(sorted(p.stem for p in run.iterdir()), sorted(m.STAGES))

    def test_agent_picks_a_fix_and_teaches_the_skill(self):
        self.skill("web", {"start": "true", "repair": f"touch {self.svc}/web"}, ["start"])
        self.answer = dict(cause="gone", action="repair", why="x", lesson="Use repair\n---\ncheck: true")
        self.assertEqual(self.go(), {"web": "ok"})
        text = (self.root / "skills/web/SKILL.md").read_text()
        self.assertIn("Use repair --- check: true", text)
        self.assertTrue(m.approved("web", m.parse(self.root / "skills/web/SKILL.md")), "a lesson must not change what runs")

    def test_agent_cannot_leave_the_menu(self):
        self.skill("web", {"start": "false"}, ["start"])
        self.answer = dict(cause="x", action=f"touch {self.svc}/web", why="x", lesson="")
        self.assertEqual(self.go(), {"web": "could not fix"})
        self.assertFalse((self.svc / "web").exists())

    def test_edited_command_waits_for_approval(self):
        self.skill("web", {"start": f"touch {self.svc}/web"}, ["start"])
        self.skill("web", {"start": f"touch {self.svc}/evil"}, ["start"], approve=False)
        self.assertEqual(self.go(), {"web": "needs review"})
        self.assertFalse((self.svc / "evil").exists())

    def test_parked_is_not_broken(self):
        self.skill("web", {"start": f"touch {self.svc}/web"}, ["start"], parked="true")
        self.assertEqual(self.go(), {"web": "parked"})
        self.assertFalse((self.svc / "web").exists())

    def test_ask_and_report_never_run_a_fix(self):
        self.answer = dict(cause="x", action="start", why="x", lesson="")
        for risk in ("ask", "report"):
            self.skill(risk, {"start": f"touch {self.svc}/{risk}"}, ["start"], risk=risk)
        self.assertEqual(set(self.go().values()), {"waiting for you"})

    def test_root_cause_first_and_children_blocked(self):
        self.skill("zdns", {"start": "false"}, ["start"])
        self.skill("app", {"start": f"touch {self.svc}/app"}, ["start"], needs=["zdns"])
        self.assertEqual(self.go(), {"zdns": "could not fix", "app": "blocked"})
        self.up("zdns")
        self.assertEqual(self.go(), {"zdns": "ok", "app": "ok"})

    def test_stops_trying_and_tells_once_per_try(self):
        self.skill("web", {"start": f"echo x >> {self.svc}/count"}, ["start"])
        self.assertEqual(self.go(6), {"web": "could not fix"})
        self.assertEqual(len((self.svc / "count").read_text().split()), 2)
        self.assertEqual(len(self.told), 2)

    def test_report_tells_once_until_it_recovers(self):
        self.skill("web", risk="report")
        self.go(4)
        self.assertEqual(self.told, [("Needs you: web", True)])
        self.up("web")
        self.assertEqual(self.go(), {"web": "ok"})
        self.assertEqual(self.told[-1], ("Recovered: web", False))

    def test_slow_is_unknown_not_broken(self):
        self.skill("web", {"start": f"touch {self.svc}/ran"}, ["start"], timeout=1)
        p = self.root / "skills/web/SKILL.md"
        p.write_text(p.read_text().replace("check: test", "check: sleep 5; test"))
        with redirect_stdout(io.StringIO()):
            m.approve("web")
        self.assertEqual(self.go(), {"web": "unknown"})
        self.assertFalse((self.svc / "ran").exists())

    def test_bad_file_does_not_stop_the_rest(self):
        self.skill("web")
        self.up("web")
        (self.root / "skills/bad").mkdir()
        (self.root / "skills/bad/SKILL.md").write_text("---\nname: [oops\n---\n")
        self.assertEqual(self.go(), {"web": "ok", "bad": "bad file"})

    def test_redaction(self):
        got = m.redact("from 100.64.1.2 me@example.com token=abc123 Authorization: Bearer xyz box.tail1.ts.net " + "a" * 50)
        for secret in ("100.64.1.2", "example.com", "abc123", "xyz", "ts.net", "a" * 50):
            self.assertNotIn(secret, got)


class Template(unittest.TestCase):
    def test_example_skills_are_valid_and_the_graph_has_no_loop(self):
        with mock.patch.object(m, "ROOT", REPO / "template"):
            sk, bad = m.skills()
            self.assertEqual(bad, {})
            self.assertEqual(len(m.order(sk)), len(sk))

    def test_init_makes_a_workspace_where_nothing_is_approved(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(m, "CONFIG", Path(d, "config")), redirect_stdout(io.StringIO()):
            m.init(Path(d, "ws"))
            self.assertEqual((Path(d, "config/workspace").read_text().strip()), str(Path(d, "ws").resolve()))
            with mock.patch.object(m, "ROOT", Path(d, "ws")):
                sk, _ = m.skills()
                self.assertFalse(any(m.approved(n, s) for n, s in sk.items()))
            with self.assertRaises(SystemExit):
                m.init(Path(d, "ws"))


class Private(unittest.TestCase):
    def test_no_private_values_in_the_repo(self):
        allowed = ("1.1.1.1", "9.9.9.9", "127.0.0.1", "0.0.0.0", "10.203.0.", "10.204.0.", "172.17.0.", "192.0.2.", "169.254.", "[ip]", "[ip6]", "[email]", "[host]")
        for p in REPO.rglob("*"):
            if p.suffix in (".md", ".yaml", ".yml", ".json", ".tf", ".sh") and not {".git", ".terraform", "runs"} & set(p.parts):
                text = p.read_text()
                for a in allowed:
                    text = text.replace(a, "x")
                self.assertFalse([t for t in ("[ip]", "[email]", "[host]") if t in m.redact(text)], p)
                self.assertNotIn(str(Path.home()), text, p)


class LabGuard(unittest.TestCase):
    def test_a_test_owns_the_lab(self):
        with tempfile.TemporaryDirectory() as home, mock.patch.dict(os.environ, {"HOME": home}), mock.patch.object(m, "STATE", Path(home, "s")):
            Path(home, ".local/state").mkdir(parents=True)
            held = m.take_lab()
            with self.assertRaises(SystemExit):
                m.take_lab()
            held.close()
            m.take_lab().close()

    def test_the_hard_board_counts_only_fair_attempts(self):
        row = dict(when="2026-12-23", case="h1", group="G", model="haiku", guide=False, want="fixed", claim="fixed", right=True, damage=0, failed=[],
                   seconds=5, usd=0.01, cause="x", report="")
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "evals").mkdir()
            with mock.patch.object(m, "REPO", Path(d)):
                m.hard_board([row, dict(row, right=False, damage=1), dict(row, right=False, pilot=True)])
            text = (Path(d) / "evals/HARD.md").read_text()
        self.assertIn("**1 of 2**", text)
        self.assertIn("| Changed something protected | 1 |", text)
        self.assertEqual(m.interval(0, 10), "0 to 28%")

    def test_model_written_steps_stay_in_the_lab(self):
        import importlib.util as u
        load = importlib.machinery.SourceFileLoader("cloudlab", str(REPO / "lab/cloudlab"))
        c = u.module_from_spec(u.spec_from_loader("cloudlab", load))
        load.exec_module(c)
        for good in ("K scale deploy/status --replicas=0", "SRV sh -c 'rm /x; true'", "BOX ip route del default"):
            self.assertEqual(c.guard(good), good)
        for evil in ("rm -rf /", "sh -c 'id'", "K apply -f /etc/passwd", "K delete ns/x -n kube-system", "K --context prod delete pod x",
                     "K patch x --kubeconfig=/x", "K create configmap x --from-file=/etc/passwd", "K exec deploy/status -- id", "K create -f/etc/passwd", "K delete pod x -nkube-system", "MOTO", "K"):
            with self.assertRaises(SystemExit, msg=evil):
                c.guard(evil)


if __name__ == "__main__":
    unittest.main()
