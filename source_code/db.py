import asyncpg
import os
import asyncio

DATABASE_URL = os.getenv("DATABASE_URL")

MAX_RETRIES = 40      # allow up to ~4 minutes
RETRY_DELAY = 5       # seconds


async def get_pool():

    for attempt in range(MAX_RETRIES):
        try:
            print(f"Attempting DB connection (try {attempt + 1})...")

            pool = await asyncpg.create_pool(
                DATABASE_URL,
                min_size=1,
                max_size=5
            )

            print("Database connected successfully.")
            return pool

        except Exception as e:
            print(f"Database connection failed: {e}")

            if attempt == MAX_RETRIES - 1:
                raise e

            await asyncio.sleep(RETRY_DELAY)
