"""CodeInArchitectureOut — Independent software architecture analysis and visualization."""

from codeinarchitectureout.models.architecture import (
    ArchitectureModel,
    ComponentNode,
    DependencyEdge,
    EdgeKind,
    FileNode,
    ModuleNode,
    PatternMatch,
)

__version__ = "1.0.0"

__all__ = [
    "__version__",
    "ArchitectureModel",
    "ComponentNode",
    "DependencyEdge",
    "EdgeKind",
    "FileNode",
    "ModuleNode",
    "PatternMatch",
]
