import json
from pathlib import Path
from threading import Lock

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TASKS_FILE = PROJECT_ROOT / "memory" / "tasks.json"
_LOCK = Lock()


def _read_tasks_unlocked():
    if not TASKS_FILE.exists():
        return []
    try:
        with TASKS_FILE.open("r", encoding="utf-8") as file:
            tasks = json.load(file)
    except (OSError, json.JSONDecodeError) as error:
        raise RuntimeError(f"Unable to load ULTRA tasks: {error}") from error
    if not isinstance(tasks, list):
        raise ValueError("ULTRA tasks file must contain a JSON array")
    return tasks


def get_tasks():
    with _LOCK:
        return _read_tasks_unlocked()


def add_task(task):
    if not isinstance(task, (str, dict)):
        raise TypeError("task must be a string or dictionary")
    with _LOCK:
        TASKS_FILE.parent.mkdir(parents=True, exist_ok=True)
        tasks = _read_tasks_unlocked()
        tasks.append(task)
        temporary_file = TASKS_FILE.with_suffix(".json.tmp")
        with temporary_file.open("w", encoding="utf-8") as file:
            json.dump(tasks, file, indent=2, ensure_ascii=False)
        temporary_file.replace(TASKS_FILE)
        return tasks
