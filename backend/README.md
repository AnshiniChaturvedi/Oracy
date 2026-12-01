# backend

FastAPI application: REST endpoints under `/api/v1`, validation, database access, orchestration, and application business logic.

The API provides `GET /api/v1/health`, MongoDB-backed authentication, and `POST /api/v1/resumes/analyze` for PDF/DOCX resume analysis. Set `MONGODB_URI` and `MONGODB_DB_NAME` in your environment. The API requires a MongoDB URI; the database name defaults to `oracy_db`. Resume analysis runs locally with spaCy tokenization and phrase matching against the configured skill and role vocabulary. It does not use an LLM, external NLP model, or third-party analysis API; no analysis API key or model download is required.

From the `backend` directory in PowerShell, create a virtual environment and install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item ..\.env.example .env
```

If `.venv` already exists, activate it and rerun `python -m pip install -r requirements.txt` so newly added dependencies such as spaCy are installed into that environment. Start the server from the same activated environment with `python -m uvicorn app.main:app --reload`; this ensures the server uses the Python interpreter where the dependencies were installed.

Set `MONGODB_URI` in `backend\.env` to a working MongoDB connection string before starting the API. The application intentionally requires this setting and exits at startup when it is missing. For MongoDB Atlas, make sure the cluster is running and your current IP address is allowed in Atlas Network Access.

Then start the API:

```powershell
uvicorn app.main:app --reload
```

The API is available at `http://127.0.0.1:8000`; health and authentication routes are under `/api/v1`.
