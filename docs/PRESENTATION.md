# CodeInArchitectureOut — Project Presentation

---

## Slide 1: Title
**CodeInArchitectureOut**  
*Independent Software Architecture Analysis & Mermaid Visualization*  
- **Author:** U Anjali  
- **Repository:** https://github.com/176Anjali/CodeInArchitectureOut  
- **Website:** https://176Anjali.github.io/CodeInArchitectureOut/  

---

## Slide 2: Abstract
- Automated static-analysis tool for local folders and public GitHub repositories.
- Generates hierarchical **L0, L1, and L2 Mermaid diagrams** and **Markdown documentation**.
- Runs **100% offline** for core analysis—no paid LLM API key required.
- Analyzes GitHub URLs **in memory** via zipball API with zero local `git clone`.

---

## Slide 3: Introduction
- Modern codebases evolve rapidly, causing manual architecture diagrams to become outdated.
- Developers need a fast, deterministic way to visualize modules, layers, and dependencies.
- **CodeInArchitectureOut** provides both a CLI (`codeinarchitectureout`) and an interactive Web UI.

---

## Slide 4: Problem Statement
1. Manual architecture diagrams drift from the actual codebase.
2. AI-only diagram tools require paid APIs and can hallucinate components.
3. Cloning every public repository locally wastes disk space and time.
4. Flat folder graphs fail to show architectural layers or dependency roles.

---

## Slide 5: Objectives
- Build an independent Python package (`codeinarchitectureout`).
- Support local folders and public GitHub URLs (in-memory zipball).
- Generate L0 (Context), L1 (Layered Architecture), and L2 (Component) Mermaid diagrams.
- Export `.mmd`, `.svg`, `.png`, and `ARCHITECTURE.md`.

---

## Slide 6: Existing System
- **LLM-Based Tools**: Depend on external paid APIs; prone to non-deterministic outputs.
- **Heavyweight Analyzers**: Require local clones, full builds, or language-specific compilers.

---

## Slide 7: Proposed System
- **Deterministic Static Analysis**: Python `ast` + extensible `BaseParser` for JS/TS, Java, Kotlin, Go.
- **In-Memory GitHub Fetcher**: Downloads zipball into RAM (`io.BytesIO`) with Zip Slip protection.
- **Cobalt & Electric Orange Web UI**: Interactive tabs, zoom/fit, and one-click exports.

---

## Slide 8: System Architecture
- **CLI (`cli.py`)**: `info`, `analyze`, `serve`
- **Models (`models/architecture.py`)**: `ArchitectureModel`, `ModuleNode`, `DependencyEdge`
- **Parsers (`parsers/`)**: `PythonAstParser`, `MultiLangParser`
- **Analyzers (`analyzers/`)**: `GitHubMemoryFetcher`, `dependency.py`, `patterns.py`
- **Generators (`generators/`)**: `mermaid.py` (L0/L1/L2), `docs_gen.py` (`ARCHITECTURE.md`)
- **Web (`web/app.py`)**: Flask + Mermaid.js UI

---

## Slide 9: Methodology
1. **Acquire**: Local directory walk or GitHub zipball in RAM.
2. **Parse**: Extract imports, classes, functions, and LOC.
3. **Analyze**: Unwrap `src/` layouts, classify layers (`ui`, `api`, `core`, `infra`), resolve edges, detect patterns.
4. **Generate**: Render L0/L1/L2 Mermaid diagrams and grounded Markdown docs.

---

## Slide 10: Technology Stack
- **Language**: Python 3.10+
- **Core Libraries**: `click`, `pydantic`, `flask`
- **Frontend**: HTML5, CSS3, JavaScript, `Mermaid.js`
- **Packaging & Testing**: `hatchling`, `unittest`, GitHub Actions

---

## Slide 11: Implementation Highlights
- **L0**: Evidence-based external integrations (`HTTP / Web Clients`, `Database / Cache`, `GitHub API`).
- **L1**: Color-coded subgraphs, distinct node shapes (stadium, cylinder, hexagon, box), labeled solid/dashed edges.
- **L2**: File-to-component breakdown per module.
- **Security**: Zip Slip path-traversal validation before archive extraction.

---

## Slide 12: Results and Discussion
| Repository | Time | Modules | Files | Edges |
|---|---|---|---|---|
| CodeInArchitectureOut (local) | `0.02s` | 6 | 18 | 9 |
| 176Anjali/CyberShield | `1.34s` | 1 | 1 | 0 |
| pallets/flask (`src/` layout) | `~2.0s` | 6 | 83 | 7 |
| ahmedkhaleel2004/gitdiagram | `8.71s` | 8 | 1591 | 10 |
| google/gson (Java) | `2.29s` | 7 | 271 | 6 |

- **23 / 23** automated unit, integration, regression, and security tests passing.

---

## Slide 13: Advantages and Limitations
- **Advantages**: Fast, deterministic, zero LLM cost, no local clone for GitHub URLs, clean exports.
- **Limitations**: Non-Python languages use regex-based extraction; dynamic runtime DI is not captured.

---

## Slide 14: Future Enhancements
- Full AST / Tree-sitter parsers for JS/TS, Java, Kotlin, and Go.
- Optional AI-assisted L3 runtime process flow diagrams.

---

## Slide 15: Conclusion and References
- **Conclusion**: CodeInArchitectureOut delivers a reliable, independent architecture visualization and documentation tool.
- **References**:
  - Simon Brown, *The C4 Model* (https://c4model.com/)
  - Python `ast` Documentation (https://docs.python.org/3/library/ast.html)
  - Mermaid.js (https://mermaid.js.org/)
