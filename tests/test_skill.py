"""Exercise the public generator and target configuration locally."""

from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "fastapi-kamal"
SCRIPT = SKILL / "scripts" / "scaffold.py"


class ProjectTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.app = self.root / "order-api"

    def run_cmd(self, *cmd, success=True):
        result = subprocess.run(cmd, cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stderr or result.stdout)
        return result

    def create(self, *args, success=True):
        self.run_cmd(sys.executable, SCRIPT, self.app, *args, success=success)

    def test_new_project(self):
        self.create()
        template = SKILL / "assets" / "template"
        files = {x.relative_to(self.app) for x in self.app.rglob("*") if x.is_file()}
        self.assertEqual(files, {x.relative_to(template) for x in template.rglob("*")
                                 if x.is_file() and "__pycache__" not in x.parts})
        for name in ("pyproject.toml", "uv.lock"):
            self.assertIn('name = "order-api"', (self.app / name).read_text())
        for name in ("check", "deploy", "configure", "smoke"):
            self.assertTrue(os.access(self.app / "bin" / name, os.X_OK))
        self.assertFalse((self.app / ".kamal/target.yml").exists())

    def test_refuses_existing_work(self):
        self.app.mkdir()
        item = self.app / ".env"
        item.write_text("preserve")
        self.create(success=False)
        self.assertEqual(list(self.app.iterdir()), [item])
        self.assertEqual(item.read_text(), "preserve")

    def test_link_and_invalid_names(self):
        self.create("--name", "bad/path", success=False)
        self.create("--name", "1api", success=False)
        other = self.root / "other"
        other.mkdir()
        self.app.symlink_to(other, target_is_directory=True)
        self.create(success=False)
        self.assertEqual(list(other.iterdir()), [])

    def test_git_metadata(self):
        (self.app / ".git").mkdir(parents=True)
        head = self.app / ".git/HEAD"
        head.write_text("preserve")
        self.create("--name", "billing")
        self.assertEqual(head.read_text(), "preserve")
        self.assertIn('name = "billing"', (self.app / "uv.lock").read_text())

    def test_ssh_targets(self):
        self.create()
        conf = self.app / "bin/configure"
        target = self.app / ".kamal/target.yml"
        for host in ("192.0.2.17", "internal.example.org", "100.64.0.23", "app.tailnet.ts.net"):
            with self.subTest(host=host):
                args = [conf, "orders", host, "api.ci.internal", "arm64", "deploy"]
                self.run_cmd(*args)
                self.assertEqual(target.stat().st_mode & 0o777, 0o600)
                data = target.read_text()
                for value in (host, "arm64", "deploy"):
                    self.assertIn(value, data)
                self.run_cmd(*args, success=False)
                self.assertEqual(target.read_text(), data)
                target.unlink()

    def test_invalid_input_leaves_no_target(self):
        self.create()
        for args in (["abc", "999.0.0.1", "api.ci.internal"],
                     ["abc", "user@host.example.org", "api.ci.internal"],
                     ["abc", "host.example.org:22", "api.ci.internal"],
                     ["abc", "192.0.2.7", "api.example.com"],
                     ["abc", "192.0.2.7", "https://api.ci.internal"],
                     ["abc", "192.0.2.7", "api.ci.internal", "x86"],
                     ["abc", "192.0.2.7", "api.ci.internal", "amd64", "-bad"]):
            self.run_cmd(self.app / "bin/configure", *args, success=False)
            self.assertFalse((self.app / ".kamal/target.yml").exists())
