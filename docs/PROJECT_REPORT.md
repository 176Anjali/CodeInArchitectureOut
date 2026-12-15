# CodeInArchitectureOut — Final Academic Project Report

**Author:** U Anjali  
**Repository:** [https://github.com/176Anjali/CodeInArchitectureOut](https://github.com/176Anjali/CodeInArchitectureOut)  
**Website:** [https://176Anjali.github.io/CodeInArchitectureOut/](https://176Anjali.github.io/CodeInArchitectureOut/)  

---

## 1. Abstract
Modern software repositories grow rapidly in size and complexity, making manual architecture documentation error-prone and quickly outdated. **CodeInArchitectureOut** is an independent Python-based static architecture analysis and visualization tool that inspects local directories and public GitHub repositories (via in-memory zipball retrieval without local cloning) to generate hierarchical **L0 (System Context)**, **L1 (High-Level Module Architecture)**, and **L2 (Detailed Component Architecture)** Mermaid diagrams alongside grounded Markdown documentation (`ARCHITECTURE.md`). Unlike tools that require paid Large Language Model (LLM) APIs for core diagramming, CodeInArchitectureOut performs deterministic static analysis using Python's built-in `ast` module and extensible regex-based parsers for JavaScript, TypeScript, Java, Kotlin, and Go.

## 2. Introduction
Software architecture diagrams help developers onboard faster, reason about module boundaries, and detect unintended coupling. However, hand-drawn diagrams drift from the actual codebase as soon as new commits are merged. CodeInArchitectureOut bridges this gap by automating architecture extraction directly from source code and presenting it through both a Command-Line Interface (`codeinarchitectureout`) and an interactive **Cobalt & Electric Orange** Flask web interface.

## 3. Problem Statement
1. Manual architecture diagrams become outdated as codebases evolve.
2. Many modern diagramming tools require paid LLM API keys or send proprietary/local source code to external servers.
3. Analyzing a public GitHub repository typically requires cloning it to local storage first.
4. Flat folder-level graphs often fail to distinguish between UI, API, Core, and Infrastructure layers or label dependency types.

## 4. Objectives
- Build an independent, modular Python package (`codeinarchitectureout`) with zero runtime dependency on paid AI APIs.
- Support both local folder analysis and in-memory public GitHub repository analysis (no local `git clone`).
- Generate **L0**, **L1** (color-coded layers, distinct node shapes, labeled solid/dashed edges), and **L2** Mermaid diagrams.
- Provide grounded Markdown documentation (`ARCHITECTURE.md`) and `.mmd`, `.svg`, `.png`, and `.md` exports.
- Provide a composite GitHub Action (`action.yml`) for automated documentation updates.

## 5. Literature Survey
- **C4 Model (Simon Brown)**: Defines hierarchical abstraction levels (Context, Containers, Components, Code), which inspired the L0/L1/L2 separation in CodeInArchitectureOut.
- **Static Program Analysis & ASTs**: Abstract Syntax Trees (`ast` in Python) provide exact syntactic structure without executing untrusted code.
- **Mermaid.js**: Text-based diagramming syntax that renders cleanly in browsers, GitHub Markdown, and static documentation sites.

## 6. Existing System
Existing tools typically fall into two categories:
1. **LLM-based diagram generators**: Rely on external AI APIs, incur token costs, and may hallucinate components or relationships not present in source code.
2. **IDE-bound / Heavyweight static analyzers**: Require full project builds, language-specific compilers, or manual local cloning before analysis.

## 7. Proposed System
CodeInArchitectureOut provides a lightweight, deterministic alternative:
- **Zero local clone** for GitHub URLs via `GitHubMemoryFetcher` (`io.BytesIO` + `zipfile` with Zip Slip path-traversal protection).
- **Offline static analysis** using Python `ast` and extensible `BaseParser` interfaces.
- **Interactive Web UI** (`Flask` + `Mermaid.js`) with zoom/fit controls, documentation preview, and client-side exports.

## 8. System Requirements
- **Software**: Python `>=3.10`, `click`, `pydantic`, `flask`, `Mermaid.js` (browser).
- **Hardware**: Standard developer workstation (tested on Windows 10/11; < 50 MB peak memory for 100-file repositories).

## 9. System Architecture
```text
codeinarchitectureout/
├── cli.py                  # CLI: info, analyze, serve
├── models/architecture.py  # Pydantic models (ArchitectureModel, ModuleNode, DependencyEdge)
├── parsers/                # BaseParser, PythonAstParser, MultiLangParser
├── analyzers/              # GitHubMemoryFetcher, dependency.py, patterns.py
├── generators/             # L0/L1/L2 Mermaid & Markdown doc generators
└── web/app.py              # Cobalt & Electric Orange Flask Web UI
```

## 10. Methodology and Implementation
1. **Acquisition**: `analyze_directory` walks local files (ignoring `.git`, `venv`, `node_modules`, etc.); `analyze_github_repo` downloads the GitHub zipball into RAM, validates archive paths against Zip Slip, and extracts to an ephemeral `TemporaryDirectory`.
2. **Parsing**: `PythonAstParser` parses `.py` files with `ast.parse` (including relative imports `from . import ...`); `MultiLangParser` extracts imports and symbols for JS/TS, Java, Kotlin, and Go.
3. **Dependency & Pattern Analysis**: Unwraps `src/<pkg>/` layouts, resolves internal module edges (`FUNCTIONAL`, `CONFIG`, `UTILITY`, `STORAGE`), and detects patterns (`Layered Architecture`, `MVC / Web Application`, `Modular Monolith`) with explicit evidence.

## 11. Architecture Diagram Generation (L0, L1, L2)
- **L0 (System Context)**: Renders the target system and evidence-based external integrations (`HTTP / Web Clients`, `Database / Cache`, `GitHub API`) inferred from detected imports.
- **L1 (High-Level Architecture)**: Groups modules into `UI & PRESENTATION`, `API & SERVER`, `CORE & DOMAIN`, and `STORAGE & INFRA` subgraphs with distinct node shapes (stadium, cylinder, hexagon, rounded box) and labeled solid/dashed edges.
- **L2 (Detailed Component Architecture)**: Displays files and extracted classes/functions per module.

## 12. Technology Stack
- **Backend**: Python 3.10+, Click, Pydantic, Flask
- **Frontend**: HTML5, CSS3 (Cobalt `#3b82f6` & Electric Orange `#f97316`), JavaScript, Mermaid.js
- **Packaging & CI**: Hatchling (`pyproject.toml`), `unittest`, GitHub Actions

## 13. Module Description
- `models`: Defines `FileNode`, `ComponentNode`, `ModuleNode`, `DependencyEdge`, `PatternMatch`, and `ArchitectureModel`.
- `parsers`: Implements `BaseParser`, `PythonAstParser`, and `MultiLangParser`.
- `analyzers`: Implements `GitHubMemoryFetcher`, `analyze_directory`, `analyze_github_repo`, and `detect_patterns`.
- `generators`: Implements `generate_l0_mermaid`, `generate_l1_mermaid`, `generate_l2_mermaid`, and `generate_markdown_docs`.
- `web`: Serves the interactive UI and `/api/analyze` JSON endpoint.

## 14. Results and Discussion (Experimental Evaluation)
Evaluated across 5 real-world repositories (no LLM API key, no local `git clone` for GitHub targets):

| Repository | Source | Time | Modules | Files | Edges | Languages | Detected Patterns |
|---|---|---|---|---|---|---|---|
| **CodeInArchitectureOut** | Local | `0.02s` | 6 | 18 | 9 | `python` | Layered Architecture, MVC / Web Application, Modular Monolith |
| **176Anjali/CyberShield** | GitHub | `1.34s` | 1 | 1 | 0 | `python` | *(none — single-file repo)* |
| **pallets/flask** | GitHub (`src/` layout) | `1.90s` → `2.0s` | 4 → **6** | 83 | 0 → **7** | `python` | *(none)* |
| **ahmedkhaleel2004/gitdiagram** | GitHub | `8.71s` | 8 | 1591 | 10 | `javascript`, `python`, `typescript` | Modular Monolith |
| **google/gson** | GitHub | `2.29s` | 7 | 271 | 6 | `java` | Modular Monolith |

## 15. Testing and Evaluation
- **Automated Test Suite**: `python -m unittest discover -s tests -p "test_phase*.py" -v` → **23 / 23 tests passed** (`OK` in `0.588s`), covering models, parsers, analyzers, `src/`-layout regression, malformed/empty repos, Zip Slip security, Mermaid/Markdown generators, and Flask endpoints.
- **Clean Wheel Verification**: Built `codeinarchitectureout-1.0.0-py3-none-any.whl` and verified `import codeinarchitectureout`, `info`, and `analyze` in a fresh virtual environment.

## 16. Security Improvements
- Added explicit **Zip Slip (path traversal)** validation in `GitHubMemoryFetcher.open_in_memory` (`dest.is_relative_to(tmp_path)`), verified by `test_zip_slip_path_traversal_blocked`.
- Ephemeral temporary directories are automatically deleted immediately after analysis.

## 17. Limitations
- Non-Python languages (JS/TS, Java, Kotlin, Go) use regex-based import/symbol extraction rather than full AST parsing.
- Dynamic/runtime dependency injection and reflection are not captured by static analysis.
- Live GitHub Actions **GitHub Sync** in a separate external repository has not yet been executed end-to-end.

## 18. Future Enhancements
- Integrate full AST / Tree-sitter parsers for JS/TS, Java, Kotlin, and Go.
- Add optional AI-assisted L3 runtime process flow generation.

## 19. Conclusion
CodeInArchitectureOut successfully delivers an independent, fast, and deterministic architecture analysis and documentation tool. All 23 automated tests pass, and evaluation across five diverse repositories demonstrates practical performance and accuracy without requiring paid AI APIs.

## 20. References
1. Brown, S. *The C4 Model for Visualising Software Architecture*. https://c4model.com/
2. Python Software Foundation. *ast — Abstract Syntax Trees*. https://docs.python.org/3/library/ast.html
3. Mermaid.js Documentation. https://mermaid.js.org/
4. Pydantic Documentation. https://docs.pydantic.dev/
5. Flask Documentation. https://flask.palletsprojects.com/
