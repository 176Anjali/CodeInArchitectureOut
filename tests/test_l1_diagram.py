"""Regression tests for L1 Architecture diagram improvements."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from codeinarchitectureout.analyzers import analyze_directory
from codeinarchitectureout.generators import generate_l1_mermaid


class TestL1DiagramImprovements(unittest.TestCase):
    """Regression tests for L1 diagram fixes."""

    def test_test_classification_separate_from_infra(self) -> None:
        """Test modules should be classified as 'test' layer, not 'infra'."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "tests").mkdir()
            (root / "tests" / "test_foo.py").write_text("def test_foo(): pass", encoding="utf-8")
            (root / "src" / "app.py").parent.mkdir(parents=True)
            (root / "src" / "app.py").write_text("class App: pass", encoding="utf-8")

            model = analyze_directory(root)
            layers = {m.name: m.layer for m in model.modules}

            self.assertEqual(layers["tests"], "test")
            self.assertEqual(layers["src"], "core")

    def test_dynamic_layers_no_empty_subgraphs(self) -> None:
        """Only layers with modules should appear in the diagram."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "api").mkdir()
            (root / "api" / "routes.py").write_text("class Router: pass", encoding="utf-8")
            (root / "core").mkdir()
            (root / "core" / "domain.py").write_text("class User: pass", encoding="utf-8")

            model = analyze_directory(root)
            l1 = generate_l1_mermaid(model)

            # Should have only api and core layers
            self.assertIn("subgraph API_LAYER", l1)
            self.assertIn("subgraph CORE_LAYER", l1)
            # Should NOT have UI, INFRA, or TEST layers
            self.assertNotIn("subgraph UI_LAYER", l1)
            self.assertNotIn("subgraph INFRA_LAYER", l1)
            self.assertNotIn("subgraph TEST_LAYER", l1)

    def test_disconnected_nodes_still_appear_in_layer(self) -> None:
        """Modules with no dependencies should still appear in their layer."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "api").mkdir()
            (root / "api" / "routes.py").write_text("class Router: pass", encoding="utf-8")
            (root / "core").mkdir()
            (root / "core" / "domain.py").write_text("class User: pass", encoding="utf-8")
            # No imports between them = no edges

            model = analyze_directory(root)
            l1 = generate_l1_mermaid(model)

            # Both modules should appear in their respective subgraphs
            self.assertIn("api", l1)
            self.assertIn("core", l1)
            self.assertIn("subgraph API_LAYER", l1)
            self.assertIn("subgraph CORE_LAYER", l1)
            # No edges should be present
            self.assertNotIn("-->", l1.replace("-.->", ""))

    def test_consistent_node_shapes_per_layer(self) -> None:
        """Node shapes should be consistent per layer, not based on name keywords."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # UI layer - should use rounded rect (["label"])
            (root / "ui").mkdir()
            (root / "ui" / "components.py").write_text("class Button: pass", encoding="utf-8")
            # API layer - should use rounded rect (["label"])
            (root / "api").mkdir()
            (root / "api" / "routes.py").write_text("class Router: pass", encoding="utf-8")
            # Core layer - should use rectangle ("label")
            (root / "core").mkdir()
            (root / "core" / "domain.py").write_text("class User: pass", encoding="utf-8")
            # Infra layer - should use stadium [("label")]
            (root / "infra").mkdir()
            (root / "infra" / "db.py").write_text("class Database: pass", encoding="utf-8")
            # Test layer - should use hexagon {{"label"}}
            (root / "tests").mkdir()
            (root / "tests" / "test_foo.py").write_text("def test_foo(): pass", encoding="utf-8")

            model = analyze_directory(root)
            l1 = generate_l1_mermaid(model)

            # UI layer - rounded rect (["label"])
            self.assertIn('ui(["ui', l1)
            # API layer - rounded rect (["label"])
            self.assertIn('api(["api', l1)
            # Core layer - rectangle ("label")
            self.assertIn('core("core', l1)
            # Infra layer - stadium [("label")]
            self.assertIn('infra[("infra', l1)
            # Test layer - hexagon {{"label"}}
            self.assertIn('tests{{"tests', l1)

    def test_dependency_edges_rendered_with_labels(self) -> None:
        """Edges should be rendered with proper labels and arrow types."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "api").mkdir()
            (root / "api" / "routes.py").write_text(
                "from core import domain\nfrom infra import db\nclass Router: pass",
                encoding="utf-8",
            )
            (root / "core").mkdir()
            (root / "core" / "domain.py").write_text("class User: pass", encoding="utf-8")
            (root / "infra").mkdir()
            (root / "infra" / "db.py").write_text("class Database: pass", encoding="utf-8")

            model = analyze_directory(root)
            l1 = generate_l1_mermaid(model)

            # Should have edges from api to core and infra
            self.assertIn("api -->|depends on| core", l1)
            self.assertIn("api -->|depends on| infra", l1)
            # Edge kind should be functional (solid arrow)
            self.assertNotIn("-.->", l1)  # No dashed edges for functional deps

    def test_config_and_utility_edges_use_dashed_arrows(self) -> None:
        """Config and utility edges should use dashed arrows."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "api").mkdir()
            # Import config and util modules
            (root / "api" / "routes.py").write_text(
                "from config import settings\nfrom util import helpers\nclass Router: pass",
                encoding="utf-8",
            )
            (root / "config").mkdir()
            (root / "config" / "settings.py").write_text("CONFIG = 1", encoding="utf-8")
            (root / "util").mkdir()
            (root / "util" / "helpers.py").write_text("def help(): pass", encoding="utf-8")

            model = analyze_directory(root)
            l1 = generate_l1_mermaid(model)

            # Config edge should be dashed
            self.assertIn("api -.-", l1)  # Dashed arrow
            # Utility edge should be dashed
            self.assertIn("api -.-", l1)

    def test_layer_ordering_consistent(self) -> None:
        """Layers should appear in consistent order: ui, api, core, infra, test."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # Create in random order
            (root / "tests").mkdir()
            (root / "tests" / "test_foo.py").write_text("def test_foo(): pass", encoding="utf-8")
            (root / "ui").mkdir()
            (root / "ui" / "components.py").write_text("class Button: pass", encoding="utf-8")
            (root / "infra").mkdir()
            (root / "infra" / "db.py").write_text("class Database: pass", encoding="utf-8")
            (root / "core").mkdir()
            (root / "core" / "domain.py").write_text("class User: pass", encoding="utf-8")
            (root / "api").mkdir()
            (root / "api" / "routes.py").write_text("class Router: pass", encoding="utf-8")

            model = analyze_directory(root)
            l1 = generate_l1_mermaid(model)

            # Find positions of subgraph declarations
            ui_pos = l1.find("subgraph UI_LAYER")
            api_pos = l1.find("subgraph API_LAYER")
            core_pos = l1.find("subgraph CORE_LAYER")
            infra_pos = l1.find("subgraph INFRA_LAYER")
            test_pos = l1.find("subgraph TEST_LAYER")

            # All should be present
            self.assertNotEqual(ui_pos, -1)
            self.assertNotEqual(api_pos, -1)
            self.assertNotEqual(core_pos, -1)
            self.assertNotEqual(infra_pos, -1)
            self.assertNotEqual(test_pos, -1)

            # Order should be ui < api < core < infra < test
            self.assertLess(ui_pos, api_pos)
            self.assertLess(api_pos, core_pos)
            self.assertLess(core_pos, infra_pos)
            self.assertLess(infra_pos, test_pos)

    def test_layout_hints_present(self) -> None:
        """Diagram should include layout hints for better spacing."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "api").mkdir()
            (root / "api" / "routes.py").write_text("class Router: pass", encoding="utf-8")

            model = analyze_directory(root)
            l1 = generate_l1_mermaid(model)

            self.assertIn("direction TD", l1)
            self.assertIn("ranksep:", l1)
            self.assertIn("nodesep:", l1)

    def test_single_module_no_empty_layers(self) -> None:
        """Single module should not create empty layer subgraphs."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "api").mkdir()
            (root / "api" / "routes.py").write_text("class Router: pass", encoding="utf-8")

            model = analyze_directory(root)
            l1 = generate_l1_mermaid(model)

            # Only API layer should appear
            self.assertIn("subgraph API_LAYER", l1)
            self.assertNotIn("subgraph UI_LAYER", l1)
            self.assertNotIn("subgraph CORE_LAYER", l1)
            self.assertNotIn("subgraph INFRA_LAYER", l1)
            self.assertNotIn("subgraph TEST_LAYER", l1)

    def test_unknown_layer_fallback(self) -> None:
        """Unknown layer should fall back to core styling."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "custom").mkdir()
            (root / "custom" / "module.py").write_text("class Custom: pass", encoding="utf-8")
            # Manually set layer to unknown value by patching
            model = analyze_directory(root)
            # Override layer to test fallback
            model.modules[0].layer = "unknown_layer"
            l1 = generate_l1_mermaid(model)

            # Should still render without error
            self.assertIn("custom", l1)
            self.assertIn("subgraph", l1)


if __name__ == "__main__":
    unittest.main()
