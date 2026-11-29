# ULTRA AI Assistant

ULTRA is a work-in-progress personal assistant with a Python API, an Android client, and a planned browser dashboard. The backend sends prompts to a hosted AI provider; it does **not** download or run a language model on your laptop.

## Current backend

- FastAPI HTTP API with interactive docs at `/docs`.
- Hugging Face Router through the OpenAI-compatible client.
- Configurable model name using `ULTRA_MODEL`.
- SQLite task storage and JSON key/value memory storage.
- GitHub repository metadata helper.
- Health endpoint at `/health`.

The Android app is an early prototype. Voice, overlay, accessibility, and background behavior still need device testing and permission flows. Do not treat screen-reading/accessibility features as active until they are explicitly configured by the user.

## Run locally for development

Python 3.10+ is recommended.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
$env:HF_TOKEN = "your_hugging_face_token"
uvicorn backend.api:app --reload
```

Open `http://127.0.0.1:8000/docs`. Keep your token in an environment variable or hosting-provider secret. **Never commit it to GitHub.**

To persist data outside the source tree, set `ULTRA_DATA_DIR` to a writable persistent directory. The default local data folder is `backend/data`. Ephemeral cloud filesystems can lose this data after restarts or redeployments; use managed PostgreSQL/object storage for production.

## API

- `GET /` - service information
- `GET /health` - configuration status (not a provider uptime check)
- `POST /chat` - body: `{"message":"Hello ULTRA"}`
- `GET /tasks` - list tasks
- `POST /tasks` - body: `{"title":"Prepare report","priority":"normal","due_at":null}`
- `POST /tasks/{id}/complete` - mark a task complete
- `GET /memory` and `PUT /memory` - simple key/value memory

## Cloud deployment

Deploy the FastAPI service to a hosting provider that supports Python ASGI applications. Configure:
- Start command: `uvicorn backend.api:app --host 0.0.0.0 --port $PORT` (adapt the port variable to the provider).
- Secret: `HF_TOKEN`.
- Optional environment variable: `ULTRA_MODEL`.
- Persistent volume or managed database before relying on task/memory persistence.

GitHub stores the source and runs CI; a GitHub repository alone does not host an always-on FastAPI server. Free hosting plans and model inference quotas can sleep, change, or be rate-limited. Check the provider's current terms and model availability before deployment.

## Android

Open `ultra-android` in Android Studio. Set the backend URL to your deployed HTTPS API endpoint in the app configuration before using the Android client. The emulator-only address `10.0.2.2` is not a production URL. Microphone and overlay features require runtime permissions and testing on a real device.

## Development checks

```powershell
py -m pytest
```

See the repair branch for current changes. The `main` branch has not been modified by this work.
