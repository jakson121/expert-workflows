"""Run the release installer on isolated, disposable home directories."""
from pathlib import Path
import hashlib
import os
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

    def test_preserve_quoted_name_and_multiline_description(self):
        other = self.home / ".codex/skills/grilling"
        other.mkdir(parents=True)
        text = "---\nname: 'grilling'\ndescription: >-\n  Local\n  interview.\n---\nAsk first.\n"
        (other / "SKILL.md").write_bytes(text.replace("\n", "\r\n").encode("utf-8-sig"))
        before = snapshot(other)
        self.call()
        self.call("--check")
        self.assertEqual(snapshot(other), before)
        self.assertFalse((self.skills / "grilling").exists())

    def test_damaged_interview_blocks_checks_without_replacing_it(self):
        self.call()
        target = self.skills / "grilling/SKILL.md"
        invalid = (
            "name: grilling\n",
            "---\nname: grilling\n---\nAsk first.\n",
            "---\nname: grilling\ndescription: local\n---\n   \n",
            "---\nname: other\ndescription: local\n---\nname: grilling\n",
            "---\nname: grilling\ndescription: ''\n---\nAsk first.\n",
            '---\nname: grilling\ndescription: "  "\n---\nAsk first.\n',
            "---\nname: grilling\ndescription: >-\n---\nAsk first.\n",
            "---\nname: grilling\ndescription: local\nAsk first.\n",
        )
        for text in invalid:
            with self.subTest(text=text):
                target.write_text(text, encoding="utf-8")
                before = snapshot(self.home)
                self.assertIn("Check existing grilling", self.call("--check", success=False))
                self.assertEqual(before, snapshot(self.home))
        self.call("--update", success=False)
        self.assertEqual(before, snapshot(self.home))

    def test_broken_external_interview_stops_before_first_write(self):
        other = self.home / ".codex/skills/grilling"
        other.mkdir(parents=True)
        (other / "SKILL.md").write_text("name: grilling\n", encoding="utf-8")
        before = snapshot(self.home)
        self.assertIn("Check existing grilling", self.call(success=False))
        self.assertEqual(before, snapshot(self.home))
        self.assertFalse(self.skills.exists())

    def test_yaml_empty_values_with_comments_block_install_or_update(self):
        other = self.home / ".codex/skills/grilling"
        other.mkdir(parents=True)
        for value in ("null # TODO", "~ # missing", "[] # list", "{} # map", "false", "42",
                      '"" # empty', "|-\n\n  ", "null\ndescription: duplicate"):
            with self.subTest(value=value):
                text = f"---\nname: grilling\ndescription: {value}\n---\nAsk first.\n"
                (other / "SKILL.md").write_text(text, encoding="utf-8")
                before = snapshot(self.home)
                self.assertIn("Check existing grilling", self.call("--update", success=False))
                self.assertEqual(snapshot(self.home), before)

    def test_valid_custom_yaml_is_preserved(self):
        other = self.home / ".codex/skills/grilling"
        other.mkdir(parents=True)
        for header in ('"name": grilling\n"description": Ask me',
                       "name: grilling\n'description': |\n\n  Ask me.",
                       'name: grilling\ndescription: "Ask #1" # comment',
                       "name: 'grilling'\ndescription: 'null' # quoted text",
                       "name: grilling\ndescription: >-\n\n  Ask.\n\n  Wait."):
            with self.subTest(header=header):
                text = f"---\n{header}\n---\nAsk first.\n"
                (other / "SKILL.md").write_text(text, encoding="utf-8")
                before = snapshot(other)
                self.call("--update")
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

    def test_offline_reader_without_site_packages_or_bytecode_writes(self):
        self.fork_package()
        before = snapshot(self.project)
        env = os.environ.copy()
        env.pop("PYTHONDONTWRITEBYTECODE", None)
        env.pop("PYTHONPATH", None)
        for args in ([], ["--check"], ["--check"]):
            p = subprocess.run([sys.executable, "-S", "-X", "utf8",
                                str(self.project / "install.py"), "--home", str(self.home), *args],
                               cwd=self.home.parent, env=env, capture_output=True, encoding="utf-8")
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(before, snapshot(self.project))
        self.assertFalse((self.skills / "_workflow_yaml").exists())
        reader = self.project / "_workflow_yaml/upstream/scanner.py"
        reader.write_text("broken", encoding="utf-8")
        self.assertIn("Package mismatch", self.call("--check", success=False))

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
