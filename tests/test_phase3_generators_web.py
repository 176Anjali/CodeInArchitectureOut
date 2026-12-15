"""Unit & integration tests for Phase 3 generators and Flask Web UI."""

from __future__ import annotations

import sys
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


class TestPhase3GeneratorsAndWeb(unittest.TestCase):
    def test_mermaid_l0_l1_l2_and_docs_on_real_repo(self) -> None:
        pkg_dir = Path(__file__).resolve().parent.parent / "codeinarchitectureout"
        model = analyze_directory(pkg_dir, project_name="CodeInArchitectureOut")

        l0 = generate_l0_mermaid(model)
        l1 = generate_l1_mermaid(model)
        l2 = generate_l2_mermaid(model, model.modules[0].name)
        docs = generate_markdown_docs(model)

        self.assertTrue(l0.startswith("flowchart TD"))
        self.assertIn("subgraph", l1)
        self.assertTrue(l2.startswith("flowchart TD"))
        self.assertIn("## Modules & Responsibilities", docs)
        self.assertIn("## Known Limitations", docs)

    def test_flask_web_endpoints(self) -> None:
        app = create_app()
        client = app.test_client()

        resp = client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"CodeInArchitectureOut", resp.data)

        pkg_dir = str(Path(__file__).resolve().parent.parent / "codeinarchitectureout")
        api_resp = client.post("/api/analyze", json={"target": pkg_dir})
        self.assertEqual(api_resp.status_code, 200)
        data = api_resp.get_json()
        self.assertIn("l0", data)
        self.assertIn("l1", data)
        self.assertIn("l2", data)
        self.assertIn("docs", data)
        self.assertGreater(data["stats"]["modules"], 0)

        bad_resp = client.post("/api/analyze", json={"target": ""})
        self.assertEqual(bad_resp.status_code, 400)

    def test_independence_from_archilens(self) -> None:
        self.assertNotIn("archilens", sys.modules)


if __name__ == "__main__":
    unittest.main()
