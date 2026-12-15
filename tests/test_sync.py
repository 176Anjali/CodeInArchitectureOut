"""Tests for GitHub Sync functionality."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from git import Repo

from codeinarchitectureout.sync import (
    AuthenticationError,
    GitHubSync,
    InvalidRepositoryError,
    PermissionError,
    SyncConfig,
)


class TestSyncConfig(unittest.TestCase):
    """Tests for SyncConfig class."""

    def test_valid_https_url(self) -> None:
        config = SyncConfig(
            target_repo_url="https://github.com/owner/repo",
            github_token="ghp_test123",
        )
        self.assertEqual(config.target_repo_url, "https://github.com/owner/repo")
        self.assertEqual(config.github_token, "ghp_test123")
        self.assertEqual(config.branch, "main")

    def test_valid_ssh_url(self) -> None:
        config = SyncConfig(
            target_repo_url="git@github.com:owner/repo.git",
            github_token="ghp_test123",
        )
        self.assertEqual(config.target_repo_url, "git@github.com:owner/repo.git")

    def test_invalid_url_raises_error(self) -> None:
        with self.assertRaises(InvalidRepositoryError):
            SyncConfig(
                target_repo_url="https://gitlab.com/owner/repo",
                github_token="ghp_test123",
            )

    def test_missing_token_raises_error(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError) as ctx:
                SyncConfig(target_repo_url="https://github.com/owner/repo")
            self.assertIn("GitHub token is required", str(ctx.exception))

    def test_token_from_env_var(self) -> None:
        with patch.dict(os.environ, {"GITHUB_TOKEN": "ghp_env123"}):
            config = SyncConfig(target_repo_url="https://github.com/owner/repo")
            self.assertEqual(config.github_token, "ghp_env123")

    def test_get_authenticated_url_https(self) -> None:
        config = SyncConfig(
            target_repo_url="https://github.com/owner/repo",
            github_token="ghp_test123",
        )
        auth_url = config.get_authenticated_url()
        self.assertEqual(auth_url, "https://ghp_test123@github.com/owner/repo")

    def test_get_authenticated_url_ssh_unchanged(self) -> None:
        config = SyncConfig(
            target_repo_url="git@github.com:owner/repo.git",
            github_token="ghp_test123",
        )
        auth_url = config.get_authenticated_url()
        self.assertEqual(auth_url, "git@github.com:owner/repo.git")

    def test_custom_files_to_sync(self) -> None:
        config = SyncConfig(
            target_repo_url="https://github.com/owner/repo",
            github_token="ghp_test123",
            files_to_sync=["custom.md", "docs/*.md"],
        )
        self.assertEqual(config.files_to_sync, ["custom.md", "docs/*.md"])


class TestGitHubSync(unittest.TestCase):
    """Tests for GitHubSync class."""

    def setUp(self) -> None:
        self.config = SyncConfig(
            target_repo_url="https://github.com/owner/repo",
            github_token="ghp_test123",
        )

    @patch("codeinarchitectureout.sync.github_sync.Repo.clone_from")
    def test_test_connection_success(self, mock_clone: MagicMock) -> None:
        mock_repo = MagicMock(spec=Repo)
        mock_clone.return_value = mock_repo

        syncer = GitHubSync(self.config)
        result = syncer.test_connection()

        self.assertTrue(result)
        mock_clone.assert_called_once()

    @patch("codeinarchitectureout.sync.github_sync.Repo.clone_from")
    def test_test_connection_auth_failure(self, mock_clone: MagicMock) -> None:
        from git import GitCommandError
        mock_clone.side_effect = GitCommandError("clone", "Authentication failed")

        syncer = GitHubSync(self.config)
        with self.assertRaises(AuthenticationError):
            syncer.test_connection()

    @patch("codeinarchitectureout.sync.github_sync.Repo.clone_from")
    def test_test_connection_permission_denied(self, mock_clone: MagicMock) -> None:
        from git import GitCommandError
        mock_clone.side_effect = GitCommandError("clone", "Permission denied")

        syncer = GitHubSync(self.config)
        with self.assertRaises(PermissionError):
            syncer.test_connection()

    @patch("codeinarchitectureout.sync.github_sync.Repo.clone_from")
    def test_test_connection_repo_not_found(self, mock_clone: MagicMock) -> None:
        from git import GitCommandError
        mock_clone.side_effect = GitCommandError("clone", "Repository not found")

        syncer = GitHubSync(self.config)
        with self.assertRaises(InvalidRepositoryError):
            syncer.test_connection()

    @patch("codeinarchitectureout.sync.github_sync.Repo.clone_from")
    def test_sync_no_changes(self, mock_clone: MagicMock) -> None:
        mock_repo = MagicMock(spec=Repo)
        mock_repo.is_dirty.side_effect = [False]
        mock_clone.return_value = mock_repo

        with tempfile.TemporaryDirectory() as tmp:
            source_dir = Path(tmp)
            # Don't create ARCHITECTURE.md - no files to sync means no changes
            # The default files_to_sync includes ARCHITECTURE.md but it won't exist

            syncer = GitHubSync(self.config)
            result = syncer.sync(source_dir)

        self.assertFalse(result)
        mock_repo.git.add.assert_not_called()

    @patch("codeinarchitectureout.sync.github_sync.Repo.clone_from")
    def test_sync_with_changes(self, mock_clone: MagicMock) -> None:
        mock_repo = MagicMock(spec=Repo)
        mock_repo.is_dirty.return_value = True
        mock_remote = MagicMock()
        mock_repo.remote.return_value = mock_remote
        mock_clone.return_value = mock_repo

        with tempfile.TemporaryDirectory() as tmp:
            source_dir = Path(tmp)
            (source_dir / "ARCHITECTURE.md").write_text("# New Content", encoding="utf-8")

            syncer = GitHubSync(self.config)
            result = syncer.sync(source_dir)

        self.assertTrue(result)
        mock_repo.git.add.assert_called_with("--all")
        mock_repo.index.commit.assert_called_once()
        mock_remote.push.assert_called_once()

    @patch("codeinarchitectureout.sync.github_sync.Repo.clone_from")
    def test_sync_push_auth_failure(self, mock_clone: MagicMock) -> None:
        from git import GitCommandError
        mock_repo = MagicMock(spec=Repo)
        mock_repo.is_dirty.return_value = True
        mock_remote = MagicMock()
        mock_remote.push.side_effect = GitCommandError("push", "Authentication failed")
        mock_repo.remote.return_value = mock_remote
        mock_clone.return_value = mock_repo

        with tempfile.TemporaryDirectory() as tmp:
            source_dir = Path(tmp)
            (source_dir / "ARCHITECTURE.md").write_text("# Test", encoding="utf-8")

            syncer = GitHubSync(self.config)
            with self.assertRaises(AuthenticationError):
                syncer.sync(source_dir)

    @patch("codeinarchitectureout.sync.github_sync.Repo.clone_from")
    def test_sync_push_permission_denied(self, mock_clone: MagicMock) -> None:
        from git import GitCommandError
        mock_repo = MagicMock(spec=Repo)
        mock_repo.is_dirty.return_value = True
        mock_remote = MagicMock()
        mock_remote.push.side_effect = GitCommandError("push", "Permission denied")
        mock_repo.remote.return_value = mock_remote
        mock_clone.return_value = mock_repo

        with tempfile.TemporaryDirectory() as tmp:
            source_dir = Path(tmp)
            (source_dir / "ARCHITECTURE.md").write_text("# Test", encoding="utf-8")

            syncer = GitHubSync(self.config)
            with self.assertRaises(PermissionError):
                syncer.sync(source_dir)

    def test_sanitize_url(self) -> None:
        url = "https://ghp_token123@github.com/owner/repo"
        sanitized = GitHubSync._sanitize_url(url)
        self.assertEqual(sanitized, "https://***@github.com/owner/repo")

    def test_sanitize_url_no_token(self) -> None:
        url = "https://github.com/owner/repo"
        sanitized = GitHubSync._sanitize_url(url)
        self.assertEqual(sanitized, "https://github.com/owner/repo")


class TestSyncCLI(unittest.TestCase):
    """Tests for sync CLI commands."""

    @patch("codeinarchitectureout.cli.GitHubSync")
    @patch("codeinarchitectureout.cli.analyze_directory")
    def test_sync_push_command(self, mock_analyze: MagicMock, mock_sync_class: MagicMock) -> None:
        from click.testing import CliRunner

        from codeinarchitectureout.cli import main

        mock_model = MagicMock()
        mock_model.modules = []
        mock_model.edges = []
        mock_model.patterns = []
        mock_model.project_name = "TestProject"
        mock_model.total_files = 0
        mock_analyze.return_value = mock_model

        mock_syncer = MagicMock()
        mock_syncer.sync.return_value = True
        mock_sync_class.return_value = mock_syncer

        runner = CliRunner()
        with tempfile.TemporaryDirectory() as tmp:
            result = runner.invoke(main, [
                "sync", "push", tmp,
                "--target-repo", "https://github.com/owner/repo",
                "--token", "ghp_test123",
            ])

        self.assertEqual(result.exit_code, 0)
        self.assertIn("Successfully pushed", result.output)


if __name__ == "__main__":
    unittest.main()
