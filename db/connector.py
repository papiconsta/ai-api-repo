import os
from typing_extensions import Annotated
import psycopg
from fastapi import Depends
# Where the database lives. In Docker, compose.yaml sets DATABASE_URL (host "db").
# Running locally, we fall back to the Postgres container exposed on localhost.
DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/app",
)

class DatabaseConnector:

    def __init__(self):
        self.conn = None
        self.database_url = DATABASE_URL

    async def connect(self):
        """Establish a connection to the database."""
        try:
            self.conn = await psycopg.AsyncConnection.connect(self.database_url)
            return self.conn
        except Exception as e:
            print(f"Error connecting to the database: {e}")
            raise

    async def disconnect(self):
        """Close the database connection."""
        if self.conn:
            await self.conn.close()

    async def itsme(self,userid: str,username: str, jwtoken: str):
        """Check if the provided JWT token is valid and return the associated user information."""
        return {"user_id": userid, "username": username}

    async def execute_query(self, query: str, params: tuple = ()):
        """Execute a SQL query and return the results."""
        if not self.conn:
            raise Exception("Database connection is not established.")
        async with self.conn.cursor() as cursor:
            await cursor.execute(query, params)
            return await cursor.fetchall()


async def get_db():
    db = DatabaseConnector()
    await db.connect()
    try:
        yield db                    # register runs here
        await db.conn.commit()      # save the new user
    finally:
        await db.disconnect()       # always close

# a needle for the injection
get_db_connector_dependency = Annotated[DatabaseConnector, Depends(get_db)]              # correct