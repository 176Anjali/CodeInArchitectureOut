"""Independent Pydantic data models for CodeInArchitectureOut."""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


class EdgeKind(str, Enum):
    """Differentiates functional/runtime dependencies from non-functional/infra ones."""

    FUNCTIONAL = "functional"
    CONFIG = "config"
    UTILITY = "utility"
    STORAGE = "storage"


class FileNode(BaseModel):
    """Represents a single analyzed source file."""

    path: str
    language: str
    loc: int = 0
    imports: list[str] = Field(default_factory=list)
    symbols: list[str] = Field(default_factory=list)


class ComponentNode(BaseModel):
    """Represents a class, service, or logical component inside a module."""

    id: str
    name: str
    file_path: str
    kind: str = "component"


class ModuleNode(BaseModel):
    """Represents a top-level or logical module/directory."""

    id: str
    name: str
    layer: str = "core"
    files: list[FileNode] = Field(default_factory=list)
    components: list[ComponentNode] = Field(default_factory=list)

    @property
    def total_loc(self) -> int:
        return sum(f.loc for f in self.files)


class DependencyEdge(BaseModel):
    """Represents a directed dependency between two modules or components."""

    source: str
    target: str
    label: str = "depends on"
    kind: EdgeKind = EdgeKind.FUNCTIONAL
    weight: int = 1


class PatternMatch(BaseModel):
    """Represents a detected architectural pattern."""

    name: str
    confidence: float = 1.0
    evidence: list[str] = Field(default_factory=list)


class ArchitectureModel(BaseModel):
    """Top-level architecture snapshot produced by CodeInArchitectureOut."""

    project_name: str
    source_type: str = "local"  # "local" or "github"
    modules: list[ModuleNode] = Field(default_factory=list)
    edges: list[DependencyEdge] = Field(default_factory=list)
    patterns: list[PatternMatch] = Field(default_factory=list)

    @property
    def total_files(self) -> int:
        return sum(len(m.files) for m in self.modules)
