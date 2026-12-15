"""Independent L0, L1, and L2 Mermaid diagram generators."""

from __future__ import annotations

import re
from typing import Any

from codeinarchitectureout.models.architecture import ArchitectureModel, EdgeKind


def _safe_id(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9_]", "_", name) or "node"


# Layer configuration: defines display order, label, colors, and shapes
_LAYER_CONFIG: dict[str, dict[str, Any]] = {
    "ui": {
        "order": 0,
        "label": "UI & PRESENTATION",
        "fill": "#1d4ed8",
        "stroke": "#60a5fa",
        "subgraph_fill": "#0f1d3a",
        "subgraph_stroke": "#3b82f6",
        "subgraph_color": "#93c5fd",
        "shape": "rounded",      # (["label"])
    },
    "api": {
        "order": 1,
        "label": "API & SERVER",
        "fill": "#c2410c",
        "stroke": "#fb923c",
        "subgraph_fill": "#1e1429",
        "subgraph_stroke": "#f97316",
        "subgraph_color": "#fdba74",
        "shape": "rounded",      # (["label"])
    },
    "core": {
        "order": 2,
        "label": "CORE & DOMAIN",
        "fill": "#0369a1",
        "stroke": "#38bdf8",
        "subgraph_fill": "#0c1a2b",
        "subgraph_stroke": "#38bdf8",
        "subgraph_color": "#7dd3fc",
        "shape": "rectangle",    # ("label")
    },
    "infra": {
        "order": 3,
        "label": "STORAGE & INFRA",
        "fill": "#6d28d9",
        "stroke": "#c4b5fd",
        "subgraph_fill": "#141824",
        "subgraph_stroke": "#a78bfa",
        "subgraph_color": "#c4b5fd",
        "shape": "stadium",      # [("label")]
    },
    "test": {
        "order": 4,
        "label": "TESTING",
        "fill": "#166534",
        "stroke": "#4ade80",
        "subgraph_fill": "#052e16",
        "subgraph_stroke": "#22c55e",
        "subgraph_color": "#86efac",
        "shape": "hexagon",      # {{"label"}}
    },
}


def _get_layer_config(layer: str) -> dict[str, Any]:
    """Get layer configuration with fallback to core."""
    return _LAYER_CONFIG.get(layer, _LAYER_CONFIG["core"])


def _get_detected_layers(model: ArchitectureModel) -> list[str]:
    """Get layers that actually have modules, ordered by display priority."""
    present_layers = {mod.layer for mod in model.modules}
    # Sort by configured order, unknown layers go to the end
    return sorted(
        present_layers,
        key=lambda layer: _LAYER_CONFIG.get(layer, {}).get("order", 99),
    )


_SHAPE_TEMPLATES = {
    "rounded": '{nid}(["{label}"]):::{class_name}',
    "stadium": '{nid}[("{label}")]:::{class_name}',
    "hexagon": '{nid}{{{{"{label}"}}}}:::{class_name}',
    "rectangle": '{nid}("{label}"):::{class_name}',
}


def _node_declaration(nid: str, label: str, layer: str) -> str:
    """Generate Mermaid node declaration with layer-appropriate shape."""
    cfg = _get_layer_config(layer)
    shape = cfg["shape"]
    class_name = f"{layer.upper()}_LAYER"
    template = _SHAPE_TEMPLATES.get(shape, _SHAPE_TEMPLATES["rectangle"])
    return template.format(nid=nid, label=label, class_name=class_name)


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
    """L1: High-Level Architecture with dynamic layers, consistent shapes, and labeled edges."""
    detected_layers = _get_detected_layers(model)
    if not detected_layers:
        return "flowchart TD\n    EMPTY[\"No modules detected\"]"

    # Group modules by layer
    buckets: dict[str, list[str]] = {layer: [] for layer in detected_layers}
    for mod in model.modules:
        nid = _safe_id(mod.id)
        label = f"{mod.name}<br/>{mod.total_loc} LOC"
        decl = _node_declaration(nid, label, mod.layer)
        buckets[mod.layer].append(decl)

    lines = ["flowchart TD"]
    # Add graph layout hints for better spacing
    lines.append("    %% Layout configuration")
    lines.append("    direction TD")
    lines.append("    ranksep: 80")
    lines.append("    nodesep: 40")

    # Render subgraphs for each detected layer (only if they have modules)
    for layer in detected_layers:
        if not buckets[layer]:
            continue
        cfg = _get_layer_config(layer)
        class_name = f"{layer.upper()}_LAYER"
        lines.append(f'    subgraph {class_name}["{cfg["label"]}"]')
        for decl in buckets[layer]:
            lines.append(f"        {decl}")
        lines.append("    end")

    # Render edges
    for edge in model.edges:
        src = _safe_id(edge.source)
        dst = _safe_id(edge.target)
        arrow = "-.->" if edge.kind in (EdgeKind.CONFIG, EdgeKind.UTILITY) else "-->"
        lines.append(f"    {src} {arrow}|{edge.label}| {dst}")

    # Add classDef styles for all detected layers
    for layer in detected_layers:
        cfg = _get_layer_config(layer)
        class_name = f"{layer.upper()}_LAYER"
        lines.append(
            f"    classDef {class_name} fill:{cfg['fill']},stroke:{cfg['stroke']},"
            f"color:#ffffff,stroke-width:1.5px"
        )
        lines.append(
            f"    style {class_name} fill:{cfg['subgraph_fill']},stroke:{cfg['subgraph_stroke']},"
            f"stroke-width:1.5px,color:{cfg['subgraph_color']}"
        )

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
