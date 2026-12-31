"""Run with: python -m unittest discover tests"""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from catweb_mcp.index import Index  # noqa: E402

INFO = '---\ntitle: "Neon button"\nauthor: "@someone"\ncategory: "component"\ntags: [ui]\ntype: "json,upload-code"\n{extra}---\n\nGlows.\n'


def write(root: Path, files: dict[str, str]) -> None:
    for name, text in files.items():
        file = root / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")


class IndexTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.patch(mock.patch.dict(os.environ, {"CATWEB_MCP_CACHE": folder.name}))
        self.index = Index()
        self.repos = {
            self.index.docs_repo: {
                "README.md": "# Readme",
                "AGENTS.md": "# Agents",
                "game/CatDocs.md": "# CatDocs\n\n## Cookies",
                "docs/AI_API.md": "# API",
                "skills/catweb/SKILL.md": "# Skill",
            },
            self.index.resources_repo: {
                "library/neon-button/info.md": INFO.format(extra=""),
                "library/neon-button/content.md": "## JSON\n\n```json\n[]\n```\n",
            },
        }
        self.fetched = []
        self.patch(mock.patch.object(Index, "_latest_sha", lambda _, repo: f"sha of {repo}"))
        self.patch(mock.patch.object(Index, "_fetch_tarball", self.fetch))

    def patch(self, patcher):
        patcher.start()
        self.addCleanup(patcher.stop)

    def fetch(self, repo, dest):
        self.fetched.append(repo)
        write(dest, self.repos[repo])

    def test_docs_in_folders_are_found(self):
        self.index.refresh()
        self.assertEqual([doc.name for doc in self.index.docs], ["AGENTS", "README", "CatDocs", "AI_API"])
        self.assertIn("Cookies", self.index.get_doc("catdocs")["headings"])

    def test_templates_from_the_old_repo(self):
        self.index.refresh()
        self.assertEqual(self.fetched, [self.index.docs_repo, self.index.resources_repo])
        self.assertEqual(self.index.get_template("neon-button")["content"], "## JSON\n\n```json\n[]\n```\n")

    def test_templates_from_the_docs_repo(self):
        self.repos[self.index.docs_repo] |= {
            "library/README.md": "# Library",
            "library/_template/info.md": INFO.format(extra=""),
            "library/neon-button/info.md": INFO.format(extra='upload_code: "AB12cd"\n'),
            "library/neon-button/content.json": '[{"class": "Frame"}]\n',
            "library/neon-button/credits.md": "# Credits",
        }
        self.index.refresh()
        self.assertEqual(self.fetched, [self.index.docs_repo])
        self.assertEqual([template.slug for template in self.index.templates], ["neon-button"])
        template = self.index.get_template("neon-button")
        self.assertEqual(template["content"], '## Upload code\n\n```\nAB12cd\n```\n\n## JSON\n\n```json\n[{"class": "Frame"}]\n```\n')
        self.assertEqual(template["credits"], "# Credits")
        self.assertTrue(self.index.check_for_updates()["docs"]["up_to_date"])
        self.assertNotIn("resources", self.index.check_for_updates())
        self.assertFalse(self.index.check_for_updates()["any_outdated"])


if __name__ == "__main__":
    unittest.main()
