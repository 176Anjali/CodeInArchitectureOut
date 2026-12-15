"""Phase 3 comprehensive quality review tests."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

from codeinarchitectureout.analyzers import analyze_directory
from codeinarchitectureout.generators import (
    generate_l0_mermaid,
    generate_l1_mermaid,
    generate_l2_mermaid,
    generate_markdown_docs,
)
from codeinarchitectureout.web import create_app


class TestPhase3Review(unittest.TestCase):
    def test_python_repo_l0_l1_l2_and_docs(self) -> None:
        pkg_dir = Path(__file__).resolve().parent.parent / "codeinarchitectureout"
        model = analyze_directory(pkg_dir, project_name="CodeInArchitectureOut")
        l0 = generate_l0_mermaid(model)
        l1 = generate_l1_mermaid(model)
        l2 = generate_l2_mermaid(model, "analyzers")
        docs = generate_markdown_docs(model)

        self.assertTrue(l0.startswith("flowchart TD"))
        self.assertNotIn("Database / Cache", l0)  # no DB imports in codeinarchitectureout
        self.assertIn("subgraph", l1)
        self.assertIn("GitHubMemoryFetcher", l2)
        self.assertIn("## Known Limitations", docs)

    def test_js_ts_project(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "pages").mkdir()
            (root / "services").mkdir()
            (root / "pages" / "Home.tsx").write_text("import { fetchApi } from '../services/api';\nfunction Home() {}\n", encoding="utf-8")
            (root / "services" / "api.ts").write_text("export function fetchApi() {}\n", encoding="utf-8")

            model = analyze_directory(root, project_name="ts-app")
            l1 = generate_l1_mermaid(model)
            self.assertIn("UI_LAYER", l1)
            self.assertIn("pages", l1)
            self.assertIn("services", l1)

    def test_mixed_language_project(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "api").mkdir()
            (root / "ui").mkdir()
            (root / "worker").mkdir()
            (root / "api" / "server.py").write_text("import flask\nclass Server:\n    pass\n", encoding="utf-8")
            (root / "ui" / "app.js").write_text("import './api/server';\nfunction App() {}\n", encoding="utf-8")
            (root / "worker" / "main.go").write_text('package main\nfunc run() {}\n', encoding="utf-8")

            model = analyze_directory(root, project_name="mixed-app")
            l0 = generate_l0_mermaid(model)
            self.assertIn("HTTP / Web Clients", l0)  # evidence-based from `import flask`
            docs = generate_markdown_docs(model)
            self.assertIn("go", docs)
            self.assertIn("javascript", docs)
            self.assertIn("python", docs)

    def test_web_ui_features_and_independence(self) -> None:
        app = create_app()
        client = app.test_client()
        html = client.get("/").data.decode("utf-8")
        self.assertIn("GitHub Sync Setup", html)
        self.assertIn(".mmd", html)
        self.assertIn(".svg", html)
        self.assertIn(".png", html)
        self.assertIn(".md", html)
        self.assertNotIn("archilens", sys.modules)


if __name__ == "__main__":
    unittest.main()
