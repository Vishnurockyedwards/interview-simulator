# API Documentation

Base URL: `http://localhost:8000`

All endpoints return JSON. Protected endpoints require a `Bearer` token in the `Authorization` header.

---

## Authentication Flow

1. **Register** or **Login** to receive an `access_token` and `refresh_token`.
2. Include the access token in subsequent requests: `Authorization: Bearer <access_token>`.
3. Access tokens expire after 30 minutes. Use the refresh token to obtain a new pair.
4. Passwords are hashed with bcrypt; tokens are signed with HS256.

---

## Endpoints

### Auth

#### POST `/api/auth/register`

Create a new user account.

**Request Body:**
```json
{
  "email": "jane@example.com",
  "password": "securepass123",
  "full_name": "Jane Doe"
}
```

**Response (201):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
```

**Errors:**
| Code | Detail                                  |
| ---- | --------------------------------------- |
| 409  | A user with this email already exists   |
| 422  | Validation error (short password, etc.) |

---

#### POST `/api/auth/login`

Authenticate with email and password.

**Request Body:**
```json
{
  "email": "jane@example.com",
  "password": "securepass123"
}
```

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
```

**Errors:**
| Code | Detail                      |
| ---- | --------------------------- |
| 401  | Invalid email or password   |
| 403  | User account is inactive    |

---

#### GET `/api/auth/me`

Get the authenticated user's profile. **Requires authentication.**

**Response (200):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "jane@example.com",
  "full_name": "Jane Doe",
  "role": "candidate",
  "is_active": true,
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z"
}
```

---

#### PUT `/api/auth/me`

Update the authenticated user's profile. **Requires authentication.** All fields are optional.

**Request Body:**
```json
{
  "full_name": "Jane Smith",
  "email": "jane.smith@example.com",
  "password": "newpassword456"
}
```

**Response (200):** Updated `UserResponse` object.

**Errors:**
| Code | Detail                                |
| ---- | ------------------------------------- |
| 409  | A user with this email already exists |

---

### Interviews

#### POST `/api/interviews/`

Create a new interview session with AI-generated questions. **Requires authentication.**

**Request Body:**
```json
{
  "role": "SDE",
  "difficulty": "medium"
}
```

Valid `difficulty` values: `easy`, `medium`, `hard`.

**Response (201):**
```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "role": "SDE",
  "difficulty": "medium",
  "status": "pending",
  "total_score": null,
  "started_at": null,
  "completed_at": null,
  "created_at": "2024-01-15T11:00:00Z",
  "questions": [
    {
      "id": "q1-uuid",
      "interview_id": "a1b2c3d4-...",
      "question_text": "Explain the difference between a stack and a queue.",
      "question_type": "technical",
      "expected_answer": "A stack follows LIFO...",
      "order_number": 1,
      "created_at": "2024-01-15T11:00:00Z"
    }
  ]
}
```

**Errors:**
| Code | Detail                                   |
| ---- | ---------------------------------------- |
| 502  | Failed to generate interview questions   |

---

#### GET `/api/interviews/`

List all interviews for the authenticated user. **Requires authentication.**

**Response (200):** Array of interview summary objects (without nested questions).

---

#### GET `/api/interviews/{interview_id}`

Get full interview details including questions. **Requires authentication.**

**Errors:**
| Code | Detail                                     |
| ---- | ------------------------------------------ |
| 404  | Interview not found                        |
| 403  | You do not have access to this interview   |

---

#### POST `/api/interviews/{interview_id}/complete`

Mark an interview as completed and calculate final scores. **Requires authentication.**

**Response (200):** The completed `InterviewResponse` with `total_score` populated.

**Errors:**
| Code | Detail                                     |
| ---- | ------------------------------------------ |
| 404  | Interview not found                        |
| 403  | You do not have access to this interview   |

---

### Responses

#### POST `/api/responses/submit`

Submit a text answer for AI evaluation. **Requires authentication.**

**Request Body:**
```json
{
  "question_id": "q1-uuid",
  "answer_text": "A stack follows Last-In-First-Out ordering...",
  "is_voice_input": false,
  "audio_duration": null
}
```

**Response (201):**
```json
{
  "id": "score-uuid",
  "response_id": "response-uuid",
  "technical_score": 82.5,
  "communication_score": 75.0,
  "confidence_score": 70.0,
  "overall_score": 77.3,
  "strengths": ["Clear explanation of LIFO concept", "Good use of examples"],
  "weaknesses": ["Did not mention real-world use cases"],
  "suggestions": ["Include time complexity analysis"],
  "detailed_feedback": "## Overall Assessment\nYour answer demonstrates...",
  "created_at": "2024-01-15T11:05:00Z"
}
```

**Errors:**
| Code | Detail                         |
| ---- | ------------------------------ |
| 404  | Question not found             |
| 502  | Evaluation failed              |

---

#### POST `/api/responses/voice`

Submit a voice answer as an audio file. The audio is transcribed then evaluated. **Requires authentication.**

**Request:** Multipart form data with:
- `question_id` (UUID, query parameter)
- `audio` (file upload: mp3, wav, webm)

**Response (201):** Same `EvaluationResponse` schema as the text submission endpoint.

**Errors:**
| Code | Detail                                              |
| ---- | --------------------------------------------------- |
| 400  | Invalid audio file                                  |
| 422  | Could not transcribe any speech from the audio file |
| 502  | Audio transcription failed / Evaluation failed      |

---

#### GET `/api/responses/{response_id}`

Retrieve evaluation details for a previously submitted response. **Requires authentication.**

**Errors:**
| Code | Detail                                          |
| ---- | ----------------------------------------------- |
| 404  | Response not found / Evaluation not yet available |
| 403  | You do not have access to this response          |

---

### Analytics

#### GET `/api/analytics/dashboard`

Full analytics dashboard for the authenticated user. **Requires authentication.**

**Response (200):** Dashboard object containing overall statistics, recent score trends, and topic performance data.

---

#### GET `/api/analytics/trends`

Score trends over time. **Requires authentication.**

**Query Parameters:**
| Parameter | Type | Default | Description               |
| --------- | ---- | ------- | ------------------------- |
| `days`    | int  | 30      | Lookback period (1-365)   |

**Response (200):** Array of `ScoreTrend` objects with date and average scores.

---

#### GET `/api/analytics/weak-areas`

Topics where the user scores below the performance threshold. **Requires authentication.**

**Response (200):** Array of `TopicPerformance` objects sorted by average score ascending.

---

### Health

#### GET `/health`

Application health check. No authentication required.

**Response (200):**
```json
{
  "status": "healthy",
  "app": "AI Interview Simulator",
  "version": "1.0.0",
  "environment": "development"
}
```

---

## Error Response Format

All errors follow a consistent structure:

```json
{
  "detail": "Human-readable error message"
}
```

For validation errors (422):

```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "value is not a valid email address",
      "type": "value_error"
    }
  ]
}
```

## Common Error Codes

| Code | Meaning                  |
| ---- | ------------------------ |
| 400  | Bad request              |
| 401  | Unauthorized (missing or invalid token) |
| 403  | Forbidden (insufficient permissions)    |
| 404  | Resource not found       |
| 409  | Conflict (duplicate resource)           |
| 422  | Validation error         |
| 500  | Internal server error    |
| 502  | Bad gateway (upstream AI service failure) |
