"""Independent Python parser using Python's built-in `ast` module."""

from __future__ import annotations

import ast

from codeinarchitectureout.parsers.base import BaseParser, ParsedFile


class PythonAstParser(BaseParser):
    """Parses Python source files for imports, classes, and top-level functions."""

    extensions = (".py",)

    def parse(self, source: str) -> ParsedFile:
        loc = sum(1 for line in source.splitlines() if line.strip() and not line.strip().startswith("#"))
        imports: list[str] = []
        symbols: list[str] = []

        try:
            tree = ast.parse(source)
        except SyntaxError:
            return ParsedFile(language="python", loc=loc, imports=imports, symbols=symbols)

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                prefix = "." * node.level
                if node.module:
                    imports.append(f"{prefix}{node.module}")
                elif node.level > 0:
                    for alias in node.names:
                        imports.append(f"{prefix}{alias.name}")

        for node in tree.body:
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                symbols.append(node.name)

        return ParsedFile(language="python", loc=loc, imports=imports, symbols=symbols)
