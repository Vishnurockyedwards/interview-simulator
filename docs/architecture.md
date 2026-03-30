# System Architecture

This document describes the high-level architecture, module responsibilities, data flow, and AI pipeline of the AI Interview Simulator.

---

## High-Level Flow

```
 User (Browser)
      |
      |  HTTPS / WebSocket
      v
+---------------------+
|   React Frontend    |  Single-page application
|   (Vite + Tailwind) |  Components, hooks, context
+----------+----------+
           |
           |  REST API (JSON)
           v
+----------+----------+
|   FastAPI Backend    |  Async request handling
|                      |  JWT auth middleware
+--+------+------+----+
   |      |      |
   v      v      v
 Auth   Interview  Response
 Routes  Routes    Routes   ──────> Evaluation Service
   |      |                              |
   v      v                              v
+------+ +----------+          +------------------+
| User | | Interview |         |   AI Pipeline    |
|Model | |  Model    |         | (LLM + Embeddings|
+------+ +----------+         |  + RAG)           |
   |      |                    +--------+---------+
   v      v                             |
+------------------------------+        v
|        PostgreSQL             |   OpenAI / Gemini
|  users, interviews, questions |   External APIs
|  responses, scores            |
+------------------------------+

         +----------+
         |  Redis   |  Session cache
         |          |  Task queue
         +----------+
```

## Module Descriptions

### Frontend (`frontend/`)

| Module               | Purpose                                                    |
| -------------------- | ---------------------------------------------------------- |
| `pages/`             | Top-level route components (landing, auth, interview, dashboard) |
| `components/auth/`   | Login and signup forms with validation                     |
| `components/interview/` | Question cards, answer input, voice recorder, timer      |
| `components/dashboard/` | Analytics cards, score charts, weak-area panels          |
| `components/common/` | Shared UI primitives (Button, Loader, Navbar)              |
| `context/`           | AuthContext for global authentication state                 |
| `hooks/`             | `useAuth` and `useInterview` custom hooks                  |
| `services/`          | Axios-based API client and analytics service               |

### Backend (`backend/app/`)

| Module        | Purpose                                                          |
| ------------- | ---------------------------------------------------------------- |
| `api/routes/` | FastAPI routers: auth, interview, response, analytics, health    |
| `api/deps.py` | Dependency injection: current user resolution, service factories |
| `core/`       | Application config (env-based), security (JWT, bcrypt), constants, structured logging |
| `db/`         | SQLAlchemy async engine, session factory, declarative base       |
| `models/`     | ORM models: User, Interview, Question, Response, Score           |
| `schemas/`    | Pydantic v2 schemas for request validation and response serialization |
| `services/`   | Business logic: InterviewService, EvaluationService, AnalyticsService, VoiceService |
| `ai/`         | LLM client abstraction, embeddings service, prompt templates, RAG pipeline |
| `workers/`    | Async task queue and background task definitions                 |
| `utils/`      | Formatters, validators, general helpers                          |
| `tests/`      | Pytest suite covering auth, interviews, and evaluation logic     |

### Infrastructure

| Component        | Purpose                                                    |
| ---------------- | ---------------------------------------------------------- |
| PostgreSQL 16    | Primary relational data store with UUID primary keys       |
| Redis 7          | Caching layer and lightweight async task queue             |
| Docker Compose   | Orchestrates all services with health checks and volumes   |

## Data Flow

### 1. User Registration / Login

```
Client  ──POST /api/auth/register──>  Auth Route
                                        │
                                        ├─ Validate schema (Pydantic)
                                        ├─ Check email uniqueness (DB)
                                        ├─ Hash password (bcrypt)
                                        ├─ Insert User record
                                        └─ Return JWT access + refresh tokens
```

### 2. Interview Session Creation

```
Client  ──POST /api/interviews/──>  Interview Route
                                       │
                                       ├─ Verify JWT (get_current_user)
                                       ├─ Create Interview record (status=pending)
                                       ├─ Call LLM to generate questions
                                       │     └─ role, difficulty, count → prompt → LLM API
                                       ├─ Persist Question records
                                       └─ Return interview with questions
```

### 3. Answer Submission and Evaluation

```
Client  ──POST /api/responses/submit──>  Response Route
                                            │
                                            ├─ Verify JWT
                                            ├─ Fetch Question + expected answer
                                            ├─ Create Response record
                                            ├─ AI Evaluation Pipeline:
                                            │     ├─ Technical: embedding similarity (40%)
                                            │     │             + LLM accuracy (60%)
                                            │     ├─ Communication: heuristic analysis (30%)
                                            │     │                 + LLM quality (70%)
                                            │     ├─ Confidence: hedge-word analysis
                                            │     │              + voice pace (if applicable)
                                            │     └─ LLM feedback: strengths, weaknesses,
                                            │                       suggestions, action items
                                            ├─ Persist Score record
                                            └─ Return evaluation response
```

### 4. Analytics Retrieval

```
Client  ──GET /api/analytics/dashboard──>  Analytics Route
                                              │
                                              ├─ Verify JWT
                                              ├─ Aggregate scores across interviews
                                              ├─ Compute trends (daily averages)
                                              ├─ Identify weak areas (below threshold)
                                              └─ Return dashboard payload
```

## AI Pipeline Details

### LLM Client (`ai/llm_client.py`)

The LLM client is a provider-agnostic abstraction supporting both OpenAI and Google Gemini. It exposes three primary methods:

1. **`generate_questions(role, difficulty, count, question_type)`** -- Sends a structured prompt to the LLM requesting interview questions with expected answers, parses the JSON response, and returns a list of question dictionaries.

2. **`evaluate_answer(question, answer, expected_answer)`** -- Sends the question-answer pair to the LLM for qualitative evaluation. Returns technical accuracy score, communication quality score, strengths, weaknesses, and suggestions.

3. **`generate_feedback(scores, question, answer)`** -- Given numeric scores and the Q&A pair, generates a detailed feedback document with overall assessment, technical depth analysis, communication tips, confidence-building advice, and action items.

### Embeddings Service (`ai/embeddings.py`)

Converts text into vector embeddings using the configured provider. The primary method `compute_similarity(text_a, text_b)` returns a cosine similarity score (0.0 to 1.0) used as the embedding-based component of technical scoring.

### RAG Pipeline (`ai/rag/`)

- **Vector Store** (`vector_store.py`) -- Manages the vector index for storing and retrieving reference answers and domain knowledge.
- **Retriever** (`retriever.py`) -- Given a question and candidate answer, retrieves the most relevant reference documents to augment the LLM evaluation prompt with additional context.

### Prompt Templates (`ai/prompts/`)

Three prompt templates stored as text files:
- `question_prompt.txt` -- Template for generating interview questions.
- `evaluation_prompt.txt` -- Template for evaluating a candidate's answer.
- `feedback_prompt.txt` -- Template for generating detailed feedback.

## Database Schema Overview

```
┌──────────────┐       ┌──────────────────┐       ┌──────────────┐
│    users     │       │   interviews     │       │  questions   │
├──────────────┤       ├──────────────────┤       ├──────────────┤
│ id (UUID PK) │──┐    │ id (UUID PK)     │──┐    │ id (UUID PK) │
│ email        │  │    │ user_id (FK)     │  │    │ interview_id │
│ hashed_pwd   │  └───>│ role             │  └───>│ question_text│
│ full_name    │       │ difficulty       │       │ question_type│
│ role         │       │ status           │       │ expected_ans │
│ is_active    │       │ total_score      │       │ order_number │
│ created_at   │       │ started_at       │       │ created_at   │
│ updated_at   │       │ completed_at     │       └──────┬───────┘
└──────────────┘       │ created_at       │              │
                       └──────────────────┘              │ 1:1
        ┌──────────────────────┐                         │
        │      responses       │                         │
        ├──────────────────────┤       ┌─────────────────v──┐
        │ id (UUID PK)         │       │      scores        │
        │ question_id (FK)  <──┘       ├────────────────────┤
        │ user_id (FK)         │       │ id (UUID PK)       │
        │ answer_text          │──────>│ response_id (FK)   │
        │ is_voice_input       │  1:1  │ technical_score    │
        │ audio_duration       │       │ communication_score│
        │ created_at           │       │ confidence_score   │
        └──────────────────────┘       │ overall_score      │
                                       │ strengths (JSON)   │
                                       │ weaknesses (JSON)  │
                                       │ suggestions (JSON) │
                                       │ detailed_feedback  │
                                       │ created_at         │
                                       └────────────────────┘
```

### Key Relationships

- **User -> Interview**: One-to-many. A user can have many interview sessions.
- **Interview -> Question**: One-to-many (ordered). Each interview contains a set of generated questions.
- **Question -> Response**: One-to-one. Each question has at most one submitted response.
- **Response -> Score**: One-to-one. Each response produces exactly one score record upon evaluation.
