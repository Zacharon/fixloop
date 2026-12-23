import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "app")]
import server  # noqa: E402
from drills import DRILLS  # noqa: E402


class App(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.cfg = Path(self.dir.name) / "targets.json"
        self.http = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        self.port = self.http.server_address[1]
        self.addCleanup(self.http.server_close)
        self.addCleanup(self.http.shutdown)
        threading.Thread(target=self.http.serve_forever, daemon=True).start()
        old, server.load.__defaults__ = server.load.__defaults__, (str(self.cfg),)
        self.addCleanup(setattr, server.load, "__defaults__", old)

    def get(self, path):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}", timeout=5) as r:
                return r.status, r.read().decode()
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode()

    def test_alive_but_not_ready_without_config(self):
        self.assertEqual(self.get("/healthz")[0], 200)
        self.assertEqual(self.get("/readyz")[0], 503)

    def test_bad_config_is_not_ready(self):
        self.cfg.write_text('{"targets": [{"name": "x", "type": "ftp", "address": "a"}]}')
        self.assertEqual(self.get("/readyz")[0], 503)

    def test_reports_up_and_down(self):
        self.cfg.write_text(json.dumps({"targets": [
            {"name": "up", "type": "tcp", "address": f"127.0.0.1:{self.port}"},
            {"name": "down", "type": "tcp", "address": "127.0.0.1:1"}]}))
        body = json.loads(self.get("/")[1])
        self.assertEqual((body["up"]["up"], body["down"]["up"]), (True, False))
        text = self.get("/metrics")[1]
        self.assertIn('homelab_target_up{target="up"} 1', text)
        self.assertIn('homelab_target_up{target="down"} 0', text)
        self.assertEqual(self.get("/nope")[0], 404)


class Drills(unittest.TestCase):
    def test_every_drill_is_complete(self):
        for i, d in DRILLS.items():
            self.assertTrue(d["ticket"] and d["hints"] and d["answer"] and d["level"] in (1, 2, 3), i)
            self.assertTrue(d.get("do") or i == "t1", i)


if __name__ == "__main__":
    unittest.main()
