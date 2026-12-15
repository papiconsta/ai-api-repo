# Curl requests

One line each, so they can be pasted into Postman (**Import** → paste) or Git Bash.

## Auth

### Register: valid → 201 (send it twice → 409)

```bash
curl -X POST 'http://localhost:8000/api/auth/register' -H 'Content-Type: application/json' -d '{"username":"kostas","password":"supersecret123","email":"kostas@example.com"}'
```

### Register: short password → 422

```bash
curl -X POST 'http://localhost:8000/api/auth/register' -H 'Content-Type: application/json' -d '{"username":"maria","password":"123","email":"maria@example.com"}'
```

### Register: invalid email → 422

```bash
curl -X POST 'http://localhost:8000/api/auth/register' -H 'Content-Type: application/json' -d '{"username":"maria","password":"supersecret123","email":"abc"}'
```

### Login

```bash
curl -X POST 'http://localhost:8000/api/auth/login' -H 'Content-Type: application/json' -d '{"username":"kostas","password":"supersecret123"}'
```
