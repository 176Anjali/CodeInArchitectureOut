"""Independent local & GitHub dependency, module, and component analyzer."""

from __future__ import annotations

from pathlib import Path

from codeinarchitectureout.analyzers.github_repo import GitHubMemoryFetcher
from codeinarchitectureout.analyzers.patterns import detect_patterns
from codeinarchitectureout.models.architecture import (
    ArchitectureModel,
    ComponentNode,
    DependencyEdge,
    EdgeKind,
    FileNode,
    ModuleNode,
)
from codeinarchitectureout.parsers import MultiLangParser, PythonAstParser

_IGNORE_DIRS = {
    ".git",
    "venv",
    ".venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    "dist",
    "build",
    ".archilens",
}

_EXT_LANG = {
    ".py": "python",
    ".js": "javascript",
    ".jsx": "javascript",
    ".mjs": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".java": "java",
    ".kt": "kotlin",
    ".go": "go",
}


def _classify_layer(module_name: str) -> str:
    low = module_name.lower()
    if any(k in low for k in ("test", "tests", "spec", "specs", "__test__")):
        return "test"
    if any(k in low for k in ("ui", "view", "page", "component", "template", "web", "app", "frontend")):
        return "ui"
    if any(k in low for k in ("api", "server", "route", "controller", "endpoint", "cli")):
        return "api"
    if any(k in low for k in ("db", "store", "cache", "model", "conf", "config", "infra")):
        return "infra"
    return "core"


def _classify_edge(target_name: str) -> tuple[str, EdgeKind]:
    low = target_name.lower()
    if any(k in low for k in ("conf", "config", "settings", "env")):
        return "configures", EdgeKind.CONFIG
    if any(k in low for k in ("db", "store", "cache", "model", "sql", "repo")):
        return "queries", EdgeKind.STORAGE
    if any(k in low for k in ("util", "helper", "common", "shared")):
        return "uses helpers", EdgeKind.UTILITY
    if any(k in low for k in ("view", "route", "api", "server", "controller")):
        return "routes to", EdgeKind.FUNCTIONAL
    if any(k in low for k in ("ui", "template", "render", "component", "web")):
        return "renders", EdgeKind.FUNCTIONAL
    return "depends on", EdgeKind.FUNCTIONAL


def analyze_directory(
    root_path: str | Path,
    project_name: str | None = None,
    source_type: str = "local",
) -> ArchitectureModel:
    """Analyze a local directory and build an independent ArchitectureModel."""
    root = Path(root_path).resolve()
    py_parser = PythonAstParser()
    modules_map: dict[str, ModuleNode] = {}

    for file_path in root.rglob("*"):
        if not file_path.is_file():
            continue
        if any(part in _IGNORE_DIRS for part in file_path.parts):
            continue
        lang = _EXT_LANG.get(file_path.suffix.lower())
        if not lang:
            continue

        rel = file_path.relative_to(root)
        parts = rel.parts
        if len(parts) >= 4 and parts[0] == "src":
            mod_name = parts[2]
        elif len(parts) >= 3 and parts[0] == "src":
            mod_name = parts[1]
        elif len(parts) > 1:
            mod_name = parts[0]
        else:
            mod_name = "root"
        if mod_name not in modules_map:
            modules_map[mod_name] = ModuleNode(
                id=mod_name,
                name=mod_name,
                layer=_classify_layer(mod_name),
            )

        try:
            source = file_path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue

        parsed = py_parser.parse(source) if lang == "python" else MultiLangParser(lang).parse(source)
        rel_str = rel.as_posix()
        modules_map[mod_name].files.append(
            FileNode(
                path=rel_str,
                language=parsed.language,
                loc=parsed.loc,
                imports=parsed.imports,
                symbols=parsed.symbols,
            )
        )
        for sym in parsed.symbols:
            modules_map[mod_name].components.append(
                ComponentNode(
                    id=f"{mod_name}.{sym}",
                    name=sym,
                    file_path=rel_str,
                )
            )

    # Resolve internal module-to-module dependencies
    module_names = set(modules_map.keys())
    edge_weights: dict[tuple[str, str], int] = {}
    for mod_name, mod in modules_map.items():
        for fnode in mod.files:
            for imp in fnode.imports:
                parts = [p for p in imp.replace("/", ".").split(".") if p]  # type: ignore[assignment]
                for part in parts:
                    if part in module_names and part != mod_name:
                        key = (mod_name, part)
                        edge_weights[key] = edge_weights.get(key, 0) + 1
                        break

    edges: list[DependencyEdge] = []
    for (src, dst), weight in sorted(edge_weights.items()):
        label, kind = _classify_edge(dst)
        edges.append(DependencyEdge(source=src, target=dst, label=label, kind=kind, weight=weight))

    model = ArchitectureModel(
        project_name=project_name or root.name,
        source_type=source_type,
        modules=list(modules_map.values()),
        edges=edges,
    )
    model.patterns = detect_patterns(model)
    return model


def analyze_github_repo(repo_url: str, branch: str | None = None) -> ArchitectureModel:
    """Analyze a public GitHub repository in memory without local cloning."""
    fetcher = GitHubMemoryFetcher()
    with fetcher.open_in_memory(repo_url, branch=branch) as (repo_root, owner, repo):
        return analyze_directory(repo_root, project_name=f"{owner}/{repo}", source_type="github")
