"""Independent Markdown architecture documentation generator."""

from __future__ import annotations

from codeinarchitectureout.generators.mermaid import generate_l0_mermaid, generate_l1_mermaid
from codeinarchitectureout.models.architecture import ArchitectureModel


def generate_markdown_docs(model: ArchitectureModel) -> str:
    """Generate grounded Markdown architecture documentation from an ArchitectureModel."""
    langs = sorted({f.language for m in model.modules for f in m.files})
    total_loc = sum(m.total_loc for m in model.modules)

    lines = [
        f"# {model.project_name} — Architecture Documentation",
        "",
        "## Overview",
        f"- **Source Type**: `{model.source_type}`",
        f"- **Modules**: {len(model.modules)}",
        f"- **Files Analyzed**: {model.total_files}",
        f"- **Total Lines of Code**: {total_loc}",
        f"- **Languages Detected**: {', '.join(langs) if langs else 'None'}",
        "",
        "## L0 — System Context",
        "```mermaid",
        generate_l0_mermaid(model),
        "```",
        "",
        "## L1 — High-Level Module Architecture",
        "```mermaid",
        generate_l1_mermaid(model),
        "```",
        "",
        "## Modules & Responsibilities",
    ]

    for mod in model.modules:
        comp_names = [c.name for c in mod.components[:8]]
        comp_str = ", ".join(comp_names) if comp_names else "No top-level symbols extracted"
        lines.append(f"- **`{mod.name}`** (`{mod.layer}` layer, {len(mod.files)} files, {mod.total_loc} LOC): {comp_str}")

    lines.extend(["", "## Dependency Relationships"])
    if model.edges:
        for edge in model.edges:
            lines.append(f"- `{edge.source}` —*{edge.label}* (`{edge.kind.value}`)→ `{edge.target}` (weight: {edge.weight})")
    else:
        lines.append("- No internal module-to-module dependencies detected.")

    lines.extend(["", "## Detected Architectural Patterns"])
    if model.patterns:
        for pat in model.patterns:
            ev = "; ".join(pat.evidence)
            lines.append(f"- **{pat.name}** (confidence: {pat.confidence:.0%}): {ev}")
    else:
        lines.append("- No multi-module architectural pattern detected.")

    lines.extend([
        "",
        "## Known Limitations",
        "- Python files use full `ast` parsing; JS/TS, Java, Kotlin, and Go use regex-based import/symbol extraction.",
        "- Dynamic/runtime dependency injection and reflection are not captured by static analysis.",
    ])
    return "\n".join(lines)
