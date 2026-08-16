import os
import shutil
from git import Repo
from app.config import settings


def clone_repo(url: str) -> str:
    """
    Clone a GitHub repository to local disk.
    Returns the path to the cloned directory.
    """
    # Extract repo name from URL
    # e.g., https://github.com/user/repo.git -> repo
    repo_name = url.rstrip("/").split("/")[-1].replace(".git", "")

    clone_path = os.path.join(settings.clone_dir, repo_name)

    # Remove existing clone if present
    if os.path.exists(clone_path):
        shutil.rmtree(clone_path)

    # Ensure clone directory exists
    os.makedirs(settings.clone_dir, exist_ok=True)

    # Shallow clone for speed
    Repo.clone_from(url, clone_path, depth=1)

    return clone_path


def delete_repo_files(repo_name: str):
    """Delete cloned repository files from disk."""
    clone_path = os.path.join(settings.clone_dir, repo_name)
    if os.path.exists(clone_path):
        shutil.rmtree(clone_path)
