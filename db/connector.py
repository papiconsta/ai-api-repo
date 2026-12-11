import os

import psycopg

# Where the database lives. In Docker, compose.yaml sets DATABASE_URL (host "db").
# Running locally, we fall back to the Postgres container exposed on localhost.
DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/app",
)