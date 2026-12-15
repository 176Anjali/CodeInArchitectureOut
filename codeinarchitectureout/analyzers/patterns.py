"""Independent architectural pattern detector."""

from __future__ import annotations

from codeinarchitectureout.models.architecture import ArchitectureModel, PatternMatch


def detect_patterns(model: ArchitectureModel) -> list[PatternMatch]:
    """Detect high-level architectural patterns from modules, layers, and edges."""
    patterns: list[PatternMatch] = []
    layers = {m.layer for m in model.modules}
    names = {m.name.lower() for m in model.modules}

    if len(layers) >= 3:
        patterns.append(
            PatternMatch(
                name="Layered Architecture",
                confidence=0.9,
                evidence=[f"Detected layers: {', '.join(sorted(layers))}"],
            )
        )

    if any(k in names for k in ("views", "templates", "models", "controllers", "routes")):
        patterns.append(
            PatternMatch(
                name="MVC / Web Application",
                confidence=0.85,
                evidence=[f"Web/MVC modules: {', '.join(sorted(names & {'views', 'templates', 'models', 'controllers', 'routes'}))}"],
            )
        )

    if len(model.modules) >= 3 and len(model.edges) >= 1:
        patterns.append(
            PatternMatch(
                name="Modular Monolith",
                confidence=0.8,
                evidence=[f"{len(model.modules)} modules connected by {len(model.edges)} dependency edges"],
            )
        )

    return patterns
