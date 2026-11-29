import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MEMORY_FILE = PROJECT_ROOT / "memory" / "memory.json"


def load_memory():
    """Load local JSON memory; return an empty object if it does not exist yet."""
    if not MEMORY_FILE.exists():
        return {}
    try:
        with MEMORY_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except (OSError, json.JSONDecodeError) as error:
        raise RuntimeError(f"Unable to load ULTRA memory: {error}") from error
    if not isinstance(data, dict):
        raise ValueError("ULTRA memory file must contain a JSON object")
    return data


def save_memory(data):
    if not isinstance(data, dict):
        raise TypeError("memory data must be a dictionary")
    MEMORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    temporary_file = MEMORY_FILE.with_suffix(".json.tmp")
    with temporary_file.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)
    temporary_file.replace(MEMORY_FILE)
