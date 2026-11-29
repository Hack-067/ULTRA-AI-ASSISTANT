import os
from pathlib import Path

from openai import OpenAI

MODEL = os.getenv("ULTRA_MODEL", "Qwen/Qwen2.5-Coder-32B-Instruct")
SYSTEM_PROMPT_PATH = Path(__file__).with_name("system_prompt.txt")


def create_client():
    token = os.getenv("HF_TOKEN")
    if not token:
        raise RuntimeError("HF_TOKEN is not configured in the cloud environment.")
    return OpenAI(
        base_url="https://router.huggingface.co/v1",
        api_key=token,
        timeout=60.0,
        max_retries=2,
    )


def load_system_prompt():
    try:
        return SYSTEM_PROMPT_PATH.read_text(encoding="utf-8")
    except OSError:
        return "You are ULTRA, a helpful personal AI assistant. Be clear, safe, and honest."


def main():
    client = create_client()
    messages = [{"role": "system", "content": load_system_prompt()}]
    while True:
        try:
            user = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if user.lower() in {"exit", "quit"}:
            return 0
        if not user:
            continue
        messages.append({"role": "user", "content": user})
        try:
            response = client.chat.completions.create(model=MODEL, messages=messages)
            answer = response.choices[0].message.content or "No response returned."
        except Exception as error:
            messages.pop()
            print(f"ULTRA request failed: {error}")
            continue
        messages.append({"role": "assistant", "content": answer})
        print("ULTRA:", answer)


if __name__ == "__main__":
    raise SystemExit(main())
