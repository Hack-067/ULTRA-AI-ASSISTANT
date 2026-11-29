from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from backend import api


@pytest.fixture
def client():
    return TestClient(api.app)


def test_health_does_not_require_provider_call(client, monkeypatch):
    monkeypatch.delenv("HF_TOKEN", raising=False)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "provider_configured": False}


def test_chat_returns_provider_answer(client, monkeypatch):
    class FakeCompletions:
        def create(self, **kwargs):
            assert kwargs["model"] == api.MODEL
            assert kwargs["messages"][-1]["content"] == "Hello"
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content="Hi there"))]
            )

    monkeypatch.setattr(api, "_client", SimpleNamespace(chat=SimpleNamespace(completions=FakeCompletions())))
    monkeypatch.setattr(api, "load_system_prompt", lambda: "You are ULTRA.")

    response = client.post("/chat", json={"message": "  Hello  "})
    assert response.status_code == 200
    assert response.json() == {"response": "Hi there"}


def test_chat_rejects_blank_message(client, monkeypatch):
    monkeypatch.setattr(api, "_client", object())
    response = client.post("/chat", json={"message": "   "})
    assert response.status_code == 422


def test_provider_errors_are_sanitized(client, monkeypatch):
    class BrokenCompletions:
        def create(self, **kwargs):
            raise RuntimeError("private provider diagnostic")

    monkeypatch.setattr(api, "_client", SimpleNamespace(chat=SimpleNamespace(completions=BrokenCompletions())))
    monkeypatch.setattr(api, "load_system_prompt", lambda: "You are ULTRA.")

    response = client.post("/chat", json={"message": "Hello"})
    assert response.status_code == 502
    assert "private provider diagnostic" not in response.text


def test_memory_round_trip(tmp_path, monkeypatch):
    from backend import memory_manager

    target = tmp_path / "memory.json"
    monkeypatch.setattr(memory_manager, "MEMORY_FILE", target)
    memory_manager.save_memory({"goal": "build ULTRA"})
    assert memory_manager.load_memory() == {"goal": "build ULTRA"}


def test_memory_rejects_non_object(tmp_path, monkeypatch):
    from backend import memory_manager

    target = tmp_path / "memory.json"
    target.write_text("[]", encoding="utf-8")
    monkeypatch.setattr(memory_manager, "MEMORY_FILE", target)
    with pytest.raises(ValueError):
        memory_manager.load_memory()


def test_task_manager_persists_tasks(tmp_path, monkeypatch):
    from backend import task_manager

    target = tmp_path / "tasks.json"
    monkeypatch.setattr(task_manager, "TASKS_FILE", target)
    assert task_manager.add_task({"title": "Review ULTRA"}) == [
        {"title": "Review ULTRA"}
    ]
    assert task_manager.get_tasks() == [{"title": "Review ULTRA"}]
