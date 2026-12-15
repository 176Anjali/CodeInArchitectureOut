"""Independent analyzers for local folders, GitHub repos, dependencies, and patterns."""

from codeinarchitectureout.analyzers.dependency import analyze_directory, analyze_github_repo
from codeinarchitectureout.analyzers.github_repo import GitHubMemoryFetcher, parse_github_repo
from codeinarchitectureout.analyzers.patterns import detect_patterns

__all__ = [
    "GitHubMemoryFetcher",
    "parse_github_repo",
    "analyze_directory",
    "analyze_github_repo",
    "detect_patterns",
]
