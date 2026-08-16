import os
from typing import List, Tuple

# Supported file extensions for code parsing
SUPPORTED_EXTENSIONS = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".go", ".rs",
    ".cpp", ".c", ".h", ".hpp", ".cs", ".rb", ".php", ".swift",
    ".kt", ".scala", ".r", ".sql", ".sh", ".bash", ".yml", ".yaml",
    ".json", ".xml", ".html", ".css", ".scss", ".md", ".txt",
    ".dockerfile", ".toml", ".cfg", ".ini", ".env",
}

# Directories to skip
SKIP_DIRS = {
    ".git", "node_modules", "__pycache__", ".venv", "venv", "env",
    "vendor", "dist", "build", ".next", ".nuxt", "target",
    ".idea", ".vscode", ".eggs", "*.egg-info",
}

# Max file size (500KB)
MAX_FILE_SIZE = 500 * 1024


def parse_repository(repo_path: str) -> List[Tuple[str, str, str]]:
    """
    Walk a repository directory and read all supported code files.

    Returns:
        List of tuples: (relative_path, content, language)
    """
    files = []

    for root, dirs, filenames in os.walk(repo_path):
        # Skip unwanted directories
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]

        for filename in filenames:
            filepath = os.path.join(root, filename)
            ext = os.path.splitext(filename)[1].lower()

            # Also handle Dockerfile, Makefile, etc.
            if ext not in SUPPORTED_EXTENSIONS and filename not in ("Dockerfile", "Makefile", "Jenkinsfile"):
                continue

            # Skip large files
            try:
                if os.path.getsize(filepath) > MAX_FILE_SIZE:
                    continue
            except OSError:
                continue

            # Read file content
            try:
                with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
            except (OSError, UnicodeDecodeError):
                continue

            # Skip empty files
            if not content.strip():
                continue

            rel_path = os.path.relpath(filepath, repo_path)
            language = _detect_language(ext, filename)
            files.append((rel_path, content, language))

    return files


def _detect_language(ext: str, filename: str) -> str:
    """Map file extension to language name."""
    lang_map = {
        ".py": "python", ".js": "javascript", ".jsx": "javascript",
        ".ts": "typescript", ".tsx": "typescript", ".java": "java",
        ".go": "go", ".rs": "rust", ".cpp": "cpp", ".c": "c",
        ".h": "c", ".hpp": "cpp", ".cs": "csharp", ".rb": "ruby",
        ".php": "php", ".swift": "swift", ".kt": "kotlin",
        ".scala": "scala", ".r": "r", ".sql": "sql",
        ".sh": "bash", ".bash": "bash", ".yml": "yaml",
        ".yaml": "yaml", ".json": "json", ".xml": "xml",
        ".html": "html", ".css": "css", ".scss": "scss",
        ".md": "markdown", ".txt": "text",
    }

    if filename == "Dockerfile":
        return "dockerfile"
    if filename == "Makefile":
        return "makefile"

    return lang_map.get(ext, "text")
