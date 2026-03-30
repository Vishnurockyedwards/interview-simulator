# AI Interview Simulator

A full-stack, AI-powered mock interview platform that generates role-specific questions, evaluates candidate responses in real time, and delivers actionable feedback with detailed scoring across technical accuracy, communication quality, and confidence metrics.

Built for job seekers who want data-driven practice and for developers who want to see a production-grade AI application architecture.

---

## Architecture

```
                         +-------------------+
                         |   React Frontend  |
                         |  (Vite + Tailwind)|
                         +--------+----------+
                                  |
                              REST API
                                  |
                         +--------v----------+
                         |   FastAPI Backend  |
                         |    (Async Python)  |
                         +----+----+----+-----+
                              |    |    |
                 +------------+    |    +-------------+
                 |                 |                   |
          +------v------+  +------v------+   +--------v--------+
          |  PostgreSQL  |  |    Redis    |   |   AI Pipeline   |
          |   (Data)     |  |  (Cache /   |   | (OpenAI/Gemini) |
          |              |  |   Queue)    |   |                 |
          +--------------+  +-------------+   +---------+-------+
                                                        |
                                              +---------v-------+
                                              |   Embeddings +  |
                                              |   RAG Retriever |
                                              +-----------------+
```

## Tech Stack

| Layer        | Technology                                            |
| ------------ | ----------------------------------------------------- |
| Frontend     | React 18, Vite, Tailwind CSS, Recharts, React Router  |
| Backend      | FastAPI, SQLAlchemy 2.0 (async), Pydantic v2, Uvicorn |
| Database     | PostgreSQL 16 with asyncpg driver                     |
| Cache/Queue  | Redis 7                                               |
| AI Models    | OpenAI GPT-4o, Google Gemini 1.5 Pro                  |
| Auth         | JWT (access + refresh tokens), bcrypt password hashing |
| DevOps       | Docker, Docker Compose, multi-stage builds             |

## Features

- **AI-Generated Questions** -- Role-specific interview questions (SDE, Data Scientist, Product Manager, and 9 more roles) at four difficulty levels, generated dynamically by LLM.
- **Multi-Modal Input** -- Answer via text or voice recording with automatic speech-to-text transcription.
- **Three-Dimensional Scoring** -- Every answer is scored on technical accuracy (embedding similarity + LLM), communication quality (structure, vocabulary, length), and confidence (hedge-word analysis, speaking pace).
- **Detailed Feedback** -- Strengths, weaknesses, and concrete action items generated per response.
- **Analytics Dashboard** -- Score trends over time, weak-area identification, and topic-level performance breakdowns.
- **RAG-Enhanced Evaluation** -- Retrieval-Augmented Generation pipeline for more accurate expected-answer comparisons.
- **Secure Authentication** -- JWT-based auth with access/refresh token rotation and bcrypt hashing.
- **Background Workers** -- Async task queue for email notifications and session cleanup.
- **Fully Containerized** -- One-command deployment with Docker Compose.

## Getting Started

### Prerequisites

- Python 3.12+
- Node.js 18+ and npm
- PostgreSQL 16+
- Redis 7+
- An OpenAI or Google AI API key
- Docker and Docker Compose (optional, for containerized setup)

### Option 1: Run with Docker (recommended)

```bash
# Clone the repository
git clone https://github.com/your-username/ai-interview-simulator.git
cd ai-interview-simulator

# Create environment files
cp backend/.env.example backend/.env   # then edit with your API keys
cp frontend/.env.example frontend/.env

# Start all services
docker compose up --build

# Seed the database (optional)
docker compose exec backend python -m scripts.seed_data
```

The frontend will be available at `http://localhost:3000` and the API at `http://localhost:8000`.

### Option 2: Run Locally

```bash
# --- Backend ---
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Configure environment
cp .env.example .env             # edit DATABASE_URL, API keys, etc.

# Start the API server
uvicorn app.main:app --reload --port 8000

# --- Frontend (separate terminal) ---
cd frontend
npm install
npm run dev                      # starts on http://localhost:5173
```

Or use the convenience script:

```bash
./scripts/run_dev.sh
```

## API Endpoints

### Authentication

| Method | Path              | Description                  |
| ------ | ----------------- | ---------------------------- |
| POST   | `/api/auth/register` | Create a new user account |
| POST   | `/api/auth/login`    | Authenticate and get tokens |
| GET    | `/api/auth/me`       | Get current user profile    |
| PUT    | `/api/auth/me`       | Update user profile         |

### Interviews

| Method | Path                                | Description                              |
| ------ | ----------------------------------- | ---------------------------------------- |
| POST   | `/api/interviews/`                  | Create a new interview session           |
| GET    | `/api/interviews/`                  | List all interviews for the current user |
| GET    | `/api/interviews/{id}`              | Get interview details with questions     |
| POST   | `/api/interviews/{id}/complete`     | Mark interview as completed              |

### Responses

| Method | Path                      | Description                            |
| ------ | ------------------------- | -------------------------------------- |
| POST   | `/api/responses/submit`   | Submit a text answer for evaluation    |
| POST   | `/api/responses/voice`    | Submit a voice answer (audio upload)   |
| GET    | `/api/responses/{id}`     | Get evaluation details for a response  |

### Analytics

| Method | Path                        | Description                          |
| ------ | --------------------------- | ------------------------------------ |
| GET    | `/api/analytics/dashboard`  | Full analytics dashboard             |
| GET    | `/api/analytics/trends`     | Score trends over time               |
| GET    | `/api/analytics/weak-areas` | Identify weak areas by topic         |

### Health

| Method | Path       | Description        |
| ------ | ---------- | ------------------ |
| GET    | `/health`  | Application health |

## Scoring Methodology

Each candidate response is evaluated across three dimensions, combined into a weighted overall score:

```
Overall Score = (Technical x 0.50) + (Communication x 0.30) + (Confidence x 0.20)
```

### Technical Accuracy (50%)

A hybrid approach that blends two signals:
1. **Embedding Similarity (40% weight)** -- The candidate's answer and the expected answer are converted to vector embeddings; cosine similarity is mapped to a 0-100 scale.
2. **LLM Evaluation (60% weight)** -- GPT-4o or Gemini assesses factual correctness, depth, and relevance against the expected answer.

### Communication Quality (30%)

Evaluated through structural heuristics (30%) and LLM analysis (70%):
- **Length score** -- Ideal range is 50-300 words; too short or too verbose is penalized.
- **Sentence structure** -- Average sentence length of 10-25 words scores highest.
- **Vocabulary diversity** -- Type-token ratio measures lexical range.

### Confidence (20%)

Derived from textual and (optionally) vocal signals:
- **Hedge-word penalty** -- Words like "maybe", "I guess", "probably" reduce the score.
- **Assertiveness baseline** -- Longer, more decisive answers score higher.
- **Speaking pace** (voice only) -- 120-160 words per minute is the ideal range.

## Screenshots

> *Screenshots will be added here after the UI is finalized.*

| Screen | Description |
| ------ | ----------- |
| ![Landing Page](docs/screenshots/landing.png) | Landing page with role selection |
| ![Interview Session](docs/screenshots/interview.png) | Live interview with timer and voice input |
| ![Score Report](docs/screenshots/scores.png) | Detailed scoring breakdown |
| ![Analytics Dashboard](docs/screenshots/analytics.png) | Performance trends and weak areas |

## Project Structure

```
ai-interview-simulator/
├── backend/
│   ├── app/
│   │   ├── ai/                # LLM client, embeddings, RAG pipeline, prompts
│   │   ├── api/               # FastAPI routes and dependencies
│   │   ├── core/              # Config, security, constants, logging
│   │   ├── db/                # Database engine and session management
│   │   ├── models/            # SQLAlchemy ORM models
│   │   ├── schemas/           # Pydantic request/response schemas
│   │   ├── services/          # Business logic layer
│   │   ├── tests/             # Pytest test suite
│   │   ├── utils/             # Helpers, validators, formatters
│   │   ├── workers/           # Background task queue and task definitions
│   │   └── main.py            # Application entry point
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/        # Reusable UI components
│   │   ├── context/           # React context providers
│   │   ├── hooks/             # Custom React hooks
│   │   ├── pages/             # Page-level components
│   │   └── services/          # API client layer
│   ├── package.json
│   └── index.html
├── docs/                      # Architecture, API docs, setup guide
├── scripts/                   # Dev scripts and database seeding
├── docker-compose.yml
└── README.md
```

## Contributing

Contributions are welcome. Please follow these steps:

1. Fork the repository.
2. Create a feature branch: `git checkout -b feature/your-feature`.
3. Write tests for any new functionality.
4. Ensure all tests pass: `cd backend && pytest`.
5. Commit with a descriptive message and open a pull request.

Please keep pull requests focused on a single concern and include relevant test coverage.

## License

This project is licensed under the [MIT License](LICENSE).

```
MIT License

Copyright (c) 2024 AI Interview Simulator

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
