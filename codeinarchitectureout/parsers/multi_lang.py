"""Extensible regex-based parser for JS/TS, Java, Kotlin, and Go."""

from __future__ import annotations

import re

from codeinarchitectureout.parsers.base import BaseParser, ParsedFile

_JS_IMPORT_RE = re.compile(r"""(?:import\s+.*?\s+from\s+|require\s*\(\s*)['"]([^'"]+)['"]""")
_JAVA_IMPORT_RE = re.compile(r"""^\s*import\s+(?:static\s+)?([A-Za-z0-9_.]+)""", re.MULTILINE)
_GO_IMPORT_RE = re.compile(r"""^\s*(?:import\s+)?"([^"]+)"\s*$""", re.MULTILINE)
_SYMBOL_RE = re.compile(r"""(?:class|interface|struct|function|def|func)\s+([A-Za-z_][A-Za-z0-9_]*)""")


class MultiLangParser(BaseParser):
    """Lightweight parser for JavaScript, TypeScript, Java, Kotlin, and Go."""

    extensions = (".js", ".jsx", ".ts", ".tsx", ".mjs", ".java", ".kt", ".go")

    def __init__(self, language: str = "javascript") -> None:
        self.language = language

    def parse(self, source: str) -> ParsedFile:
        loc = sum(1 for line in source.splitlines() if line.strip())
        if self.language in ("javascript", "typescript"):
            imports = _JS_IMPORT_RE.findall(source)
        elif self.language in ("java", "kotlin"):
            imports = _JAVA_IMPORT_RE.findall(source)
        elif self.language == "go":
            imports = _GO_IMPORT_RE.findall(source)
        else:
            imports = []

        symbols = _SYMBOL_RE.findall(source)
        return ParsedFile(language=self.language, loc=loc, imports=imports, symbols=symbols)
