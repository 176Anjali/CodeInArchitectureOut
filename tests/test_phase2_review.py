"""Phase 2 quality and reliability review tests."""

from __future__ import annotations

import io
import sys
import tempfile
import time
import tracemalloc
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from codeinarchitectureout.analyzers import analyze_directory
from codeinarchitectureout.analyzers.github_repo import GitHubMemoryFetcher
from codeinarchitectureout.parsers import MultiLangParser, PythonAstParser


class TestPhase2Review(unittest.TestCase):
    def test_malformed_python_and_unsupported_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "broken.py").write_text("def oops(:\n    pass\n", encoding="utf-8")
            (root / "notes.txt").write_text("hello", encoding="utf-8")
            (root / "image.png").write_bytes(b"\x89PNG\r\n\x1a\n")

            model = analyze_directory(root)
            self.assertEqual(model.total_files, 1)  # only broken.py is a supported code file
            self.assertEqual(model.edges, [])

    def test_flat_layout_and_component_grouping(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "main.py").write_text("class AppServer:\n    pass\ndef start(): pass\n", encoding="utf-8")
            model = analyze_directory(root)
            self.assertEqual(len(model.modules), 1)
            comp_names = {c.name for c in model.modules[0].components}
            self.assertEqual(comp_names, {"AppServer", "start"})
            # Single trivial module should not claim Layered Architecture
            pattern_names = {p.name for p in model.patterns}
            self.assertNotIn("Layered Architecture", pattern_names)

    def test_src_layout_and_actual_edges_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src" / "a.py").parent.mkdir(parents=True)
            (root / "src" / "a.py").write_text("import os\n", encoding="utf-8")
            (root / "tests").mkdir()
            (root / "tests" / "test_a.py").write_text("from src import a\n", encoding="utf-8")

            model = analyze_directory(root)
            pairs = {(e.source, e.target) for e in model.edges}
            self.assertEqual(pairs, {("tests", "src")})

    def test_github_nested_zip_extraction(self) -> None:
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            zf.writestr("owner-repo-abc123/src/app.py", "class App:\n    pass\n")
            zf.writestr("owner-repo-abc123/src/utils/helper.py", "def help_fn():\n    pass\n")
        zip_bytes = buf.getvalue()

        with patch.object(GitHubMemoryFetcher, "fetch_zip_bytes", return_value=zip_bytes):
            fetcher = GitHubMemoryFetcher()
            with fetcher.open_in_memory("owner/repo") as (repo_root, owner, repo):
                self.assertEqual((owner, repo), ("owner", "repo"))
                self.assertTrue((repo_root / "src" / "app.py").exists())
                model = analyze_directory(repo_root, project_name=f"{owner}/{repo}", source_type="github")
                self.assertEqual(model.total_files, 2)

    def test_performance_and_memory_on_moderate_repo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for i in range(10):
                mod = root / f"mod_{i}"
                mod.mkdir()
                for j in range(10):
                    (mod / f"file_{j}.py").write_text(
                        f"from mod_{(i + 1) % 10} import file_0\nclass C{i}_{j}:\n    pass\n",
                        encoding="utf-8",
                    )

            tracemalloc.start()
            t0 = time.perf_counter()
            model = analyze_directory(root)
            elapsed = time.perf_counter() - t0
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()

            self.assertEqual(model.total_files, 100)
            self.assertLess(elapsed, 5.0)
            self.assertLess(peak, 50 * 1024 * 1024)

    def test_independence_from_archilens(self) -> None:
        self.assertNotIn("archilens", sys.modules)


if __name__ == "__main__":
    unittest.main()
