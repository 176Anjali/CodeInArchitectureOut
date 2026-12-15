"""In-memory GitHub repository fetcher using GitHub zipball API (no local clone)."""

from __future__ import annotations

import io
import re
import tempfile
import urllib.error
import urllib.request
import zipfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

_GITHUB_URL_RE = re.compile(
    r"^(?:https?://)?(?:www\.)?github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?(?:/.*)?$"
)
_SHORTHAND_RE = re.compile(r"^([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)$")


def parse_github_repo(repo_input: str) -> tuple[str, str]:
    """Parse a GitHub URL or 'owner/repo' shorthand into (owner, repo)."""
    cleaned = repo_input.strip().rstrip("/")
    match = _GITHUB_URL_RE.match(cleaned) or _SHORTHAND_RE.match(cleaned)
    if not match:
        raise ValueError(
            f"Invalid GitHub repository '{repo_input}'. "
            "Use 'https://github.com/owner/repo' or 'owner/repo'."
        )
    return match.group(1), match.group(2)


class GitHubMemoryFetcher:
    """Downloads a public GitHub repo zipball into RAM and yields an ephemeral workspace."""

    def __init__(self, timeout: int = 30) -> None:
        self.timeout = timeout

    def fetch_zip_bytes(self, owner: str, repo: str, branch: str | None = None) -> bytes:
        """Download the repository zipball directly into memory (RAM)."""
        url = f"https://api.github.com/repos/{owner}/{repo}/zipball"
        if branch:
            url = f"{url}/{branch}"
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "CodeInArchitectureOut/1.0",
                "Accept": "application/vnd.github+json",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return resp.read()  # type: ignore[no-any-return]
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                raise ValueError(f"Repository '{owner}/{repo}' not found or is private.") from exc
            raise RuntimeError(f"GitHub API error ({exc.code}) for '{owner}/{repo}'.") from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(f"Network error fetching '{owner}/{repo}': {exc.reason}") from exc

    @contextmanager
    def open_in_memory(
        self, repo_input: str, branch: str | None = None
    ) -> Iterator[tuple[Path, str, str]]:
        """Fetch zipball into RAM, extract to an ephemeral temp dir, and auto-delete on exit."""
        owner, repo = parse_github_repo(repo_input)
        zip_bytes = self.fetch_zip_bytes(owner, repo, branch=branch)

        with tempfile.TemporaryDirectory(prefix=f"ciao_{owner}_{repo}_") as tmp_dir:
            tmp_path = Path(tmp_dir).resolve()
            with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
                for member in zf.infolist():
                    dest = (tmp_path / member.filename).resolve()
                    if not dest.is_relative_to(tmp_path):
                        raise ValueError(f"Unsafe path in archive: {member.filename}")
                zf.extractall(tmp_path)

            subdirs = [p for p in tmp_path.iterdir() if p.is_dir()]
            repo_root = subdirs[0] if len(subdirs) == 1 else tmp_path
            yield repo_root, owner, repo
