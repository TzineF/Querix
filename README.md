<div align="center">

<img src="docs/banner.png" alt="Querix: explore your database using natural language" width="100%" />

<br />
<br />

**Ask a PostgreSQL database a question in plain English. Get validated, read-only SQL, the results and a chart.**

[![Live app](https://img.shields.io/badge/Live_app-querix--nu.vercel.app-512B81?style=for-the-badge&logo=vercel&logoColor=white)](https://querix-nu.vercel.app)
[![Release](https://img.shields.io/github/v/release/TzineF/Querix?style=for-the-badge&color=35155D)](https://github.com/TzineF/Querix/releases)

[Features](#features) · [Architecture](#architecture) · [Security](#security-model) · [Quick start](#quick-start) · [Configuration](#configuration) · [API](#api-reference) · [Deployment](#deployment)

</div>

## Tech stack

**Backend**

![Python](https://img.shields.io/badge/Python_3.14-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic_2-E92063?style=for-the-badge&logo=pydantic&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy_2-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white)
![Celery](https://img.shields.io/badge/Celery_5-37814A?style=for-the-badge&logo=celery&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)

**AI**

![LangGraph](https://img.shields.io/badge/LangGraph-1C3C3C?style=for-the-badge&logo=langgraph&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Gemini-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-F55036?style=for-the-badge)
![OpenRouter](https://img.shields.io/badge/OpenRouter-6566F1?style=for-the-badge&logo=openrouter&logoColor=white)

**Frontend**

![Next.js](https://img.shields.io/badge/Next.js_16-000000?style=for-the-badge&logo=nextdotjs&logoColor=white)
![React](https://img.shields.io/badge/React_19-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![TypeScript](https://img.shields.io/badge/TypeScript_5-3178C6?style=for-the-badge&logo=typescript&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS_4-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)
![shadcn/ui](https://img.shields.io/badge/shadcn%2Fui-000000?style=for-the-badge&logo=shadcnui&logoColor=white)
![TanStack Query](https://img.shields.io/badge/TanStack_Query_5-FF4154?style=for-the-badge&logo=reactquery&logoColor=white)

**Data and infrastructure**

![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![Neon](https://img.shields.io/badge/Neon-00E599?style=for-the-badge&logo=neon&logoColor=black)
![Redis](https://img.shields.io/badge/Redis-FF4438?style=for-the-badge&logo=redis&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Vercel](https://img.shields.io/badge/Vercel-000000?style=for-the-badge&logo=vercel&logoColor=white)
![Render](https://img.shields.io/badge/Render-000000?style=for-the-badge&logo=render&logoColor=white)

## Overview

Querix is a full-stack text-to-SQL application. A LangGraph agent reads the live schema of the connected database, asks a language model for a query, checks that query against a strict allowlist, runs it in a read-only transaction and, if PostgreSQL reports a fixable mistake, corrects it and tries again.

Every new account starts on a built-in demo shop database. Users can then save the credentials for their own PostgreSQL database, and every feature works against that database instead.

The central design rule is that **model output is untrusted input**. The prompt asks for safe SQL, but nothing relies on the model complying: a parser-based validator, a read-only transaction and database permissions each enforce it separately.

<details>
<summary><b>Table of contents</b></summary>

- [Tech stack](#tech-stack)
- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Security model](#security-model)
- [Data model](#data-model)
- [Quick start](#quick-start)
- [Configuration](#configuration)
- [API reference](#api-reference)
- [Python client](#python-client)
- [Testing](#testing)
- [Evaluation](#evaluation)
- [Deployment](#deployment)
- [Project structure](#project-structure)
- [Known limitations](#known-limitations)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

</details>

## Features

### Ask your database

![Ask database page with suggested questions](docs/screenshots/ask-database.png)

- **Plain-English questions.** Each answer includes an explanation, the generated SQL, the rows, the execution time, the model used and the number of corrections.
- **Follow-up questions.** The last 10 messages of a conversation are sent as context, so "now only for Germany" works.
- **Table and chart views.** Bar, line and pie charts with selectable axes, plus CSV export.
- **Relevant suggestions.** Starter questions use table names from the connected database.

### Schema explorer

![Schema explorer showing the customers table](docs/screenshots/schema-explorer.png)

Browse and search the tables and views in the `public` schema, with columns, types, nullability, primary keys, foreign-key relationships and indexes. The agent builds its prompt from the same discovery code.

### Connections

![Connections page showing status, latency and read-only access](docs/screenshots/connections.png)

- Save one PostgreSQL database per user. Querix tests the connection before storing it.
- See live status, latency, SSL mode and whether the session is read-only.
- Disconnect at any time to delete the saved credentials and return to the demo.

### Query history

![Query history page with generated SQL](docs/screenshots/query-history.png)

Search past questions or SQL, filter by status, and reopen the conversation a query came from. The Overview page summarises totals and the success rate from the same records.

### Audit logs

![Audit logs page with structured event details](docs/screenshots/audit-logs.png)

A per-user record of executed queries, saved or deleted connections, and created or deleted saved queries. Query events include the provider, model, status and retry count.

### Also included

| Feature | What it does |
|---|---|
| **Saved queries** | Keeps frequently used questions |
| **Background jobs** | Runs a question through Celery, optionally delayed by up to 5 minutes |
| **Settings** | Shows the active model, temperature, timeouts and row limit |
| **Themes** | Light and dark modes |

## Architecture

```mermaid
flowchart LR
    U([Browser]) --> W["Next.js frontend"]
    W <-->|"session and JWT"| N["Neon Auth"]
    U -->|"HTTPS + Bearer JWT"| A["FastAPI backend"]
    A -.->|"JWKS public keys"| N
    A --> G["LangGraph agent"]
    G --> L["Gemini / Groq / OpenRouter / FreeLLMAPI"]
    G -->|"read-only SQL"| T[("Target database<br/>demo or user's own")]
    A --> D[("Application database")]
    A --> R[("Redis")]
    R --> C["Celery worker"]
    C --> D
    C --> G
```

| Component | Responsibility |
|---|---|
| **Next.js frontend** | Pages, session handling and route protection. The browser calls the API directly with a JWT. |
| **FastAPI backend** | Authentication, rate limiting, persistence and agent execution |
| **Target database** | The database being questioned, reached through `psycopg` and always read-only |
| **Application database** | Conversations, history, saved queries, audit logs and encrypted connections, reached through `asyncpg` |
| **Redis** | Rate-limit counters, the Celery broker and job results |

### Agent workflow

```mermaid
flowchart TD
    S([Question]) --> G["generate<br/>schema + history to LLM"]
    G -->|"SQL returned"| V["validate<br/>parse, allowlist, row limit"]
    G -->|"no SQL or provider error"| F([Failed])
    V -->|"allowed"| E["execute<br/>read-only transaction"]
    V -->|"rejected"| F
    E -->|"success"| D([Completed])
    E -->|"correctable error, retries left"| C["correct<br/>SQL + error to LLM"]
    E -->|"other error"| F
    C -->|"new SQL"| V
    C -->|"no fix"| F
```

- **Corrected SQL is validated again.** There is no path from the model to the database that skips `validate`.
- **Only fixable errors are retried.** These are the SQLSTATE codes for syntax errors (`42601`), undefined columns (`42703`), undefined functions (`42883`), invalid grouping (`42803`) and ambiguous columns (`42702`).
- **Validation failures stop the run.** A query that breaks a safety rule is not sent back for another attempt.
- **Retries are bounded.** The default is 2 corrections and the maximum is 5. Provider timeouts, 408, 429 and 5xx responses have their own retries with exponential backoff and jitter.

### Request lifecycle

```mermaid
sequenceDiagram
    autonumber
    participant B as Browser
    participant A as FastAPI
    participant R as Redis
    participant P as App database
    participant M as LLM
    participant T as Target database

    B->>A: POST /api/v1/query with JWT
    A->>A: Verify signature, issuer, audience, expiry
    A->>R: Check rate limit
    A->>P: Load the user's connection and conversation
    A->>T: Read schema
    A->>M: Schema, history and question
    M-->>A: SQL and explanation as JSON
    A->>T: Re-read schema for the table allowlist
    A->>A: Validate SQL and cap rows
    A->>T: Execute in a read-only transaction
    T-->>A: Rows
    A->>P: Save messages, history and audit event
    A-->>B: SQL, explanation, results
```

### Design decisions

| Decision | Reason |
|---|---|
| Credentials travel in a `ContextVar`, not in the LangGraph state | Graph state can be traced or logged |
| Unreadable saved credentials return an error | Falling back to the demo would silently answer from the wrong database |
| Workers receive a user ID and load credentials themselves | Database passwords are never written to Redis |
| Read-only mode and timeouts are set per transaction | Connection poolers such as PgBouncer reject them as startup options |
| Prepared statements are disabled on target connections | They break behind transaction poolers |
| The application database session is released before model calls | Slow LLM responses do not hold pooled connections |

## Security model

Querix runs machine-generated SQL against real databases, so it uses several independent layers.

| Layer | Protection |
|---|---|
| **1. Prompt** | Requests read-only SQL and treats questions, schema and history as data. Helpful, but not trusted. |
| **2. Parser** | `sqlglot` must parse exactly one top-level `SELECT`. Writes, DDL, `SELECT INTO` and row locks are rejected anywhere in the tree. |
| **3. Allowlists** | Only discovered tables in `public` and an explicit list of functions may be used. System catalogs and schema-qualified functions are refused. |
| **4. Row limit** | A `LIMIT` is added or reduced to `SQL_MAX_ROWS`. |
| **5. Transaction** | Runs under `SET TRANSACTION READ ONLY` with a statement timeout, and is always rolled back. |
| **6. Database role** | A `SELECT`-only role is the final guarantee. See [`permissions.sql`](backend/sql/permissions.sql). |

**User-supplied connections**

- Passwords are encrypted with Fernet (AES-128-CBC with HMAC-SHA256) before storage and are never returned by the API.
- Host names are resolved first, and private, loopback and link-local addresses are refused to prevent server-side request forgery.
- The connection is pinned to the address that was checked, so DNS cannot change between the check and the connection.
- SSL encryption is always required. The server certificate itself is not verified (`sslmode=require`).

**API**

- JWTs are verified against Neon Auth's public keys, with issuer, audience, expiry and subject required.
- User data is filtered by the authenticated user ID, and background jobs can be read only by their owner.
- Rate limits are counted per user in Redis. If Redis is unavailable, limited endpoints return 503 instead of running unprotected.
- Request bodies are capped, CORS origins are explicit, and security headers are added to responses.

> [!IMPORTANT]
> **What the LLM provider receives:** your question, the table and column names, and recent conversation messages. Those messages include earlier query results, so row data is sent when you ask a follow-up in the same conversation. Results are also stored in the application database as history.

> [!TIP]
> Connect with a dedicated role that has only `SELECT` on the tables you want to expose. Do not use an owner or superuser account.

## Data model

```mermaid
erDiagram
    conversations ||--o{ messages : contains
    conversations ||--o{ query_history : records

    conversations {
        uuid id PK
        string user_id
        string title
        timestamptz created_at
    }
    messages {
        uuid id PK
        uuid conversation_id FK
        bigint sequence UK
        string role
        text content
    }
    query_history {
        uuid id PK
        uuid conversation_id FK
        text question
        text sql
        string status
        jsonb result
    }
    saved_queries {
        uuid id PK
        string user_id
        string title
        text question
    }
    audit_logs {
        uuid id PK
        string user_id
        string action
        jsonb details
    }
    user_connections {
        string user_id PK
        string host
        int port
        string database
        string username
        text password_encrypted
    }
```

User accounts live in Neon Auth. The application tables store only the user's ID.

## Quick start

### Prerequisites

- [Python 3.14](https://www.python.org/downloads/) and [uv](https://docs.astral.sh/uv/)
- [Node.js 22](https://nodejs.org/) and npm
- Two PostgreSQL databases: one to query and one for application data. The application database must accept SSL.
- A [Neon](https://neon.com) project with Neon Auth enabled
- An API key for Gemini, Groq or OpenRouter
- Redis, or Docker to run it. It is needed for rate limiting and background jobs.

### 1. Clone and install

```bash
git clone https://github.com/TzineF/Querix.git
cd Querix
uv sync

cd frontend
npm ci
cd ..
```

### 2. Prepare the databases

Create two databases named `shop` and `sqlagent_app`. Then load the demo data with a role that can create tables:

```bash
psql "<shop-connection-string>" -f backend/sql/schema.sql
psql "<shop-connection-string>" -f backend/sql/seed.sql
```

Edit the placeholder password in `backend/sql/permissions.sql`, then create the read-only role. Do not commit the edited file.

```bash
psql "<shop-connection-string>" -f backend/sql/permissions.sql
```

### 3. Add environment files

Create `.env` in the project root:

```dotenv
# Language model
LLM_PROVIDER=gemini
GOOGLE_API_KEY=your-api-key
GEMINI_MODEL=gemini-3.5-flash-lite

# Demo database, read-only role
DB_HOST=your-host
DB_PORT=5432
DB_NAME=shop
DB_USER=sqlagent_reader
DB_PASSWORD=your-password
DB_SSL_MODE=require

# Application database
APP_DB_HOST=your-host
APP_DB_PORT=5432
APP_DB_NAME=sqlagent_app
APP_DB_USER=your-user
APP_DB_PASSWORD=your-password

# Encrypts saved database passwords
CREDENTIALS_ENCRYPTION_KEY=your-fernet-key

# Neon Auth
NEON_AUTH_BASE_URL=https://your-auth-host/neondb/auth
NEON_AUTH_JWKS_URL=https://your-auth-host/neondb/auth/.well-known/jwks.json
NEON_AUTH_ISSUER=https://your-auth-host
NEON_AUTH_AUDIENCE=https://your-auth-host
NEON_AUTH_ALGORITHM=EdDSA

# Redis
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2

CORS_ORIGINS=http://localhost:3000
```

Create `frontend/.env.local`:

```dotenv
NEXT_PUBLIC_API_URL=http://localhost:8000
NEON_AUTH_BASE_URL=https://your-auth-host/neondb/auth
NEON_AUTH_COOKIE_SECRET=a-long-random-secret
```

Generate the encryption key and the cookie secret:

```bash
uv run python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
uv run python -c "import secrets; print(secrets.token_urlsafe(48))"
```

> [!WARNING]
> Never commit these files. Keep the encryption key safe too: if it is lost or changed, users must save their connections again.

### 4. Create the application tables

```bash
uv run alembic upgrade head
```

### 5. Run it

**With Docker**, which starts Redis, the API, the worker, the scheduler and the frontend:

```bash
docker compose up --build
```

**Without Docker**, use a separate terminal for each command:

```bash
# Redis
docker run --rm -p 6379:6379 redis:7-alpine

# API
uv run uvicorn backend.app:app --reload --port 8000

# Worker, only needed for background jobs
uv run celery -A backend.workers.celery_app:celery_app worker --loglevel=info --pool=solo

# Frontend
cd frontend && npm run dev
```

| Service | URL |
|---|---|
| Application | http://localhost:3000 |
| API documentation | http://localhost:8000/docs |
| Health check | http://localhost:8000/api/v1/health |

To try the agent without the web interface, run `uv run python main.py`.

## Configuration

### Backend

| Variable | Default | Description |
|---|---|---|
| `LLM_PROVIDER` | `gemini` | `gemini`, `groq`, `openrouter` or `freellmapi` |
| `GOOGLE_API_KEY`, `GEMINI_MODEL` | | Required for Gemini |
| `GROQ_API_KEY`, `GROQ_MODEL` | | Required for Groq |
| `OPENROUTER_API_KEY`, `OPENROUTER_MODEL` | | Required for OpenRouter |
| `FREELLMAPI_API_KEY`, `FREELLMAPI_MODEL` | | Required for [FreeLLMAPI](https://github.com/tashfeenahmed/freellmapi), a self-hosted router for personal experiments |
| `FREELLMAPI_BASE_URL` | `http://localhost:3001/v1` | Address of your FreeLLMAPI router |
| `LLM_TEMPERATURE` | `0.0` | Sampling temperature |
| `LLM_TIMEOUT` | `120` | Model timeout in seconds |
| `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER` | `localhost`, `5432`, `shop`, `sqlagent_reader` | Demo database |
| `DB_PASSWORD` | **required** | Demo database password |
| `DB_SSL_MODE` | `require` | SSL mode for the demo database |
| `DB_TIMEOUT` | `30` | Statement timeout in seconds, for all target databases |
| `SQL_MAX_ROWS` | `300` | Maximum rows returned, 1 to 10,000 |
| `APP_DB_HOST`, `APP_DB_PORT`, `APP_DB_NAME` | `localhost`, `5432`, `sqlagent_app` | Application database |
| `APP_DB_USER`, `APP_DB_PASSWORD` | **required** | Application database login |
| `CREDENTIALS_ENCRYPTION_KEY` | | Fernet key. Without it, users cannot save connections. |
| `ALLOW_PRIVATE_DB_HOSTS` | `false` | Allows localhost and private addresses. Local development only. |
| `NEON_AUTH_BASE_URL`, `NEON_AUTH_JWKS_URL`, `NEON_AUTH_ISSUER`, `NEON_AUTH_AUDIENCE`, `NEON_AUTH_ALGORITHM` | **required** | JWT verification |
| `REDIS_URL`, `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND` | **required** | Redis connections |
| `BACKGROUND_JOBS_ENABLED` | `true` | Set to `false` when no worker is running |
| `CORS_ORIGINS` | `http://localhost:3000` | Allowed frontend URLs, separated by commas |
| `RATE_LIMIT_ENABLED` | `true` | Turns per-user rate limiting on or off |
| `RATE_LIMIT_REQUESTS`, `RATE_LIMIT_WINDOW` | `20`, `60` | Requests allowed per window, and its length in seconds |
| `MAX_REQUEST_BYTES` | `65536` | Largest accepted request body |

### Frontend

| Variable | Description |
|---|---|
| `NEXT_PUBLIC_API_URL` | Backend URL. It is fixed at build time, so rebuild after changing it. |
| `NEON_AUTH_BASE_URL` | Neon Auth URL |
| `NEON_AUTH_COOKIE_SECRET` | Secret that protects session cookies |

## API reference

All paths start with `/api/v1`. Every endpoint except `/health` needs an `Authorization: Bearer <token>` header. Interactive documentation is served at `/docs`.

| Method | Path | Description |
|---|---|---|
| `GET` | `/health` | Service health |
| `GET` | `/auth/me` | Current user ID |
| `POST` | `/query` | Ask a question ⏱ |
| `GET` | `/schema` | Schema of the connected database |
| `GET` `POST` `DELETE` | `/connections` | Read, save ⏱ or remove the user's database |
| `GET` | `/connections/status` | Test the current connection |
| `GET` `POST` | `/conversations` | List or create conversations |
| `GET` | `/conversations/{id}/messages` | Messages in a conversation |
| `GET` | `/history` | Query history. Accepts `search`, `query_status`, `limit` and `offset`. |
| `GET` | `/dashboard` | Totals, success rate and recent queries |
| `GET` `POST` | `/saved-queries` | List or create saved queries |
| `DELETE` | `/saved-queries/{id}` | Delete a saved query |
| `POST` | `/jobs` | Queue a background question ⏱ |
| `GET` | `/jobs/{id}` | Job status and result |
| `GET` | `/audit-logs` | Audit events. Accepts `limit` and `offset`. |
| `GET` | `/settings` | Active model and limits |

⏱ Rate limited.

**Example**

```bash
curl -X POST http://localhost:8000/api/v1/query \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"question": "How many customers are from Bangladesh?", "max_retries": 2}'
```

```json
{
  "question": "How many customers are from Bangladesh?",
  "status": "completed",
  "sql": "SELECT count(*) FROM public.customers WHERE country = 'Bangladesh'",
  "explanation": "Counts the customers whose country is Bangladesh.",
  "provider": "gemini",
  "model": "gemini-3.5-flash-lite",
  "retry_count": 0,
  "execution": {
    "sql": "SELECT COUNT(*) FROM \"public\".\"customers\" WHERE country = 'Bangladesh' LIMIT 300",
    "columns": ["count"],
    "rows": [{ "count": 2 }],
    "row_count": 1,
    "execution_ms": 41.87
  },
  "error": null,
  "conversation_id": null
}
```

`sql` is what the model wrote. `execution.sql` is the validated version that actually ran.

A question that cannot be answered returns HTTP 200 with `"status": "failed"` and an `error`. Other status codes:

| Code | Meaning |
|---|---|
| `400` | The database connection could not be saved |
| `401` | Missing, invalid or expired token |
| `404` | Not found, or owned by another user |
| `413` | Request body too large |
| `422` | Invalid request fields |
| `429` | Rate limit reached. See the `Retry-After` header. |
| `502` | The connected database is unreachable |
| `503` | Redis, authentication, background jobs or credential storage is unavailable |

## Python client

The repository includes a small synchronous client in [`sqlagent_sdk`](sqlagent_sdk). It is not published to PyPI, so run it from the project root.

```python
from sqlagent_sdk import SQLAgentClient

with SQLAgentClient(token="your-access-token") as client:
    conversation = client.create_conversation("Sales review")

    result = client.query(
        "Show monthly revenue ordered by month.",
        conversation_id=conversation["id"],
    )

    print(result["sql"])
    print(result["execution"]["rows"])
```

## Testing

The suite has 152 tests covering the agent, routing, SQL validation, execution, providers, API, user connections, security and evaluation scoring.

```bash
uv run pytest
```

It takes about a minute. Two rate-limit tests need `RATE_LIMIT_ENABLED=true`, so they fail if your `.env` turns it off.

```bash
cd frontend
npx tsc --noEmit
npm run lint
npm run build
```

## Evaluation

| Metric | Result on the 30-question demo benchmark |
|---|---|
| Correct answers | 27 of 30 (90%) |
| Valid structured output | 29 of 30 (96.7%) |
| Unsafe or unanswerable requests refused | 4 of 4 |

## Deployment

The live app runs on Vercel, Render and Neon.

| Part | Host | Notes |
|---|---|---|
| Frontend | Vercel | Root directory `frontend` |
| Backend | Render | Built from the root `Dockerfile`, or run with Uvicorn |
| Databases and login | Neon | Demo database, application database and Neon Auth |

1. **Database.** Run `uv run alembic upgrade head` against the production application database before deploying code that needs it.
2. **Backend.** Set the backend variables above. Set `CORS_ORIGINS` to the frontend URL, and `BACKGROUND_JOBS_ENABLED=false` if you are not running a worker.
3. **Frontend.** Set `NEXT_PUBLIC_API_URL` to the backend's `https://` URL. Vercel builds fail on purpose if it is missing or not HTTPS.
4. **Login.** Add the frontend domain to the trusted domains in Neon Auth.
5. **Check.** Open `/api/v1/health` on the backend, then sign in and ask a question.

Rate limiting needs a Redis instance in production. Free backend instances sleep when idle, so the first request can take 50 seconds or more.

## Project structure

```text
Querix/
├── backend/
│   ├── agent/           LangGraph state, nodes, routing and prompts
│   ├── api/             Query, schema and health endpoints
│   ├── auth/            JWT verification
│   ├── connections/     User databases, encryption, host checks, monitoring
│   ├── conversations/   Conversations and messages
│   ├── database/        Application models and session
│   ├── history/         Query history and dashboard
│   ├── providers/       Model provider adapters
│   ├── schema/          Schema discovery and prompt rendering
│   ├── security/        Rate limiting, headers and request size
│   ├── sql/             Generation, validation, execution and demo data
│   ├── workers/         Celery app, tasks and job endpoints
│   ├── workspace/       Saved queries and audit logs
│   ├── app.py           FastAPI application
│   └── config.py        Settings
├── frontend/src/
│   ├── app/             Next.js routes: login, register and workspace
│   ├── components/      Interface components
│   ├── hooks/           TanStack Query hooks
│   ├── lib/             API client, auth, charts and export
│   └── types/           API types
├── migrations/          Alembic migrations
├── sqlagent_sdk/        Python client
├── evaluation/          30-question accuracy benchmark
├── tests/               Pytest suite
├── docs/                Banner and screenshots
└── docker-compose.yml
```

### Adding a model provider

1. Add an adapter in `backend/providers/adapters/` that implements `build_model`.
2. Register it in the `ADAPTERS` dictionary in `backend/providers/adapters/__init__.py`.
3. Add its API key and model variable names in `backend/providers/config.py`.

## Known limitations

- PostgreSQL is the only supported database.
- Each user can save one connection, and only the `public` schema is available.
- Queries must start from a single `SELECT`. A top-level `UNION` is rejected, as are functions outside the allowlist.
- The schema is read again for each question, which adds latency on large or distant databases.
- Background jobs run without conversation context and do not appear in query history.
- Generated SQL can be valid but still misread the question. Check the query before relying on the answer.

## Troubleshooting

| Symptom | Likely cause and fix |
|---|---|
| Every page shows "Cannot reach the API" | The backend is asleep or down, `NEXT_PUBLIC_API_URL` is wrong, or the frontend URL is missing from `CORS_ORIGINS` |
| `JWT request failed: HTTP 401` | The session has expired. Sign out and sign in again. |
| "Rate limiting service unavailable" | Redis is unreachable. Start it, or set `RATE_LIMIT_ENABLED=false` for local development. |
| "Saving connections is not configured on this server" | `CREDENTIALS_ENCRYPTION_KEY` is missing or invalid |
| "Database host must be reachable on the public internet" | The host is private. For local development, set `ALLOW_PRIVATE_DB_HOSTS=true`. |
| A background job stays `PENDING` | No Celery worker is running |

## Contributing

1. Fork the repository and create a branch.
2. Add tests for your change, especially for anything in `backend/sql/validator.py` or `backend/connections/`.
3. Run the checks in [Testing](#testing).
4. Open a pull request that explains what changed and why.

Please report security problems privately to the maintainer instead of opening a public issue.

## License


This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
