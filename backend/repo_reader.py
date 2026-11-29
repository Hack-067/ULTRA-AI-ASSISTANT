import os
from pathlib import Path

IGNORED_DIRS = {
    ".git", ".gradle", ".idea", ".venv", "venv", "__pycache__",
    "node_modules", "build", "dist", ".pytest_cache",
}


def scan_repo(path="."):
    """List files under a repository while skipping generated and secret folders."""
    root_path = Path(path).expanduser().resolve()
    if not root_path.is_dir():
        raise NotADirectoryError(f"Repository path is not a directory: {root_path}")

    files = []
    for current_root, dirs, filenames in os.walk(root_path):
        dirs[:] = [name for name in dirs if name not in IGNORED_DIRS]
        for filename in filenames:
            if filename.startswith(".env") and filename != ".env.example":
                continue
            files.append(str(Path(current_root) / filename))
    return sorted(files)
