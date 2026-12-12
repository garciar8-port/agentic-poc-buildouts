import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
NAMES = {"audit", "close", "draft", "kickoff", "open-pr", "ship", "start", "sync"}


class Portability(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.env = dict(os.environ, HOME=tmp.name, CLAUDE_SKILLS_DIR="")

    def invoke(self, *args, success=True):
        result = subprocess.run(args, cwd=ROOT, env=self.env, capture_output=True,
                                stdin=subprocess.DEVNULL, text=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return result

    def test_shared_format(self):
        sources = list((ROOT / "skills").glob("*/SKILL.md"))
        self.assertEqual({p.parent.name for p in sources}, NAMES)
        for src in sources:
            text = src.read_text()
            header, body = text.split("\n---\n", 1)
            self.assertEqual(header.splitlines()[:2], ["---", f"name: {src.parent.name}"])
            self.assertEqual(len(header.splitlines()), 3)
            self.assertTrue(header.splitlines()[2].startswith("description: "))
            self.assertNotRegex(text, r"(?i)claude|codex|user_config|\$[01]|skill tool|/simplify")
            for link in re.findall(r"\]\((\.\./[^)]+)\)", body):
                self.assertTrue((src.parent / link).is_file())

    def test_package(self):
        self.invoke(sys.executable, "adapters/manage.py", "check")
        listing = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())["plugins"][0]
        package = ROOT / listing["source"]
        manifest = json.loads((package / ".claude-plugin/plugin.json").read_text())
        for key in ("name", "version"):
            self.assertEqual(listing[key], manifest[key])
        self.assertIn("linear", json.loads((package / ".mcp.json").read_text())["mcpServers"])
        for name in NAMES:
            text = (package / "skills" / name / "SKILL.md").read_text()
            self.assertIn("disable-model-invocation: true", text)
            self.assertEqual("${user_config.projects_dir}" in text,
                             name in {"audit", "kickoff", "draft", "close"})

    def test_target_round_trip(self):
        for target, base in [("codex", ".agents"), ("claude", ".claude")]:
            root = self.home / base / "skills"
            args = ["--target", target]
            docs = self.home / "Project notes & docs"
            for _ in range(2):
                self.invoke("./install.sh", *args, "--projects-dir", str(docs))
            self.assertEqual({p.name for p in root.iterdir()}, NAMES)
            self.assertIn(str(docs.resolve()), (root / "audit/SKILL.md").read_text())
            if target == "codex":
                self.assertIn("allow_implicit_invocation: false",
                              (root / "ship/agents/openai.yaml").read_text())
            else:
                self.assertIn("disable-model-invocation: true", (root / "ship/SKILL.md").read_text())
            self.invoke("./uninstall.sh", *args, "-y")
            self.assertFalse(list(root.iterdir()))

    def test_portable_and_local_edits(self):
        root = self.home / "my skills"
        args = ["--skills-dir", str(root)]
        self.invoke("./install.sh", *args)
        for name in NAMES:
            self.assertEqual((root / name / "SKILL.md").read_bytes(),
                             (ROOT / "skills" / name / "SKILL.md").read_bytes())
        custom = root / "sync/SKILL.md"
        custom.write_text("local edit")
        self.invoke("./install.sh", *args, success=False)
        self.invoke("./uninstall.sh", *args, "-y", success=False)
        self.assertEqual(custom.read_text(), "local edit")
        self.assertTrue((root / "audit/SKILL.md").exists())

    def test_existing_skill(self):
        root = self.home / "skills"
        (root / "sync").mkdir(parents=True)
        self.invoke("./install.sh", "--skills-dir", str(root), success=False)
        self.assertFalse((root / "audit").exists())
