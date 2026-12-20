import os
from datetime import datetime, timedelta, timezone

import jwt

from db.connector import DatabaseConnector

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
SECRET_SERVER_KEY = os.environ["SECRET_SERVER_KEY"]


async def fetchUser(username: str, email: str, db: DatabaseConnector):
    """Fetch a user from the database based on username or email."""
    query = "SELECT * FROM users WHERE username = %s OR email = %s"
    rows = await db.execute_query(query, (username, email))
    return rows[0] if rows else None


async def insertIntoDB(username: str, email: str, hashed_password: str, db: DatabaseConnector):
    """Insert a new user and return (id, username, email)."""
    query = "INSERT INTO users (username, email, password_hash) VALUES (%s, %s, %s) RETURNING id, username, email"
    rows = await db.execute_query(query, (username, email, hashed_password))
    return rows[0]


async def fetchUserForLogin(username: str, db: DatabaseConnector):
    """Fetch id and password hash for an active user, matched by username or email."""
    query = """
        SELECT id, password_hash FROM users
        WHERE (username = %s OR email = %s) AND deactivated_at IS NULL
    """
    rows = await db.execute_query(query, (username, username))
    return rows[0] if rows else None


def create_access_token(subject: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": subject, "exp": expire}
    return jwt.encode(payload, SECRET_SERVER_KEY, algorithm=ALGORITHM)
