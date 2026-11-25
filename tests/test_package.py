"""The release package: the same bytes every time, everything a founder needs, nothing else."""

import hashlib
import json
import os
import subprocess
import sys
import unittest
import zipfile

import _util
import kb
import package


class PackageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = _util.temp_dir()
        cls.tmp = cls.base.__enter__()
        cls.count, cls.digest = package.build(os.path.join(cls.tmp, "one"))
        cls.zip = os.path.join(cls.tmp, "one", package.NAMES[0])
        with zipfile.ZipFile(cls.zip) as archive:
            cls.names = archive.namelist()

    @classmethod
    def tearDownClass(cls):
        cls.base.__exit__(None, None, None)

    def test_the_same_tree_gives_the_same_bytes(self):
        _count, again = package.build(os.path.join(self.tmp, "two"))
        self.assertEqual(again, self.digest)

    def test_both_names_hold_the_same_bytes_and_the_sums_say_so(self):
        folder = os.path.join(self.tmp, "one")
        hashes = []
        for name in package.NAMES:
            with open(os.path.join(folder, name), "rb") as handle:
                hashes.append(hashlib.sha256(handle.read()).hexdigest())
        self.assertEqual(hashes, [self.digest, self.digest])
        with open(os.path.join(folder, "SHA256SUMS"), "r", encoding="utf-8") as handle:
            self.assertEqual(handle.read(), "".join("%s  %s\n" % (self.digest, name) for name in package.NAMES))

    def test_one_folder_at_the_top_named_after_the_skill(self):
        self.assertEqual(set(name.split("/")[0] for name in self.names), {_util.SKILL_NAME})
        self.assertEqual(len(self.names), self.count)
        self.assertEqual(self.names, sorted(self.names))

    def test_it_holds_the_skill_and_a_snapshot_of_the_knowledge_base(self):
        base = _util.SKILL_NAME + "/"
        for rel in ("SKILL.md", "SKILL_HE.md", "LICENSE.txt", "NOTICE.txt", "metadata.json", "skill-capabilities.json", "scripts/kb.py",
                    "references/question-bank.md", "references/knowledge-base.md", "references/weekly-watch.md",
                    "knowledge/README.md", "knowledge/INDEX.md", "knowledge/watch/settings.json", "knowledge/offset/foreign-suppliers.csv", "knowledge/hubs/us-hubs.csv"):
            self.assertIn(base + rel, self.names)
        cards = [name for name in self.names if name.startswith(base + "knowledge/programs/") and name.endswith(".md")]
        on_disk = [name for name in os.listdir(os.path.join(_util.KNOWLEDGE, "programs")) if name.endswith(".md")]
        self.assertEqual(len(cards), len(on_disk))

    def test_it_holds_nothing_else(self):
        for name in self.names:
            rel = name.split("/", 1)[1]
            self.assertFalse(rel.startswith(("tests/", "tools/", "evals/", "docs/", "assets/", ".")), name)
            self.assertNotIn("__pycache__", name)
            self.assertTrue(name.endswith((".md", ".py", ".json", ".txt", ".csv")), name)
        self.assertEqual([name for name in self.names if name.endswith(".py")], [_util.SKILL_NAME + "/scripts/kb.py"])

    def test_entries_are_stored_with_a_fixed_time_and_plain_permissions(self):
        with zipfile.ZipFile(self.zip) as archive:
            for info in archive.infolist():
                self.assertEqual(info.date_time, package.FIXED_TIME)
                self.assertEqual(info.compress_type, zipfile.ZIP_STORED)
                self.assertEqual(info.external_attr >> 16, 0o644)

    def test_the_snapshot_is_the_knowledge_base_byte_for_byte(self):
        with zipfile.ZipFile(self.zip) as archive:
            for rel in ("INDEX.md", "programs/bird_general.md", "watch/queries.csv"):
                with open(os.path.join(_util.KNOWLEDGE, *rel.split("/")), "rb") as handle:
                    self.assertEqual(archive.read("%s/knowledge/%s" % (_util.SKILL_NAME, rel)), handle.read().replace(b"\r\n", b"\n"))

    def test_an_unzipped_package_answers_from_its_own_snapshot(self):
        """What a founder gets: unzip, run, and the script finds the cards that came with it. No refresh, no checkout."""
        target = os.path.join(self.tmp, "installed")
        with zipfile.ZipFile(self.zip) as archive:
            archive.extractall(target)
        script = os.path.join(target, _util.SKILL_NAME, "scripts", "kb.py")
        empty = os.path.join(self.tmp, "empty-temp")
        os.makedirs(empty, exist_ok=True)
        env = dict((key, value) for key, value in os.environ.items() if key != "GIK_KNOWLEDGE")
        env.update({"TMPDIR": empty, "TEMP": empty, "TMP": empty})
        run = lambda *argv: subprocess.run([sys.executable, "-B", script] + list(argv), capture_output=True, text=True, timeout=60, env=env, cwd=self.tmp)
        where = run("--json", "where")
        self.assertEqual(where.returncode, 0, where.stderr)
        info = json.loads(where.stdout)
        self.assertEqual((info["source"], info["version"]), ("bundled snapshot", kb.VERSION))
        self.assertEqual(run("lint").returncode, 0)
        shown = run("show", "offset")
        self.assertEqual(shown.returncode, 0, shown.stderr)
        self.assertIn("# Offset as a door into a multinational", shown.stdout)
        self.assertIn("does not say the duty is open", run("supplier", "Systems").stdout)

    def test_a_knowledge_base_that_fails_the_lint_is_not_packaged(self):
        from unittest import mock
        with mock.patch.object(package.kb, "lint", return_value=(["programs/x.md: status `maybe`"], [])), mock.patch.object(package, "build", side_effect=AssertionError("it built anyway")):
            code, out, _err = _util.run(type("M", (), {"main": staticmethod(lambda argv: package.main())}), [])
        self.assertEqual(code, 1)
        self.assertIn("Refusing to package", out)


if __name__ == "__main__":
    unittest.main()
