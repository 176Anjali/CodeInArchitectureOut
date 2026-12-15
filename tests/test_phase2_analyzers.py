"""Integration tests for Phase 2 analyzers (local repos, GitHub URLs, patterns)."""

import sys
import tempfile
import unittest
from pathlib import Path

from codeinarchitectureout.analyzers import analyze_directory, parse_github_repo
from codeinarchitectureout.models import EdgeKind


class TestPhase2Analyzers(unittest.TestCase):
    def test_parse_github_repo_formats(self) -> None:
        self.assertEqual(parse_github_repo("https://github.com/176Anjali/CodeInArchitectureOut"), ("176Anjali", "CodeInArchitectureOut"))
        self.assertEqual(parse_github_repo("pallets/flask"), ("pallets", "flask"))
        with self.assertRaises(ValueError):
            parse_github_repo("not-a-valid-repo")

    def test_analyze_real_codeinarchitectureout_package(self) -> None:
        pkg_dir = Path(__file__).resolve().parent.parent / "codeinarchitectureout"
        model = analyze_directory(pkg_dir, project_name="CodeInArchitectureOut")
        self.assertGreaterEqual(len(model.modules), 3)
        self.assertGreater(model.total_files, 5)
        self.assertNotIn("archilens", sys.modules)

    def test_analyze_synthetic_multilang_repo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "api").mkdir()
            (root / "db").mkdir()
            (root / "ui").mkdir()
            (root / "api" / "routes.py").write_text("from db import store\nfrom ui import page\ndef handle(): pass\n", encoding="utf-8")
            (root / "db" / "store.py").write_text("class Repo:\n    pass\n", encoding="utf-8")
            (root / "ui" / "page.ts").write_text("import { Api } from '../api/routes';\nfunction View() {}\n", encoding="utf-8")

            model = analyze_directory(root)
            mod_names = {m.name for m in model.modules}
            self.assertEqual(mod_names, {"api", "db", "ui"})
            storage_edges = [e for e in model.edges if e.kind == EdgeKind.STORAGE]
            self.assertTrue(len(storage_edges) >= 1)
            pattern_names = {p.name for p in model.patterns}
            self.assertIn("Layered Architecture", pattern_names)


if __name__ == "__main__":
    unittest.main()
