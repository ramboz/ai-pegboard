"""Unit tests for bump_catalog.py: python3 -m unittest discover -s scripts -p 'test_*.py'"""

from __future__ import annotations

import base64
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bump_catalog as bc  # noqa: E402


def sha(n):
    return f"{n:040x}"


class Github:
    """Answers bump_catalog's API calls from `releases` {tag: (name, version)} of one repo."""

    def __init__(self, releases, latest=None, drafts=(), unreadable=()):
        self.releases, self.latest, self.drafts, self.unreadable = releases, latest, drafts, unreadable
        self.tags = list(releases)

    def __call__(self, path):
        path = path.split("/", 4)[4]
        if path == "releases/latest":
            return {"tag_name": self.latest} if self.latest else None
        if path.startswith("releases?"):
            page = int(path.rsplit("page=", 1)[1])
            tags = self.tags[(page - 1) * 100:page * 100]
            return [{"tag_name": t, "draft": t in self.drafts} for t in tags]
        if path.startswith("git/ref/tags/"):
            return {"object": {"type": "commit", "sha": sha(self.tags.index(path[13:]) + 1)}}
        file, _, tag = path[len("contents/"):].partition("?ref=")
        if file.endswith("plugin.json"):
            if tag in self.unreadable:
                return None
            name, version = self.releases[tag]
            return {"content": base64.b64encode(json.dumps({"name": name, "version": version}).encode()).decode()}
        return [{"name": "x"}]


class BumpTests(unittest.TestCase):
    def bump(self, github, **plugin):
        entry = {"name": "jig", "description": "d", "repo": "ramboz/jig", "hosts": {"claude": {"path": "v3/lean"}}}
        entry.update(plugin)
        with tempfile.TemporaryDirectory() as tmp:
            catalog = Path(tmp, "catalog.json")
            catalog.write_text(json.dumps({"plugins": [entry]}), encoding="utf-8")
            out = io.StringIO()
            with mock.patch.object(bc, "_api", github):
                code = bc.bump(catalog, out=out)
            return code, json.loads(catalog.read_text(encoding="utf-8"))["plugins"][0], out.getvalue()

    def test_without_a_series_the_latest_release_counts(self):
        github = Github({"v3.0.0-beta.2": ("jig", "3.0.0-beta.2"), "v2.18.1": ("jig", "2.18.1")}, latest="v2.18.1")
        code, entry, _ = self.bump(github)
        self.assertEqual((code, entry["ref"], entry["version"], entry["sha"]), (0, "v2.18.1", "2.18.1", sha(2)))

    def test_a_series_takes_its_highest_version_and_also_betas(self):
        tags = ["v2.19.0", "v3.0.0-beta.9", "v3.0.0-beta.18", "v3.0.0-beta.2"]
        github = Github({t: ("jig", t[1:]) for t in tags}, latest="v2.19.0")
        code, entry, _ = self.bump(github, series="v3.")
        self.assertEqual((code, entry["ref"], entry["sha"]), (0, "v3.0.0-beta.18", sha(3)))

    def test_a_final_release_comes_after_its_betas(self):
        tags = ["v3.0.0-beta.18", "v3.0.0", "v3.0.0-rc.1"]
        _, entry, _ = self.bump(Github({t: ("jig", t[1:]) for t in tags}), series="v3.")
        self.assertEqual(entry["ref"], "v3.0.0")

    def test_drafts_and_tags_without_a_version_are_left_out(self):
        tags = ["v3.0.0-beta.4", "v3.0.0-beta.3", "v3.next"]
        github = Github({t: ("jig", t[1:]) for t in tags}, drafts=("v3.0.0-beta.4",))
        _, entry, _ = self.bump(github, series="v3.")
        self.assertEqual(entry["ref"], "v3.0.0-beta.3")

    def test_a_release_on_a_later_page_is_found(self):
        tags = [f"v2.0.{n}" for n in range(100)] + ["v3.0.0-beta.1"]
        _, entry, _ = self.bump(Github({t: ("jig", t[1:]) for t in tags}), series="v3.")
        self.assertEqual(entry["ref"], "v3.0.0-beta.1")

    def test_a_series_without_a_release_changes_nothing(self):
        code, entry, out = self.bump(Github({"v2.19.0": ("jig", "2.19.0")}), series="v3.")
        self.assertNotIn("ref", entry)
        self.assertEqual(code, 0)
        self.assertIn("no release v3.", out)

    def test_a_package_with_another_name_is_not_taken(self):
        github = Github({"v3.0.0-beta.17": ("jig-lean", "3.0.0-beta.17")})
        code, entry, out = self.bump(github, series="v3.")
        self.assertEqual(code, 1)
        self.assertNotIn("ref", entry)
        self.assertIn("jig-lean", out)

    def test_a_package_with_another_version_is_not_taken(self):
        code, entry, out = self.bump(Github({"v3.0.0-beta.18": ("jig", "3.0.0-beta.17")}), series="v3.")
        self.assertEqual(code, 1)
        self.assertNotIn("ref", entry)
        self.assertIn("3.0.0-beta.17", out)

    def test_a_package_without_a_manifest_is_not_taken(self):
        github = Github({"v3.0.0-beta.18": ("jig", "3.0.0-beta.18")}, unreadable=("v3.0.0-beta.18",))
        code, entry, out = self.bump(github, series="v3.")
        self.assertEqual(code, 1)
        self.assertNotIn("ref", entry)
        self.assertIn("plugin.json", out)


if __name__ == "__main__":
    unittest.main()
