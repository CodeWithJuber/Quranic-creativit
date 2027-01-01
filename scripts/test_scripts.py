#!/usr/bin/env python3
"""Tests for build.py, validate.py and the poster pages. Run as a standalone script.

Each test works on a copy of the repository, breaks one thing and expects a clear message.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class Scripts(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / "repo"
        shutil.copytree(ROOT, self.root,
                        ignore=shutil.ignore_patterns(".git", "dist", "__pycache__", "node_modules"))

    def run_script(self, name, *args):
        done = subprocess.run([sys.executable, "-B", str(self.root / "scripts" / name), *args],
                              capture_output=True, text=True)
        self.assertNotIn("Traceback", done.stderr)
        return done

    def edit(self, rel, old, new):
        path = self.root / rel
        text = path.read_text(encoding="utf8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1), encoding="utf8")

    def set_manifest(self, **changes):
        path = self.root / "plugin.json"
        manifest = json.loads(path.read_text(encoding="utf8"))
        manifest.update(changes)
        path.write_text(json.dumps(manifest), encoding="utf8")

    def assert_rejected(self, message):
        done = self.run_script("validate.py")
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn(message, done.stderr)

    def snapshot(self):
        return {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}

    def test_repository_is_valid(self):
        done = self.run_script("validate.py")
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        self.assertEqual(self.run_script("build.py", "--check").returncode, 0)

    def test_help_and_unknown_arguments_write_nothing(self):
        before = self.snapshot()
        self.assertEqual(self.run_script("build.py", "--help").returncode, 0)
        self.assertEqual(self.run_script("build.py", "--chek").returncode, 2)
        self.assertEqual(self.snapshot(), before)

    def test_failed_build_writes_nothing(self):
        self.edit("skills/apply-workflow/SKILL.md", "## Route the request\n\n",
                  "## Route the request\n\n" + "long " * 2000 + "\n\n")
        before = self.snapshot()
        done = self.run_script("build.py")
        self.assertEqual(done.returncode, 1)
        self.assertIn("nothing was written", done.stderr)
        self.assertEqual(self.snapshot(), before)

    def test_build_repairs_and_is_repeatable(self):
        (self.root / ".kimi-plugin/plugin.json").unlink()
        self.assertEqual(self.run_script("build.py", "--check").returncode, 1)
        self.assertEqual(self.run_script("build.py").returncode, 0)
        sums = (self.root / "dist/SHA256SUMS").read_text(encoding="utf8")
        self.assertEqual(self.run_script("build.py").returncode, 0)
        self.assertEqual((self.root / "dist/SHA256SUMS").read_text(encoding="utf8"), sums)

    def test_every_zip_carries_its_licences(self):
        self.assertEqual(self.run_script("build.py").returncode, 0)
        with zipfile.ZipFile(self.root / "dist/quranic-creativity.zip") as archive:
            self.assertIn("LICENSE", archive.namelist())
        for path in (self.root / "dist/skills").glob("*.zip"):
            with zipfile.ZipFile(path) as archive:
                self.assertIn(path.stem + "/assets/FONTS-LICENSE.txt", archive.namelist())
                self.assertIn(path.stem + "/LICENSE", archive.namelist())

    def test_wrong_types_are_reported(self):
        for changes, message in (
                ({"name": 5}, "name must be str"), ({"version": None}, "version must be str"),
                ({"author": "someone"}, "author must be dict"), ({"extensions": []}, "extensions must be dict"),
                ({"extensions": {"com.openai": {"interface": {"logo": 1}}}}, "logo must be str"),
                ({"license": ""}, "license is missing")):
            with self.subTest(changes=changes):
                shutil.copy(ROOT / "plugin.json", self.root / "plugin.json")
                self.set_manifest(**changes)
                self.assert_rejected(message)

    def test_broken_json_is_reported(self):
        for text in ("[]", "{", '{"name": "a", "name": "b"}', ""):
            with self.subTest(text=text):
                (self.root / "plugin.json").write_text(text, encoding="utf8")
                self.assert_rejected("plugin.json")

    def test_missing_licence(self):
        (self.root / "LICENSE").unlink()
        self.assert_rejected("LICENSE is missing")
        self.assertEqual(self.run_script("build.py").returncode, 1)

    def test_copies_must_match(self):
        self.edit("skills/learning-loops/references/codes.md", "W1", "W9")
        self.assert_rejected("copies of references/codes.md differ")

    def test_description_needs_its_trigger(self):
        self.edit("skills/furqan-review/SKILL.md", 'description: "Use when', 'description: "Helps when')
        self.assert_rejected("description must start with the trigger")

    def test_openai_listing(self):
        self.edit("skills/furqan-review/agents/openai.yaml", "Furqan review", "Something else")
        self.assert_rejected("display_name must equal")

    def test_broken_link(self):
        self.edit("skills/furqan-review/SKILL.md", "references/routes.md", "references/gone.md")
        self.assert_rejected("broken link references/gone.md")

    def test_retired_wording(self):
        self.edit("skills/apply-workflow/references/guide.md", "wa-lā taqfu", "la tastughna")
        self.assert_rejected("retired wording")

    def test_half_finished_rename(self):
        self.set_manifest(repository="https://github.com/CodeWithJuber/another-name")
        self.assert_rejected("repository names")

    def test_poster_edit_needs_a_new_pdf(self):
        self.edit("posters/poster-1.svg", "MASTER WORKFLOW", "MAIN WORKFLOW")
        self.assert_rejected("poster-1.html is stale")
        self.assert_rejected("posters.pdf is older")


class PosterPages(unittest.TestCase):
    def test_pages(self):
        for source in json.loads((ROOT / "posters/posters.json").read_text(encoding="utf8")):
            page = (ROOT / source["output"]).read_text(encoding="utf8")
            with self.subTest(page=source["output"]):
                self.assertNotIn("{{", page)
                self.assertEqual(page.count("@font-face"), 9)
                self.assertIn("SIL Open Font License", page)
                self.assertIn('role="img" aria-label="Poster', page)
                self.assertIsNone(re.search(r"<[^>]+ on\w+=|https?://(?!www\.w3\.org)", page))
                self.assertEqual(page.count("<h3>"), page.count('font-size="10"'))


if __name__ == "__main__":
    unittest.main(verbosity=2)
