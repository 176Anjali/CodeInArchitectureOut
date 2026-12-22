"""Smoke tests for the CodeInArchitectureOut package."""

import unittest
from pathlib import Path

from codeinarchitectureout.engine import analyze_repository
from codeinarchitectureout.utils.github_fetcher import parse_github_repo
from codeinarchitectureout.viewer.app import create_app


class TestCodeInArchitectureOutSmoke(unittest.TestCase):
    def test_parse_github_repo(self) -> None:
        self.assertEqual(
            parse_github_repo("https://github.com/176Anjali/CodeInArchitectureOut"),
            ("176Anjali", "CodeInArchitectureOut"),
        )
        self.assertEqual(parse_github_repo("pallets/flask"), ("pallets", "flask"))

    def test_analyze_repository_local(self) -> None:
        pkg_dir = Path(__file__).resolve().parent.parent / "codeinarchitectureout"
        snapshot = analyze_repository(pkg_dir)
        self.assertGreater(len(snapshot.get_module_nodes()), 0)

    def test_viewer_app_routes(self) -> None:
        app = create_app(Path(__file__).resolve().parent.parent)
        client = app.test_client()
        resp = client.get("/github")
        self.assertEqual(resp.status_code, 200)


if __name__ == "__main__":
    unittest.main()
