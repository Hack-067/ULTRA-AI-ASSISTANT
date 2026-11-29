# ULTRA AI Assistant

ULTRA is a personal assistant project with a Python API, a basic Android chat client, and a hosted AI provider connection. The AI model runs remotely through an OpenAI-compatible provider API; it is **not downloaded or run on your laptop**.

## Current project status

- FastAPI backend with `/health` and `/chat` endpoints.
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
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
$env:HF_TOKEN = "paste-your-Hugging-Face-token-in-this-terminal"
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

## 3. Configure the Android app

Open the `ultra-android` folder in Android Studio and allow Gradle sync. The app reads its backend URL from the Gradle property `ULTRA_API_BASE_URL`.

For a local emulator, build with:

```powershell
gradle -PULTRA_API_BASE_URL=http://10.0.2.2:8000/chat assembleDebug
```

For a deployed server, use its HTTPS chat endpoint:

```powershell
gradle -PULTRA_API_BASE_URL=https://YOUR-HOST.example.com/chat assembleDebug
```

The example URL in the Gradle file is intentionally a placeholder. Replace it before building a usable APK. The text-chat screen is the primary Android entry point. The floating voice service is optional and requires microphone and overlay permission flows before it should be enabled in a production app.

## 4. Deploy the backend

Deploy the repository's Python service on a host that supports Python web services. Configure these environment variables in the hosting provider's secret/environment settings:

- `HF_TOKEN` — required secret from your Hugging Face account.
- `HF_MODEL` — optional model identifier; defaults to `Qwen/Qwen2.5-Coder-32B-Instruct`.
- `HF_BASE_URL` — optional OpenAI-compatible API base URL; defaults to `https://router.huggingface.co/v1`.

Build command:

```bash
pip install -r requirements.txt
```

Start command:

```bash
uvicorn backend.api:app --host 0.0.0.0 --port $PORT
```

Health-check path: `/health`.

A free hosting tier may sleep, impose usage limits, or change its terms. GitHub stores the source and runs CI; it does not by itself provide an always-on FastAPI server. Before exposing this API to the public internet or sharing an APK, add user authentication, abuse/rate limiting, and a persistent database. Do not assume an unprotected public chat endpoint is private.

## 5. Important limitations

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
```
