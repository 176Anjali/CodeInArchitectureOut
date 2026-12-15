# CodeInArchitectureOut

**Independent software architecture analysis, Mermaid diagram generation, and documentation tool for local folders and public GitHub repositories.**

🌐 **Website:** [CodeInArchitectureOut Website](https://176Anjali.github.io/CodeInArchitectureOut/)  
📦 **Repository:** [GitHub Repository](https://github.com/176Anjali/CodeInArchitectureOut)

---

## Table of Contents

- [Overview](#overview)
- [Problem Statement](#problem-statement)
- [Key Features](#key-features)
- [How It Works](#how-it-works)
- [Architecture Diagram Levels (L0, L1, L2)](#architecture-diagram-levels-l0-l1-l2)
- [Supported Programming Languages](#supported-programming-languages)
- [Technology Stack](#technology-stack)
- [Installation and Setup](#installation-and-setup)
- [How to Run](#how-to-run)
- [Generated Documentation and Export Formats](#generated-documentation-and-export-formats)
- [GitHub Repository Analysis and GitHub Sync](#github-repository-analysis-and-github-sync)
- [Project Structure](#project-structure)
- [Testing](#testing)
- [Limitations and Future Improvements](#limitations-and-future-improvements)
- [License](#license)
- [Author](#author)

---

## Overview

**CodeInArchitectureOut** is an independent Python package that statically analyzes source codebases and turns them into layered **Mermaid** architecture diagrams and grounded **Markdown** documentation—without executing the target code and without requiring an LLM or paid API key.

## Problem Statement

Understanding an unfamiliar codebase or keeping architecture documentation synchronized with code changes is slow and error-prone when done manually. **CodeInArchitectureOut** automates this by parsing source files directly from a local directory or a public GitHub repository URL and generating structured, multi-level architecture views.

## Key Features

- **In-Memory GitHub URL Analysis**: Fetches public repositories via GitHub's zipball API into RAM (`io.BytesIO`) with **zero local `git clone`**.
- **Local Folder Analysis**: Analyzes any local project directory.
- **No LLM / API Key Required**: Core parsing, dependency detection, pattern analysis, and diagram/documentation generation run 100% offline.
- **Layered Mermaid Diagrams**: Generates **L0** (System Context), **L1** (High-Level Architecture), and **L2** (Detailed Component Architecture).
- **Cobalt & Electric Orange Web UI**: Interactive Flask web interface with zoom/fit controls, documentation preview, export buttons, and a **GitHub Sync Setup** modal.
- **Grounded Markdown Documentation**: Generates `ARCHITECTURE.md` with module responsibilities, dependency relationships, and detected patterns backed by evidence.

## How It Works

1. **Source Acquisition**: Reads files from a local folder (`analyze_directory`) or downloads a public GitHub repository's zipball into memory (`GitHubMemoryFetcher.open_in_memory`).
2. **Parsing**: Extracts imports, classes, functions, and lines of code (LOC) using Python's `ast` module or regex-based multi-language parsers.
3. **Model & Pattern Analysis**: Groups files into `ModuleNode`s by architectural layer (`ui`, `api`, `core`, `infra`), resolves internal `DependencyEdge`s (`FUNCTIONAL`, `CONFIG`, `UTILITY`, `STORAGE`), and detects architectural patterns (`Layered Architecture`, `MVC / Web Application`, `Modular Monolith`).
4. **Diagram & Doc Generation**: Renders L0, L1, and L2 Mermaid diagrams and compiles grounded Markdown documentation.

## Architecture Diagram Levels (L0, L1, L2)

| Level | Name | Description |
|---|---|---|
| **L0** | System Context | Shows the complete software system and evidence-based external integrations (e.g., HTTP/Web Clients, Database/Cache, GitHub API). |
| **L1** | High-Level Architecture | Groups modules into color-coded layers (`UI & PRESENTATION`, `API & SERVER`, `CORE & DOMAIN`, `STORAGE & INFRA`) with distinct node shapes and labeled solid/dashed dependency edges. |
| **L2** | Detailed Component Architecture | Displays files and extracted classes/functions for a selected module. |

## Supported Programming Languages

| Language | Extensions | Parsing Method |
|---|---|---|
| **Python** | `.py` | Full AST parsing via Python's built-in `ast` module |
| **JavaScript / TypeScript** | `.js`, `.jsx`, `.mjs`, `.ts`, `.tsx` | Regex-based import and symbol extraction |
| **Java** | `.java` | Regex-based import and symbol extraction |
| **Kotlin** | `.kt` | Regex-based import and symbol extraction |
| **Go** | `.go` | Regex-based import and symbol extraction |

## Technology Stack

- **Language**: Python `>=3.10`
- **Core Dependencies** (from `pyproject.toml`): `click`, `pydantic`, `pyyaml`, `rich`, `networkx`, `gitpython`, `tree-sitter`
- **Optional Extras**:
  - `viewer`: `flask`, `werkzeug` (for the Web UI)
  - `ai`: `anthropic` (optional AI enrichment)
  - `litellm`: `litellm` (optional alternative LLM providers)
  - `mcp`: `mcp` (optional MCP server)
  - `dev`: `pytest`, `pytest-cov`, `pytest-asyncio`, `ruff`, `mypy`, `pre-commit`
- **Frontend**: HTML/CSS/JS with `Mermaid.js` (Cobalt & Electric Orange theme)
- **Packaging**: `hatchling` (`pyproject.toml`)

## Installation and Setup

```bash
git clone https://github.com/176Anjali/CodeInArchitectureOut.git
cd CodeInArchitectureOut
python -m pip install -e ".[viewer]"
```

## How to Run

### Web Interface

```bash
python -m codeinarchitectureout serve
```

Opens `http://127.0.0.1:8765/` automatically in your default browser. Enter any public GitHub URL (`https://github.com/owner/repo` or `owner/repo`) or local folder path.

### CLI

```bash
# Show package version and status
python -m codeinarchitectureout info

# Analyze a local folder or public GitHub repository and write ARCHITECTURE.md
python -m codeinarchitectureout analyze . -o ARCHITECTURE.md
```

## Generated Documentation and Export Formats

From the Web UI, you can preview and export:
- **Mermaid Source (`.mmd`)** for L0, L1, and L2
- **SVG Diagrams (`.svg`)**
- **PNG Diagrams (`.png`)** (rendered client-side from SVG)
- **Markdown Documentation (`.md`)** (`ARCHITECTURE.md`)

## GitHub Repository Analysis and GitHub Sync

- **GitHub URL Analysis**: Paste any public GitHub URL or `owner/repo` into the Web UI or CLI. `GitHubMemoryFetcher` downloads the repository zipball into RAM, extracts it to an ephemeral temporary directory, analyzes it, and deletes the temporary directory immediately.
- **GitHub Sync**: Use the **GitHub Sync Setup** modal in the Web UI to copy the workflow snippet (backed by [action.yml](action.yml)) into your target repository. Enable **Read and write permissions** under **Settings → Actions → General → Workflow permissions** in your target repository if you want commits to push updated `ARCHITECTURE.md` files. *(Note: End-to-end execution in a separate repository should be verified after adding the workflow there.)*

## Project Structure

```text
CodeInArchitectureOut/
├── codeinarchitectureout/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py                  # CLI commands: info, analyze, serve
│   ├── models/
│   │   └── architecture.py     # Pydantic models (ArchitectureModel, ModuleNode, etc.)
│   ├── parsers/
│   │   ├── base.py             # BaseParser interface
│   │   ├── python_parser.py    # Python AST parser
│   │   └── multi_lang.py       # JS/TS, Java, Kotlin, Go regex parser
│   ├── analyzers/
│   │   ├── github_repo.py      # In-memory GitHub zipball fetcher
│   │   ├── dependency.py       # Local & GitHub dependency analyzer
│   │   └── patterns.py         # Architectural pattern detector
│   ├── generators/
│   │   ├── mermaid.py          # L0, L1, L2 Mermaid generators
│   │   └── docs_gen.py         # Markdown documentation generator
│   └── web/
│       └── app.py              # Cobalt & Electric Orange Flask Web UI
├── tests/                      # Unit and integration tests
├── docs/                       # GitHub Pages website
├── action.yml                  # Composite GitHub Action for GitHub Sync
├── pyproject.toml              # Package metadata and dependencies
└── LICENSE                     # MIT License
```

## Testing

Run the unit and integration test suite (matches `.github/workflows/ci.yml`):

```bash
python -m unittest discover -s tests -p "test_phase*.py" -v
```

## Limitations and Future Improvements

- **Current Limitations**:
  - Non-Python languages (JS/TS, Java, Kotlin, Go) use regex-based import/symbol extraction rather than full AST parsing.
  - Dynamic/runtime dependency injection and reflection are not captured by static analysis.
  - PNG export is rendered client-side via SVG-to-Canvas in the browser.
- **Future Improvements**:
  - Add full AST/Tree-sitter parsers for additional languages.
  - Add optional AI-assisted process flow (L3) enrichment.

## License

MIT License — Copyright (c) 2026 U Anjali. See [LICENSE](LICENSE).

## Author

**U Anjali** — [GitHub](https://github.com/176Anjali)
