"""Run the release installer on isolated, disposable home directories."""
from pathlib import Path
import hashlib
import shutil
import subprocess
import sys
import tempfile
import unittest

PROJECT = Path(__file__).resolve().parents[1]
NAMES = ("expert-acceptance", "universal-workflow", "multi-agent-brief")


def snapshot(folder):
    return {f.relative_to(folder).as_posix(): f.read_bytes()
            for f in folder.rglob("*") if f.is_file()}


class InstallTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name) / "new user 测试"
        self.skills = self.home / ".agents/skills"
        self.project = PROJECT

    def call(self, *args, success=True):
        p = subprocess.run([sys.executable, "-B", "-X", "utf8",
                            str(self.project / "install.py"), "--home", str(self.home), *args],
                           capture_output=True, encoding="utf-8")
        self.assertEqual(p.returncode == 0, success, p.stdout + p.stderr)
        return p.stdout + p.stderr

    def test_clean_install_verify_repeat(self):
        self.call("--dry-run")
        self.assertFalse(self.home.exists())
        self.call("--check", success=False)
        self.call()
        for name in NAMES:
            self.assertEqual(snapshot(PROJECT / "skills" / name), snapshot(self.skills / name))
        self.assertEqual((self.skills / "grilling/LICENSE").read_bytes(),
                         (PROJECT / "dependencies/grilling-LICENSE.txt").read_bytes())
        before = snapshot(self.home)
        self.call()
        self.call("--check")
        self.assertEqual(before, snapshot(self.home))

    def test_reuse_existing_interview(self):
        other = self.home / ".codex/skills/grilling"
        other.mkdir(parents=True)
        text = "---\nname: grilling\ndescription: local\n---\nLocal variant.\n"
        (other / "SKILL.md").write_text(text, encoding="utf-8")
        before = snapshot(other)
        self.call()
        self.call("--check")
        self.assertEqual(before, snapshot(other))
        self.assertFalse((self.skills / "grilling").exists())

    def test_protect_foreign_and_duplicate(self):
        other = self.home / ".codex/skills/multi-agent-brief"
        other.mkdir(parents=True)
        (other / "SKILL.md").write_text("custom", encoding="utf-8")
        before = snapshot(self.home)
        self.call("--update", success=False)
        self.assertEqual(before, snapshot(self.home))
        (self.skills / "multi-agent-brief").mkdir(parents=True)
        before = snapshot(self.home)
        self.call("--dry-run", success=False)
        self.assertEqual(before, snapshot(self.home))

    def test_preserve_local_changes(self):
        self.call()
        (self.skills / "universal-workflow/SKILL.md").write_text("edited", encoding="utf-8")
        before = snapshot(self.home)
        self.call("--update", success=False)
        self.call("--check", success=False)
        self.assertEqual(before, snapshot(self.home))

    def fork_package(self):
        self.project = self.home.parent / "new release"
        shutil.copytree(PROJECT, self.project, ignore=shutil.ignore_patterns(".git", "__pycache__"))

    def test_detect_damaged_package_before_writes(self):
        self.fork_package()
        (self.project / "skills/expert-acceptance/SKILL.md").write_text("corrupt", encoding="utf-8")
        self.call(success=False)
        self.assertFalse(self.home.exists())

    def test_upgrade_keeps_old_version_as_backup(self):
        self.call()
        self.fork_package()
        target = "skills/universal-workflow/SKILL.md"
        old = (self.project / target).read_bytes()
        new = old + b"\nNew requirement.\n"
        (self.project / target).write_bytes(new)
        manifest = self.project / "SHA256SUMS.txt"
        manifest.write_text(manifest.read_text(encoding="utf-8").replace(
            hashlib.sha256(old).hexdigest(), hashlib.sha256(new).hexdigest()), encoding="utf-8")
        self.call(success=False)
        self.call("--update")
        self.call("--check")
        self.assertEqual((self.skills / "universal-workflow/SKILL.md").read_bytes(), new)
        backup = list((self.home / ".expert-workflows/backups").glob("*/universal-workflow/SKILL.md"))
        self.assertEqual(len(backup), 1)
        self.assertEqual(backup[0].read_bytes(), old)


if __name__ == "__main__":
    unittest.main()
