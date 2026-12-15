from db.connector import DatabaseConnector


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