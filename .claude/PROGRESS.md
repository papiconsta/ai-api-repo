# Project progress: ai-agent-w-fast-api

_Last updated: 2026-12-13 · branch `auth-feat`_

A FastAPI backend for **PredFinance**, an AI financial bot (pydantic-ai) that draws on multiple information sources to help investors make better decisions. It has user accounts and stored conversation history in PostgreSQL, and a future React Native app will use it as its backend. It's built as a learning project: we go step by step, and the code is written by hand with guidance.

Learning goals (from the Obsidian note "Scope of the project"): the API with a client service, authentication, tests and CI/CD, AI evals, hybrid RAG, deployment, and monitoring/analytics. Notes are kept in `Obsidian Vault/AIagent-FastAPI/`.

---

## What's done

### Infrastructure
- **Docker**: the `Dockerfile` uses uv, Python 3.14 and a non-root user, with `fastapi run` on port 8000.
- **docker-compose.yaml** has three services:
  - `api`: reads `.env` and gets `DATABASE_URL` pointing at `db`
  - `db`: `postgres:18` with a healthcheck and the `pgdata` volume
  - `pgadmin`: at http://localhost:5050 (`admin@example.com` / `admin`). The server is already registered through `db/pgadmin/servers.json`, with host `db`.
- **`01_setup_db.sh`** checks that Docker is installed and running, runs `docker compose up -d --wait db`, then runs `db/1_create_tables.sql` through `psql` inside the container (`ON_ERROR_STOP=1`). Every step is wrapped in an `if !` and exits on failure.
- **`.gitignore`** covers `.env`, `.venv`, caches and the editor folders. **`.env.example`** lists the variables needed.

### Database (`db/`)
- **`1_create_tables.sql`** creates three tables, using `IF NOT EXISTS` everywhere:
  - `users`: `id`, `username` and `email` (both UNIQUE), `password_hash`, `created_at`, `deactivated_at`
  - `conversations`: `id`, `user_id` → users, `title` (nullable), `created_at`, `updated_at`
  - `messages`: `id`, `conversation_id` → conversations, `kind` (CHECK `request`/`response`), `content` JSONB, `created_at`
  - indexes: `conversations_user_id_idx (user_id)` and `messages_conversation_id_id_idx (conversation_id, id)`
- The tables have been created and checked in the running database.
- **`connector.py`** provides the `get_db()` FastAPI dependency (psycopg 3, one connection per request).
- **`docs/database-schema.drawio` and `.png`** contain the ER diagram, including the indexes and the account lifecycle.

### API
- `api/routes/auth.py` has an `APIRouter` (`/auth`) with `/login` and `/register` as placeholders, and the JWT and pwdlib imports.
- Installed: `fastapi[standard]`, `pydantic-ai`, `psycopg[binary]`, `pwdlib[argon2]`, `pyjwt`.

---

## Design decisions (and why)

| Decision | Why |
|---|---|
| **Postgres + JSONB** for chat history, not NoSQL | The data is relational (users → conversations → messages). JSONB already handles the flexible message shape, and one database means one backup and real transactions. |
| `messages.kind` = `request`/`response` | Matches pydantic-ai's `ModelRequest`/`ModelResponse`. The AI isn't a user, so there's no `sender_id`. |
| `content` as **JSONB** | Each row holds one serialised pydantic-ai message (`ModelMessagesTypeAdapter`). |
| Order messages by **`id`**, not `created_at` | `CURRENT_TIMESTAMP` is the transaction start time, so a request and its reply share the same timestamp. |
| `TIMESTAMPTZ NOT NULL` | Stores an exact moment regardless of timezone. `DEFAULT` doesn't stop an explicit `NULL`. |
| **No `ON DELETE CASCADE`** (RESTRICT) | Conversations are valuable. A parent with children can't be deleted by accident. |
| **Soft delete + 90-day retention** | Deactivation sets `deactivated_at`, login refuses those users, and they can reactivate. After 90 days a daily job anonymises username, email and password_hash, and the conversations are kept. |
| Indexes on the foreign keys | Postgres doesn't index foreign keys automatically. These cover "a user's conversations" and "a conversation's history in order". |
| **JWT** (not server sessions) for auth | It's the standard for APIs, FastAPI supports it (`OAuth2PasswordBearer`), and it needs no sessions table. |
| One `SECRET_KEY` per app/environment | It signs the tokens. All copies of the app share it, and dev and prod use different keys. It's kept in `.env` (dev) or the platform's secret storage (prod), never in git. |
| **pwdlib + Argon2id** for passwords | Argon2 is a slow, memory-hard, salted algorithm. pwdlib can switch algorithms or upgrade hashes later. |

---

## Open issues

- **`main.py` is broken**: it still imports `api.routes.login`, which doesn't exist, and has the self-including router. It needs `from api.routes import auth` and `app.include_router(auth.router, prefix="/api")`, and the empty `main()` and `if __name__` block should be removed.
- `auth.py`:
  - `pwdlib` is imported twice
  - `TokenHeader` and `TokenSignature` aren't needed (PyJWT builds both)
  - `os.getenv` should be `os.environ[...]`
  - `register` uses `response_model=UserSignUpRequest`, which would return the password, so it needs a `UserResponse`
  - `login` accepts anyone
- `api/auth_example.py` contains FastAPI's public example `SECRET_KEY`. It's reference material only, and shouldn't be used.
- `curl_requests.md` exists both in the root and in `api/`.

---

## Next steps

**Register** (in progress):
1. ✅ Install `pwdlib[argon2]`
2. `password_hash = PasswordHash.recommended()` at module level
3. A `UserResponse` model (username, email, no password)
4. Hash the password in `register`, and compare two hashes of the same password
5. `status_code=201`
6. Insert into `users` with a parameterised query
7. Return `409 Conflict` for a duplicate username or email
8. Return the real `id`

**Then:**
- `create_access_token(username)` with `ALGORITHM = "HS256"`, a 30-minute expiry and UTC `exp`
- Login: look up the user and check `deactivated_at IS NULL`, then `verify()` the password and return `{"access_token", "token_type": "bearer"}`, or `401`
- A `get_current_user` dependency to protect routes
- A `/chat` route: load the history, run the pydantic-ai agent, save the new messages, and update `conversations.updated_at`
- Later: a connection pool, migrations, and the 90-day anonymisation job
