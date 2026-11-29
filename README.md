---
title: ULTRA AI Assistant
emoji: 🤖
colorFrom: indigo
colorTo: blue
sdk: docker
app_port: 7860
---

# ULTRA AI Assistant

ULTRA is a personal assistant project with a Python API, a basic Android chat client, and a hosted AI provider connection. The AI model runs remotely through an OpenAI-compatible provider API; it is **not downloaded or run on your laptop**.

## Current project status

- FastAPI backend with `/`, `/health`, and `/chat` endpoints.
- Hosted-model connection configured with `HF_TOKEN`, `HF_MODEL`, and `HF_BASE_URL`.
- Configurable system prompt in `backend/system_prompt.txt`.
- Local JSON helpers for memory and tasks (these are not cloud-persistent).
- Basic GitHub repository statistics helper and safer local repository file scanner.
- Android text-chat screen using the deployed HTTPS API URL.
- Optional Android voice/overlay service code (requires Android permissions and further device testing).
- GitHub Actions workflow for Python checks and an Android debug build.

Features such as browser automation, a web dashboard, calendar integration, wake-word activation, and screen reading are **not implemented yet**. The old screen-reading prototype was removed; ULTRA does not silently inspect your screen.

## 1. Run the Python API locally

Python 3.11 is recommended.

### Windows PowerShell

From the repository root:

```powershell
py -3.11 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
$env:HF_TOKEN = "paste-your-new-Hugging-Face-token-in-this-terminal"
$env:HF_MODEL = "Qwen/Qwen2.5-Coder-32B-Instruct"
uvicorn backend.api:app --reload
```

Keep the token private. Do not put it in source code, README files, screenshots, or Git commits. The selected model must be available to your Hugging Face account and supported by the configured router. Provider access, model availability, and free quotas can change.

Open [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health). Send a test request to [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

Example request:

```json
{"message":"Hello ULTRA"}
```

## 2. Run tests

```powershell
pytest -q
```

The tests mock the model provider; they do not consume AI credits or require an HF token.

## 3. Deploy to Hugging Face Spaces (Docker)

This repository is configured as a Docker Space. Create a new Space at [https://huggingface.co/new-space](https://huggingface.co/new-space), choose **Docker**, and connect/push this repository using the Space's Git instructions. The container listens on port 7860.

In the Space settings, add these runtime variables/secrets:

- `HF_TOKEN` — add your newly created token as a **Secret**, never as a normal variable or repository file.
- `HF_MODEL` — optional model identifier; the code has a default.
- `HF_BASE_URL` — optional API base URL; the code has a default.

**Security:** keep the Space private while the API has no user authentication or rate limiting. Do not share its endpoint or build an APK pointing to it until authentication and abuse controls have been added. Never paste your token into ChatGPT or GitHub source files. Do not reuse the token that was previously exposed.

The Space may sleep or have limited free resources/quotas. Files written inside the container may be lost when it restarts; the current JSON memory/task helpers are not durable cloud storage.

## 4. Configure the Android app

Open the `ultra-android` folder in Android Studio and allow Gradle sync. The app reads its backend URL from the Gradle property `ULTRA_API_BASE_URL`.

For a local emulator, build with:

```powershell
gradle -PULTRA_API_BASE_URL=http://10.0.2.2:8000/chat assembleDebug
```

For a deployed server, use its HTTPS chat endpoint:

```powershell
gradle -PULTRA_API_BASE_URL=https://YOUR-SPACE.hf.space/chat assembleDebug
```

Replace the example URL with the actual Space URL. The floating voice service is optional and requires microphone and overlay permission flows before it should be enabled in production.

## 5. Other hosting option

For a conventional Python host, install dependencies with `pip install -r requirements.txt` and start with:

```bash
uvicorn backend.api:app --host 0.0.0.0 --port $PORT
```

Health-check path: `/health`.

## 6. Important limitations

- JSON memory and task files are suitable only for local development or a single persistent disk. Ephemeral cloud filesystems can reset on redeploy/restart; use a managed database before relying on memory or reminders.
- The current `/chat` endpoint is stateless: it sends one user message plus the system prompt. Conversation history is not stored.
- The repository analyzer reads public GitHub repository metadata. Private-repository access and code analysis need explicit GitHub OAuth/token permissions.
- Calendar, reminders, browser/computer control, and workflow automation need separately configured integrations and user approval.
- Voice and overlay code have not yet been device-tested on Android 14+.
- Never enable accessibility/screen-reading capabilities without a clear user-facing explanation and explicit opt-in.

## Repository layout

```text
backend/                 FastAPI service and helper modules
memory/                  Local development JSON data
tests/                   Python tests
ultra-android/           Android client
.github/workflows/       CI workflow
requirements.txt         Root development dependencies
Dockerfile               Hugging Face Spaces container
```
