# Setup Guide

Step-by-step instructions for running the AI Interview Simulator locally and with Docker.

---

## Prerequisites

| Tool              | Minimum Version | Purpose                     |
| ----------------- | --------------- | --------------------------- |
| Python            | 3.12            | Backend runtime             |
| Node.js           | 18              | Frontend build and dev server |
| npm               | 9               | Package management          |
| PostgreSQL        | 16              | Primary database            |
| Redis             | 7               | Cache and task queue        |
| Docker (optional) | 24              | Containerized deployment    |
| Docker Compose    | 2.20            | Multi-container orchestration |

You will also need at least one AI provider API key:
- **OpenAI**: Get a key at https://platform.openai.com/api-keys
- **Google AI**: Get a key at https://aistudio.google.com/app/apikey

---

## Environment Setup

### Backend Environment

Create `backend/.env` from the example or manually:

```bash
cd backend
cp .env.example .env
```

Required variables:

```env
# Application
APP_NAME=AI Interview Simulator
DEBUG=true
ENVIRONMENT=development

# Database
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/interview_simulator

# Redis
REDIS_URL=redis://localhost:6379/0

# Security (generate a real secret for production)
SECRET_KEY=your-secret-key-at-least-32-characters-long

# AI Provider (at least one required)
OPENAI_API_KEY=sk-your-openai-key
GOOGLE_API_KEY=your-google-ai-key
```

### Frontend Environment

Create `frontend/.env`:

```env
VITE_API_BASE_URL=http://localhost:8000
```

---

## Database Setup

### Option A: Local PostgreSQL

1. Install PostgreSQL 16 for your platform.

2. Create the database:

```bash
psql -U postgres
```

```sql
CREATE DATABASE interview_simulator;
\q
```

3. Run migrations (from the backend directory):

```bash
cd backend
alembic upgrade head
```

4. (Optional) Seed sample data:

```bash
python -m scripts.seed_data
```

### Option B: Docker PostgreSQL Only

If you prefer to run just the database in Docker:

```bash
docker run -d \
  --name ais-postgres \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=interview_simulator \
  -p 5432:5432 \
  postgres:16-alpine
```

---

## Running Locally

### Start the Backend

```bash
cd backend

# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate        # Linux/macOS
# .venv\Scripts\activate         # Windows

# Install dependencies
pip install -r requirements.txt

# Run database migrations
alembic upgrade head

# Start the development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`. Interactive docs (Swagger UI) are at `http://localhost:8000/docs` when `DEBUG=true`.

### Start the Frontend

In a separate terminal:

```bash
cd frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```

The frontend will be available at `http://localhost:5173` (Vite default) or the port shown in the terminal.

### Using the Dev Script

Alternatively, start both services at once:

```bash
chmod +x scripts/run_dev.sh
./scripts/run_dev.sh
```

This script starts the backend and frontend in the background and tails their logs.

---

## Running with Docker

### Full Stack

```bash
# Build and start all services
docker compose up --build

# Run in the background
docker compose up --build -d

# View logs
docker compose logs -f

# Stop all services
docker compose down

# Stop and remove volumes (resets database)
docker compose down -v
```

### Useful Docker Commands

```bash
# Run database migrations inside the container
docker compose exec backend alembic upgrade head

# Seed the database
docker compose exec backend python -m scripts.seed_data

# Open a shell in the backend container
docker compose exec backend bash

# Connect to the database
docker compose exec postgres psql -U postgres -d interview_simulator

# Check service health
docker compose ps
```

---

## Running Tests

```bash
cd backend

# Install test dependencies (if not already in requirements.txt)
pip install pytest pytest-asyncio httpx

# Run all tests
pytest

# Run with verbose output
pytest -v

# Run a specific test file
pytest app/tests/test_auth.py

# Run with coverage
pytest --cov=app --cov-report=html
```

---

## Troubleshooting

### Database connection refused

**Symptom:** `ConnectionRefusedError` or `could not connect to server`

**Solutions:**
- Verify PostgreSQL is running: `pg_isready -h localhost -p 5432`
- Check the `DATABASE_URL` in `backend/.env` matches your PostgreSQL credentials.
- If using Docker, ensure the postgres container is healthy: `docker compose ps`

### Redis connection error

**Symptom:** `ConnectionError: Error connecting to redis`

**Solutions:**
- Verify Redis is running: `redis-cli ping` should return `PONG`.
- Check `REDIS_URL` in `backend/.env`.
- The application will function without Redis but background tasks and caching will be unavailable.

### AI API errors (502 Bad Gateway)

**Symptom:** `Failed to generate interview questions` or `Evaluation failed`

**Solutions:**
- Verify your API key is set in `backend/.env`.
- Check your API key has sufficient quota/credits.
- Test connectivity: `curl https://api.openai.com/v1/models -H "Authorization: Bearer $OPENAI_API_KEY"`

### Port already in use

**Symptom:** `OSError: [Errno 98] Address already in use`

**Solutions:**
- Kill the process using the port: `lsof -ti:8000 | xargs kill -9`
- Or change the port: `uvicorn app.main:app --port 8001`

### Frontend cannot reach backend (CORS)

**Symptom:** Browser console shows `CORS policy` errors.

**Solutions:**
- Ensure the frontend URL is listed in `ALLOWED_ORIGINS` in `backend/app/core/config.py`.
- Default allowed origins are `http://localhost:3000` and `http://localhost:5173`.

### Docker build fails on Windows

**Symptom:** Line-ending issues or permission errors during Docker build.

**Solutions:**
- Configure git to use LF line endings: `git config core.autocrlf input`
- Add a `.dockerignore` to exclude `node_modules`, `.venv`, and `.git`.

### Alembic migration errors

**Symptom:** `alembic upgrade head` fails with relation errors.

**Solutions:**
- Ensure the database exists: `CREATE DATABASE interview_simulator;`
- Check that `DATABASE_URL` points to the correct database.
- If starting fresh, drop and recreate: `alembic downgrade base && alembic upgrade head`
