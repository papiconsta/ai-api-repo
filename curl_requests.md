# Curl requests

A reference for testing the API by hand. Each request is one line, so you can paste it into **Git Bash** or into **Postman** (**Import** → **Raw text** → paste).

- **Base URL:** `http://localhost:8000` (the `api` container, started with `docker compose up -d --build api`)
- **Interactive docs:** http://localhost:8000/docs
- `-i` shows the status line and headers, so you can see the status code (201, 401, …)

| Status | Meaning |
|---|---|
| 200 | OK |
| 201 | Created |
| 401 | Not authenticated: wrong credentials, or a missing or invalid token |
| 409 | Conflict: username or email already taken |
| 422 | Validation error: the body doesn't match the schema |
| 500 | Server bug: check `docker compose logs api` |

---

## Health

### Root → 200

```bash
curl -i 'http://localhost:8000/'
```

### Health check → 200

```bash
curl -i 'http://localhost:8000/health'
```

---

## Register: `POST /api/auth/register`

- **Body:** JSON with `username`, `email` and `password`.
- **Rules (`UserSignUpRequest`):**
  - `username`: 3–50 characters; only `A-Z a-z 0-9 _ . -` (no `@`, so it can never look like an email)
  - `password`: 8–100 characters
  - `email`: must be a valid email
- **Returns:** `{"id", "username", "email"}`. The password and its hash are never returned.

### Valid → 201

```bash
curl -i -X POST 'http://localhost:8000/api/auth/register' -H 'Content-Type: application/json' -d '{"username":"kostas","password":"supersecret123","email":"kostas@example.com"}'
```

### Same username or email again → 409

Run the request above a second time.

```bash
curl -i -X POST 'http://localhost:8000/api/auth/register' -H 'Content-Type: application/json' -d '{"username":"kostas","password":"supersecret123","email":"other@example.com"}'
```

### Short password → 422

```bash
curl -i -X POST 'http://localhost:8000/api/auth/register' -H 'Content-Type: application/json' -d '{"username":"maria","password":"123","email":"maria@example.com"}'
```

### Invalid email → 422

```bash
curl -i -X POST 'http://localhost:8000/api/auth/register' -H 'Content-Type: application/json' -d '{"username":"maria","password":"supersecret123","email":"abc"}'
```

### Username with forbidden characters (`@`) → 422

```bash
curl -i -X POST 'http://localhost:8000/api/auth/register' -H 'Content-Type: application/json' -d '{"username":"maria@x","password":"supersecret123","email":"maria@example.com"}'
```

### Missing field → 422

```bash
curl -i -X POST 'http://localhost:8000/api/auth/register' -H 'Content-Type: application/json' -d '{"username":"maria","password":"supersecret123"}'
```

---

## Login: `POST /api/auth/login`

- **Body:** **form data**, not JSON (OAuth2 password flow): `username=...&password=...`. curl's `-d` sends form data by default.
- `username` can be the **username or the email**.
- **Returns:** `{"access_token": "<JWT>", "token_type": "bearer"}`. The token is valid for 30 minutes.
- Wrong password and unknown user return the **same** 401 message on purpose, so the response doesn't reveal which accounts exist.

### With username → 200 + token

```bash
curl -i -X POST 'http://localhost:8000/api/auth/login' -d 'username=kostas&password=supersecret123'
```

### With email → 200 + token

```bash
curl -i -X POST 'http://localhost:8000/api/auth/login' -d 'username=kostas@example.com&password=supersecret123'
```

### Wrong password → 401

```bash
curl -i -X POST 'http://localhost:8000/api/auth/login' -d 'username=kostas&password=wrongpassword'
```

### Unknown user → 401 (same message as wrong password)

```bash
curl -i -X POST 'http://localhost:8000/api/auth/login' -d 'username=nobody&password=supersecret123'
```

### Missing password → 422

```bash
curl -i -X POST 'http://localhost:8000/api/auth/login' -d 'username=kostas'
```

### JSON body instead of form → 422

This is a common mistake: login expects form data.

```bash
curl -i -X POST 'http://localhost:8000/api/auth/login' -H 'Content-Type: application/json' -d '{"username":"kostas","password":"supersecret123"}'
```

---

## Using the token (Git Bash)

Save the token in a shell variable, so you don't have to copy and paste it:

```bash
TOKEN=$(curl -s -X POST 'http://localhost:8000/api/auth/login' -d 'username=kostas&password=supersecret123' | python -c "import sys, json; print(json.load(sys.stdin)['access_token'])")
```

```bash
echo $TOKEN
```

To inspect the token, paste it into https://jwt.io. You'll see `sub` (the user id) and `exp`. Only paste tokens from your local dev setup.

---

## Current user: `GET /api/auth/me` (step 5, not built yet)

- **Header:** `Authorization: Bearer <token>`
- **Returns:** `{"id", "username", "email"}`

### Valid token → 200

```bash
curl -i 'http://localhost:8000/api/auth/me' -H "Authorization: Bearer $TOKEN"
```

### No token → 401

```bash
curl -i 'http://localhost:8000/api/auth/me'
```

### Invalid token → 401

```bash
curl -i 'http://localhost:8000/api/auth/me' -H 'Authorization: Bearer not-a-real-token'
```
