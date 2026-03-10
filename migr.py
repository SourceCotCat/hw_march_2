import asyncio
import aiosqlite

DB_PATH = "swapi.db"

async def migrate():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS people (
                id TEXT PRIMARY KEY,
                birth_year TEXT,
                eye_color TEXT,
                gender TEXT,
                hair_color TEXT,
                homeworld TEXT,
                mass TEXT,
                name TEXT,
                skin_color TEXT
            )
        """)
        await db.commit()
        print("✓ Миграция выполнена")

if __name__ == "__main__":
    asyncio.run(migrate())