from fastapi.testclient import TestClient

from backend.api import app

client = TestClient(app)


def test_root_and_health():
    assert client.get("/").status_code == 200
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_chat_rejects_empty_message():
    response = client.post("/chat", json={"message": "   "})
    assert response.status_code == 422


def test_chat_requires_provider_token(monkeypatch):
    monkeypatch.delenv("HF_TOKEN", raising=False)
    response = client.post("/chat", json={"message": "hello"})
    assert response.status_code == 503


def test_tasks_are_persisted_and_completable(tmp_path, monkeypatch):
    monkeypatch.setenv("ULTRA_DATA_DIR", str(tmp_path))
    created = client.post("/tasks", json={"title": "Test task"})
    assert created.status_code == 201
    task_id = created.json()["id"]
    assert client.get("/tasks").json()["tasks"][0]["title"] == "Test task"
    completed = client.post(f"/tasks/{task_id}/complete")
    assert completed.status_code == 200
    assert completed.json()["completed"] == 1


def test_memory_round_trip(tmp_path, monkeypatch):
    monkeypatch.setenv("ULTRA_DATA_DIR", str(tmp_path))
    saved = client.put("/memory", json={"key": "goal", "value": "build ULTRA"})
    assert saved.status_code == 200
    assert client.get("/memory").json()["memory"]["goal"] == "build ULTRA"
