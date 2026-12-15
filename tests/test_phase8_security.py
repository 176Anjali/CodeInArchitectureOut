"""Phase 8 security & reliability tests."""

from __future__ import annotations

import io
import unittest
import zipfile
from unittest.mock import patch

from codeinarchitectureout.analyzers.github_repo import GitHubMemoryFetcher


class TestPhase8Security(unittest.TestCase):
    def test_zip_slip_path_traversal_blocked(self) -> None:
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            zf.writestr("../../evil.txt", "malicious")
        with patch.object(GitHubMemoryFetcher, "fetch_zip_bytes", return_value=buf.getvalue()):
            fetcher = GitHubMemoryFetcher()
            with self.assertRaises(ValueError):
                with fetcher.open_in_memory("owner/repo"):
                    pass


if __name__ == "__main__":
    unittest.main()
