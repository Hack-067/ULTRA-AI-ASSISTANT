import json
import os
from pathlib import Path
from threading import RLock

_LOCK = RLock()


def _memory_path() -> Path:
    data_dir = Path(os.getenv("ULTRA_DATA_DIR", Path(__file__).resolve().parent / "data"))
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir / "memory.json"


def load_memory() -> dict:
    path = _memory_path()
    with _LOCK:
        if not path.exists():
            return {}
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            raise RuntimeError(f"Could not read ULTRA memory file: {error}") from error
        if not isinstance(data, dict):
            raise RuntimeError("ULTRA memory file must contain a JSON object.")
        return data


def save_memory(data: dict) -> None:
    if not isinstance(data, dict):
        raise TypeError("Memory must be a dictionary.")
    path = _memory_path()
    temporary = path.with_suffix(".tmp")
    with _LOCK:
        temporary.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        temporary.replace(path)
