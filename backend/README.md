# CareerPilot AI — Backend

FastAPI backend powering authentication, resume parsing, ATS scoring, AI career coaching, mock interviews, and vector search.

## Local Setup

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
```

> **Note:** On Windows, you can also run `run.bat` from the repository root to start both backend and frontend automatically.

## Database & Seeding

### PostgreSQL (Default in `.env.example`)
```bash
alembic upgrade head
python -m scripts.seed
```

### Local SQLite Fallback
For local development without PostgreSQL, configure `.env` with:
```env
DATABASE_URL=sqlite+aiosqlite:///./careerpilot.db
DATABASE_URL_SYNC=sqlite:///./careerpilot.db
```
*(Ensure `aiosqlite` is installed in the virtual environment when using the SQLite driver.)*

## Running the Server

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000 --log-level info
```

API documentation endpoints:
- Swagger UI: `http://localhost:8000/api/docs`
- ReDoc: `http://localhost:8000/api/redoc`

## Running Tests

Async test execution (`asyncio_mode = auto`) is configured in [`pytest.ini`](pytest.ini), covering authentication flows, ATS scoring, JD extraction, security helpers, and FastAPI health routes:

```bash
pytest tests/ -v
```
