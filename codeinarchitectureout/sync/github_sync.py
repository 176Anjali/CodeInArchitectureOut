"""GitHub Sync implementation for pushing architecture documentation to external repositories."""

from __future__ import annotations

import contextlib
import logging
import os
import re
import shutil
import tempfile
from pathlib import Path

from git import GitCommandError, Repo
from git.exc import GitError

logger = logging.getLogger(__name__)


class SyncError(Exception):
    """Base exception for sync operations."""

    pass


class AuthenticationError(SyncError):
    """Raised when GitHub authentication fails."""

    pass


class PermissionError(SyncError):
    """Raised when GitHub permissions are insufficient."""

    pass


class InvalidRepositoryError(SyncError):
    """Raised when repository URL is invalid or inaccessible."""

    pass


class SyncConfig:
    """Configuration for GitHub Sync operation."""

    def __init__(
        self,
        target_repo_url: str,
        github_token: str | None = None,
        branch: str = "main",
        commit_message: str = "chore: sync architecture documentation",
        author_name: str = "github-actions[bot]",
        author_email: str = "github-actions[bot]@users.noreply.github.com",
        files_to_sync: list[str] | None = None,
    ):
        """
        Initialize sync configuration.

        Args:
            target_repo_url: GitHub repository URL (https://github.com/owner/repo or git@github.com:owner/repo)
            github_token: GitHub Personal Access Token (or from GITHUB_TOKEN env var)
            branch: Target branch to push to
            commit_message: Commit message for sync
            author_name: Git author name
            author_email: Git author email
            files_to_sync: List of file paths to sync (relative to repo root)
        """
        self.target_repo_url = target_repo_url
        self.github_token = github_token or os.environ.get("GITHUB_TOKEN")
        self.branch = branch
        self.commit_message = commit_message
        self.author_name = author_name
        self.author_email = author_email
        self.files_to_sync = files_to_sync or [
            "ARCHITECTURE.md",
            "docs/ARCHITECTURE.md",
        ]

        self._validate_config()

    def _validate_config(self) -> None:
        """Validate configuration parameters."""
        if not self.target_repo_url:
            raise ValueError("target_repo_url is required")

        if not self.github_token:
            raise ValueError(
                "GitHub token is required. Provide via github_token parameter or GITHUB_TOKEN environment variable."
            )

        if not self._is_valid_github_url(self.target_repo_url):
            raise InvalidRepositoryError(
                f"Invalid GitHub repository URL: {self.target_repo_url}. "
                "Use https://github.com/owner/repo or git@github.com:owner/repo"
            )

    @staticmethod
    def _is_valid_github_url(url: str) -> bool:
        """Validate GitHub repository URL format."""
        https_pattern = r"^https://github\.com/[\w.-]+/[\w.-]+(\.git)?/?$"
        ssh_pattern = r"^git@github\.com:[\w.-]+/[\w.-]+(\.git)?$"
        return bool(re.match(https_pattern, url) or re.match(ssh_pattern, url))

    def get_authenticated_url(self) -> str:
        """Get repository URL with token authentication (for HTTPS)."""
        if self.target_repo_url.startswith("https://github.com/"):
            return self.target_repo_url.replace(
                "https://github.com/",
                f"https://{self.github_token}@github.com/"
            )
        return self.target_repo_url


class GitHubSync:
    """Handles pushing architecture documentation to external GitHub repositories."""

    def __init__(self, config: SyncConfig):
        """
        Initialize GitHub Sync.

        Args:
            config: SyncConfig instance with all configuration
        """
        self.config = config
        self._repo: Repo | None = None
        self._temp_dir: str | None = None

    def sync(self, source_dir: Path) -> bool:
        """
        Sync architecture documentation from source directory to target repository.

        Args:
            source_dir: Directory containing generated architecture files

        Returns:
            True if sync was successful (files pushed), False if no changes

        Raises:
            AuthenticationError: If GitHub authentication fails
            PermissionError: If insufficient permissions
            InvalidRepositoryError: If repository URL is invalid
            SyncError: For other sync errors
        """
        self._temp_dir = tempfile.mkdtemp(prefix="ciao_sync_")
        temp_repo_path = Path(self._temp_dir) / "target_repo"

        try:
            self._clone_repository(temp_repo_path)
            self._configure_git()
            files_changed = self._copy_files(source_dir, temp_repo_path)

            if not files_changed:
                logger.info("No changes to sync")
                return False

            self._commit_and_push(temp_repo_path)
            logger.info("Successfully synced architecture documentation")
            return True

        except (AuthenticationError, PermissionError, InvalidRepositoryError):
            raise
        except GitCommandError as exc:
            self._handle_git_error(exc)
        except GitError as exc:
            raise SyncError(f"Git operation failed: {exc}") from exc
        except Exception as exc:
            raise SyncError(f"Sync failed: {exc}") from exc
        finally:
            self._cleanup()
        # All exception paths raise, so this is unreachable but satisfies type checker
        return False

    def _clone_repository(self, target_path: Path) -> None:
        """Clone the target repository."""
        logger.info(f"Cloning repository: {self._sanitize_url(self.config.target_repo_url)}")

        try:
            auth_url = self.config.get_authenticated_url()
            self._repo = Repo.clone_from(
                auth_url,
                target_path,
                branch=self.config.branch,
                depth=1,
            )
        except GitCommandError as exc:
            sanitized_exc = self._sanitize_url(str(exc))
            if "Authentication failed" in sanitized_exc or "could not read Username" in sanitized_exc:
                raise AuthenticationError(
                    "GitHub authentication failed. Check your token."
                ) from exc
            if "Repository not found" in sanitized_exc or "not found" in sanitized_exc.lower():
                raise InvalidRepositoryError(
                    f"Repository not found: {self._sanitize_url(self.config.target_repo_url)}"
                ) from exc
            if "Permission denied" in sanitized_exc or "access denied" in sanitized_exc.lower():
                raise PermissionError(
                    "Permission denied. Check token has 'repo' scope."
                ) from exc
            raise SyncError(f"Failed to clone repository: {sanitized_exc}") from exc

    def _configure_git(self) -> None:
        """Configure git user for commits."""
        if not self._repo:
            raise SyncError("Repository not initialized")

        with self._repo.config_writer() as git_config:
            git_config.set_value("user", "name", self.config.author_name)
            git_config.set_value("user", "email", self.config.author_email)

    def _copy_files(self, source_dir: Path, target_dir: Path) -> bool:
        """
        Copy architecture files from source to target repository.

        Returns:
            True if any files were copied/changed, False otherwise
        """
        files_changed = False

        for file_pattern in self.config.files_to_sync:
            source_files = list(source_dir.glob(file_pattern))
            if not source_files:
                source_files = list(source_dir.rglob(file_pattern))

            for source_file in source_files:
                if source_file.is_file():
                    relative_path = source_file.relative_to(source_dir)
                    target_file = target_dir / relative_path
                    target_file.parent.mkdir(parents=True, exist_ok=True)

                    source_content = source_file.read_text(encoding="utf-8")
                    target_content = ""
                    if target_file.exists():
                        target_content = target_file.read_text(encoding="utf-8")

                    if source_content != target_content:
                        target_file.write_text(source_content, encoding="utf-8")
                        files_changed = True
                        logger.info(f"Updated: {relative_path}")

        return files_changed

    def _commit_and_push(self, repo_path: Path) -> None:
        """Commit and push changes to remote."""
        if not self._repo:
            raise SyncError("Repository not initialized")

        self._repo.git.add("--all")

        if not self._repo.is_dirty(untracked_files=True):
            logger.info("No changes to commit")
            return

        self._repo.index.commit(self.config.commit_message)
        logger.info(f"Committed: {self.config.commit_message}")

        try:
            origin = self._repo.remote("origin")
            origin.push(refspec=f"{self.config.branch}:{self.config.branch}")
            logger.info(f"Pushed to {self._sanitize_url(self.config.target_repo_url)}")
        except GitCommandError as exc:
            sanitized_exc = self._sanitize_url(str(exc))
            if "Permission denied" in sanitized_exc or "access denied" in sanitized_exc.lower():
                raise PermissionError(
                    "Permission denied pushing to repository. Check token has 'repo' scope."
                ) from exc
            if "Authentication failed" in sanitized_exc:
                raise AuthenticationError(
                    "GitHub authentication failed during push. Check your token."
                ) from exc
            raise SyncError(f"Failed to push changes: {sanitized_exc}") from exc

    def _handle_git_error(self, exc: GitCommandError) -> None:
        """Handle GitCommandError and raise appropriate exception."""
        sanitized_exc = self._sanitize_url(str(exc)).lower()

        if "authentication failed" in sanitized_exc or "could not read username" in sanitized_exc:
            raise AuthenticationError("GitHub authentication failed. Check your token.") from exc
        if "permission denied" in sanitized_exc or "access denied" in sanitized_exc:
            raise PermissionError("Permission denied. Check token has 'repo' scope.") from exc
        if "repository not found" in sanitized_exc or "not found" in sanitized_exc:
            raise InvalidRepositoryError(
                f"Repository not found: {self._sanitize_url(self.config.target_repo_url)}"
            ) from exc
        raise SyncError(f"Git operation failed: {self._sanitize_url(str(exc))}") from exc

    def _cleanup(self) -> None:
        """Clean up temporary directory."""
        if self._temp_dir and Path(self._temp_dir).exists():
            with contextlib.suppress(Exception):
                shutil.rmtree(self._temp_dir, ignore_errors=True)

    @staticmethod
    def _sanitize_url(url: str) -> str:
        """Remove token from URL for logging."""
        return re.sub(r"https://[^@]+@github\.com/", "https://***@github.com/", url)

    def test_connection(self) -> bool:
        """
        Test GitHub connection and authentication without pushing.

        Returns:
            True if connection successful

        Raises:
            AuthenticationError: If authentication fails
            PermissionError: If insufficient permissions
            InvalidRepositoryError: If repository URL is invalid
        """
        test_dir = Path(self._temp_dir or tempfile.mkdtemp(prefix="ciao_test_")) / "test_repo"

        try:
            auth_url = self.config.get_authenticated_url()
            Repo.clone_from(auth_url, test_dir, branch=self.config.branch, depth=1)
            logger.info("Connection test successful")
            return True
        except GitCommandError as exc:
            self._handle_git_error(exc)
        finally:
            if test_dir.exists():
                shutil.rmtree(test_dir, ignore_errors=True)
        # _handle_git_error always raises, so this is unreachable but satisfies type checker
        return False
