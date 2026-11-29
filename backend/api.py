import logging
import os
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .memory_manager import load_memory, save_memory
from .task_manager import add_task, complete_task, get_tasks

from .ultra_agent import MODEL, create_client, load_system_prompt

logger = logging.getLogger("ultra")
app = FastAPI(title="ULTRA AI Assistant", version="0.2.0")
_client = None


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=12000)


class TaskRequest(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    due_at: str | None = None
    priority: str = Field(default="normal", pattern="^(low|normal|high)$")


class MemoryRequest(BaseModel):
    key: str = Field(min_length=1, max_length=100)
    value: Any


def get_client():
    global _client
    if _client is None:
        try:
            _client = create_client()
        except RuntimeError as error:
            raise HTTPException(status_code=503, detail=str(error)) from error
    return _client


@app.get("/")
def root():
    return {"name": "ULTRA AI Assistant", "docs": "/docs", "health": "/health"}


@app.get("/health")
def health():
    return {
        "status": "ok",
        "configured": bool(os.getenv("HF_TOKEN")),
        "model": MODEL,
    }


@app.post("/chat")
def chat(request: ChatRequest):
    client = get_client()
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": load_system_prompt()},
                {"role": "user", "content": request.message.strip()},
            ],
            max_tokens=1200,
            temperature=0.4,
        )
        answer = response.choices[0].message.content
        return {"response": answer or "The AI provider returned an empty response."}
    except Exception as error:
        logger.exception("AI provider request failed")
        raise HTTPException(
            status_code=502,
            detail="The AI provider request failed. Check server logs and model access.",
        ) from error


@app.get("/tasks")
def list_tasks():
    return {"tasks": get_tasks()}


@app.post("/tasks", status_code=201)
def create_task(request: TaskRequest):
    return add_task(request.model_dump())


@app.post("/tasks/{task_id}/complete")
def mark_task_complete(task_id: int):
    task = complete_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.get("/memory")
def read_memory():
    return {"memory": load_memory()}


@app.put("/memory")
def write_memory(request: MemoryRequest):
    memory = load_memory()
    memory[request.key] = request.value
    save_memory(memory)
    return {"memory": memory}
