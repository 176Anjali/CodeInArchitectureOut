"""Base parser interface for extensible language support."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class ParsedFile:
    """Normalized output from any language parser."""

    language: str
    loc: int
    imports: list[str] = field(default_factory=list)
    symbols: list[str] = field(default_factory=list)


class BaseParser(ABC):
    """Abstract base class for language-specific source parsers."""

    extensions: tuple[str, ...] = ()

    @abstractmethod
    def parse(self, source: str) -> ParsedFile:
        """Parse source code text and return imports, symbols, and LOC."""
