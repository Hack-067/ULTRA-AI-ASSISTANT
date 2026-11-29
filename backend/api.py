import logging
import os

from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field

try:
    from .ultra_agent import create_client, load_system_prompt, MODEL
except ImportError:  # Support running this file directly from backend/.
    from ultra_agent import create_client, load_system_prompt, MODEL

logger = logging.getLogger(__name__)
app = FastAPI(title="ULTRA API", version="0.3.0")
_client = None


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8_000)


@app.get("/", include_in_schema=False)
def root():
    """Send Space visitors to the interactive API documentation."""
    return RedirectResponse(url="/docs")


@app.get("/health")
def health():
    """Lightweight process health check; does not call the model provider."""
    return {"status": "ok", "provider_configured": bool(os.getenv("HF_TOKEN"))}


@app.post("/chat")
def chat(request: ChatRequest):
    global _client

    message = request.message.strip()
    if not message:
        raise HTTPException(status_code=422, detail="message must not be empty")

    if _client is None:
        try:
            _client = create_client()
        except RuntimeError as error:
            raise HTTPException(status_code=503, detail=str(error)) from error

    try:
        system_prompt = load_system_prompt()
        response = _client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": message},
            ],
        )
        answer = response.choices[0].message.content
    except Exception:
        logger.exception("ULTRA model request failed")
        raise HTTPException(
            status_code=502,
            detail="The AI provider request failed. Check the server logs and provider configuration.",
        ) from None

    return {"response": answer or "No response returned."}
