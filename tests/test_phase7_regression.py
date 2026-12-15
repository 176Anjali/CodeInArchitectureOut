"""Phase 7 regression tests for src-layout, relative imports, and edge cases."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from codeinarchitectureout.analyzers import analyze_directory


class TestPhase7Regression(unittest.TestCase):
    def test_src_layout_nested_packages_and_relative_imports(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src" / "pkg" / "json").mkdir(parents=True)
            (root / "src" / "pkg" / "views").mkdir(parents=True)
            (root / "src" / "pkg" / "__init__.py").write_text("from .views import index\n", encoding="utf-8")
            (root / "src" / "pkg" / "json" / "encoder.py").write_text("class Encoder:\n    pass\n", encoding="utf-8")
            (root / "src" / "pkg" / "views" / "index.py").write_text("from ..json.encoder import Encoder\n", encoding="utf-8")

            model = analyze_directory(root, project_name="src-pkg")
            mod_names = {m.name for m in model.modules}
            self.assertIn("json", mod_names)
            self.assertIn("views", mod_names)
            pairs = {(e.source, e.target) for e in model.edges}
            self.assertIn(("views", "json"), pairs)

    def test_empty_repository(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            model = analyze_directory(tmp, project_name="empty-repo")
            self.assertEqual(model.modules, [])
            self.assertEqual(model.edges, [])
            self.assertEqual(model.total_files, 0)


if __name__ == "__main__":
    unittest.main()
