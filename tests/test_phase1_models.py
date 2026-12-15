"""Unit tests for Phase 1 independent architecture data models and CLI."""

import unittest

from codeinarchitectureout import (
    ArchitectureModel,
    ComponentNode,
    DependencyEdge,
    EdgeKind,
    FileNode,
    ModuleNode,
    PatternMatch,
)


class TestPhase1Models(unittest.TestCase):
    def test_architecture_model_counts(self) -> None:
        f1 = FileNode(path="app/main.py", language="python", loc=42, imports=["app.db"])
        f2 = FileNode(path="app/db.py", language="python", loc=58)
        mod = ModuleNode(
            id="app",
            name="App",
            layer="api",
            files=[f1, f2],
            components=[ComponentNode(id="c1", name="Router", file_path="app/main.py")],
        )
        edge = DependencyEdge(source="app", target="db", label="queries", kind=EdgeKind.STORAGE)
        pattern = PatternMatch(name="Layered", confidence=0.9, evidence=["api -> core -> db"])
        model = ArchitectureModel(
            project_name="Demo",
            source_type="github",
            modules=[mod],
            edges=[edge],
            patterns=[pattern],
        )
        self.assertEqual(model.total_files, 2)
        self.assertEqual(mod.total_loc, 100)
        self.assertEqual(model.edges[0].kind, EdgeKind.STORAGE)


if __name__ == "__main__":
    unittest.main()
