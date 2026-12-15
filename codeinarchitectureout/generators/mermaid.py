"""Independent L0, L1, and L2 Mermaid diagram generators."""

from __future__ import annotations

import re

from codeinarchitectureout.models.architecture import ArchitectureModel, EdgeKind


def _safe_id(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9_]", "_", name) or "node"


def generate_l0_mermaid(model: ArchitectureModel) -> str:
    """L0: System Context diagram showing the system and detected external integrations."""
    lines = ["flowchart TD"]
    sys_id = "SYSTEM"
    lines.append(f'    {sys_id}(["{model.project_name}<br/>({model.total_files} files, {len(model.modules)} modules)"])')

    all_imports = {imp.lower() for m in model.modules for f in m.files for imp in f.imports}
    externals: list[tuple[str, str, str]] = []
    if any(k in imp for imp in all_imports for k in ("flask", "fastapi", "django", "http", "urllib", "requests")):
        externals.append(("EXT_HTTP", "HTTP / Web Clients", "serves / calls"))
    if any(k in imp for imp in all_imports for k in ("sqlite", "psycopg", "pymysql", "sqlalchemy", "redis")):
        externals.append(("EXT_DB", "Database / Cache", "persists / queries"))
    if model.source_type == "github" or any("github" in imp for imp in all_imports):
        externals.append(("EXT_GH", "GitHub API", "fetches repo"))

    if not externals:
        externals.append(("EXT_USER", "Developer / CLI", "analyzes"))

    for eid, label, rel in externals:
        shape = f'{eid}[("{label}")]' if "Database" in label else f'{eid}["{label}"]'
        lines.append(f"    {shape}")
        lines.append(f"    {sys_id} -->|{rel}| {eid}")

    lines.append("    style SYSTEM fill:#1d4ed8,stroke:#60a5fa,color:#ffffff,stroke-width:2px")
    return "\n".join(lines)


def generate_l1_mermaid(model: ArchitectureModel) -> str:
    """L1: High-Level Architecture with color-coded layers, distinct shapes, and labeled edges."""
    layer_meta = [
        ("ui", "UI_LAYER", "UI & PRESENTATION"),
        ("api", "API_LAYER", "API & SERVER"),
        ("core", "CORE_LAYER", "CORE & DOMAIN"),
        ("infra", "INFRA_LAYER", "STORAGE & INFRA"),
    ]
    buckets: dict[str, list[str]] = {lid: [] for _, lid, _ in layer_meta}

    for mod in model.modules:
        nid = _safe_id(mod.id)
        label = f"{mod.name}<br/>{mod.total_loc} LOC"
        lid = next((l_id for key, l_id, _ in layer_meta if key == mod.layer), "CORE_LAYER")
        low = mod.name.lower()
        if any(k in low for k in ("db", "store", "cache", "redis", "sql", "model")):
            decl = f'{nid}[("{label}")]:::{lid}'
        elif any(k in low for k in ("conf", "config", "env", "hook", "middleware")):
            decl = f'{nid}{{{{"{label}"}}}}:::{lid}'
        elif lid in ("UI_LAYER", "API_LAYER"):
            decl = f'{nid}(["{label}"]):::{lid}'
        else:
            decl = f'{nid}("{label}"):::{lid}'
        buckets[lid].append(decl)

    lines = ["flowchart TD"]
    for _, lid, title in layer_meta:
        if buckets[lid]:
            lines.append(f'    subgraph {lid}["{title}"]')
            for decl in buckets[lid]:
                lines.append(f"        {decl}")
            lines.append("    end")

    for edge in model.edges:
        src = _safe_id(edge.source)
        dst = _safe_id(edge.target)
        arrow = "-.->" if edge.kind in (EdgeKind.CONFIG, EdgeKind.UTILITY) else "-->"
        lines.append(f"    {src} {arrow}|{edge.label}| {dst}")

    lines.extend([
        "    classDef UI_LAYER fill:#1d4ed8,stroke:#60a5fa,color:#ffffff,stroke-width:1.5px",
        "    classDef API_LAYER fill:#c2410c,stroke:#fb923c,color:#ffffff,stroke-width:1.5px",
        "    classDef CORE_LAYER fill:#0369a1,stroke:#38bdf8,color:#ffffff,stroke-width:1.5px",
        "    classDef INFRA_LAYER fill:#6d28d9,stroke:#c4b5fd,color:#ffffff,stroke-width:1.5px",
        "    style UI_LAYER fill:#0f1d3a,stroke:#3b82f6,stroke-width:1.5px,color:#93c5fd",
        "    style API_LAYER fill:#1e1429,stroke:#f97316,stroke-width:1.5px,color:#fdba74",
        "    style CORE_LAYER fill:#0c1a2b,stroke:#38bdf8,stroke-width:1.5px,color:#7dd3fc",
        "    style INFRA_LAYER fill:#141824,stroke:#a78bfa,stroke-width:1.5px,color:#c4b5fd",
    ])
    return "\n".join(lines)


def generate_l2_mermaid(model: ArchitectureModel, module_name: str) -> str:
    """L2: Detailed Component Architecture for a specific module."""
    mod = next((m for m in model.modules if m.name == module_name), None)
    if mod is None:
        return f'flowchart TD\n    EMPTY["Module {module_name} not found"]'

    lines = ["flowchart TD"]
    for fnode in mod.files[:20]:
        fid = _safe_id(fnode.path)
        fname = fnode.path.split("/")[-1]
        lines.append(f'    {fid}["{fname} ({fnode.loc} LOC)"]')
        comps = [c for c in mod.components if c.file_path == fnode.path][:8]
        for comp in comps:
            cid = _safe_id(comp.id)
            lines.append(f'    {cid}("{comp.name}")')
            lines.append(f"    {fid} --> {cid}")

    return "\n".join(lines)
