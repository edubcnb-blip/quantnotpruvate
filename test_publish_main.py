"""Exercise actual Git publication races with temporary local repositories."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().with_name("publish_main.sh")
GIT = shutil.which("git")


class PublishMainTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.remote = self.root / "remote.git"
        self.writer = self.root / "writer"
        self.other = self.root / "other"
        self.git(self.root, "init", "--bare", "--initial-branch=main", str(self.remote))
        self.git(self.root, "clone", str(self.remote), str(self.writer))
        self.config(self.writer)
        self.commit(self.writer, "shared.txt", "initial", "initial")
        self.git(self.writer, "push", "-u", "origin", "main")
        self.git(self.root, "clone", str(self.remote), str(self.other))
        self.config(self.other)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.env = dict(os.environ, PATH=str(self.bin) + os.pathsep + os.environ["PATH"],
                        REAL_GIT=GIT, OTHER=str(self.other), MARK=str(self.root / "race-marker"))

    def git(self, cwd, *args):
        return subprocess.run([GIT, *args], cwd=cwd, text=True, check=True,
                              capture_output=True).stdout.strip()

    def config(self, cwd):
        self.git(cwd, "config", "user.name", "fixture")
        self.git(cwd, "config", "user.email", "fixture@example.test")
        self.git(cwd, "config", "commit.gpgsign", "false")

    def commit(self, cwd, filename, content, message):
        (cwd / filename).write_text(content)
        self.git(cwd, "add", filename)
        self.git(cwd, "commit", "-m", message)

    def wrapper(self, body):
        path = self.bin / "git"
        path.write_text("#!/usr/bin/env bash\nset -euo pipefail\n" + body +
                        '\nexec "$REAL_GIT" "$@"\n')
        path.chmod(0o755)

    def publish(self):
        return subprocess.run(["bash", str(SCRIPT)], cwd=self.writer, env=self.env,
                              text=True, capture_output=True, timeout=25)

    def race(self, filename):
        self.wrapper('''if [[ "$1" == push ]] && [[ ! -e "$MARK" ]]; then
  touch "$MARK"
  printf %s concurrent > "$OTHER/''' + filename + '''"
  "$REAL_GIT" -C "$OTHER" add "''' + filename + '''"
  "$REAL_GIT" -C "$OTHER" commit -m concurrent
  "$REAL_GIT" -C "$OTHER" push origin main
fi''')

    def test_normal_publication(self):
        self.commit(self.writer, "receipt.json", "original", "generated")
        result = self.publish()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.git(self.remote, "show", "main:receipt.json"), "original")

    def test_forward_race_preserves_both_changes(self):
        self.commit(self.writer, "receipt.json", "original", "generated")
        self.race("new-code.txt")
        result = self.publish()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("PUBLICATION_REMOTE_ADVANCED attempt=1", result.stderr)
        self.assertEqual(self.git(self.remote, "show", "main:receipt.json"), "original")
        self.assertEqual(self.git(self.remote, "show", "main:new-code.txt"), "concurrent")

    def test_conflicting_snapshot_fails_closed(self):
        self.commit(self.writer, "shared.txt", "generated", "generated")
        self.race("shared.txt")
        result = self.publish()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.git(self.remote, "show", "main:shared.txt"), "concurrent")

    def test_failure_without_remote_movement_is_not_retried(self):
        self.commit(self.writer, "receipt.json", "original", "generated")
        self.wrapper('if [[ "$1" == push ]]; then echo denied >&2; exit 1; fi')
        result = self.publish()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("PUBLICATION_FAILED_NO_FORWARD_RACE", result.stderr)
        self.assertNotIn("PUBLICATION_REMOTE_ADVANCED", result.stderr)

    def test_ambiguous_push_success_is_verified_not_repeated(self):
        self.commit(self.writer, "receipt.json", "original", "generated")
        self.wrapper('if [[ "$1" == push ]]; then "$REAL_GIT" "$@"; exit 1; fi')
        result = self.publish()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("PUBLICATION_ALREADY_RECORDED", result.stdout)
        self.assertEqual(self.git(self.remote, "show", "main:receipt.json"), "original")

    def test_three_continuous_races_stop_without_overwrite(self):
        self.commit(self.writer, "receipt.json", "original", "generated")
        self.wrapper('''if [[ "$1" == push ]]; then
  "$REAL_GIT" -C "$OTHER" pull --rebase origin main
  echo changed >> "$OTHER/concurrent.txt"
  "$REAL_GIT" -C "$OTHER" add concurrent.txt
  "$REAL_GIT" -C "$OTHER" commit -m concurrent
  "$REAL_GIT" -C "$OTHER" push origin main
fi''')
        result = self.publish()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("PUBLICATION_RETRY_LIMIT", result.stderr)
        self.assertEqual(result.stderr.count("PUBLICATION_REMOTE_ADVANCED"), 3)
        self.assertEqual(self.git(self.remote, "show", "main:concurrent.txt"), "changed\nchanged\nchanged")
        self.assertNotIn("receipt.json", self.git(self.remote, "ls-tree", "--name-only", "main"))

    def test_wrong_branch_is_refused(self):
        self.git(self.writer, "checkout", "-b", "unrelated")
        self.commit(self.writer, "receipt.json", "original", "generated")
        result = self.publish()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("PUBLICATION_REFUSED_NOT_MAIN", result.stderr)


if __name__ == "__main__":
    unittest.main()
