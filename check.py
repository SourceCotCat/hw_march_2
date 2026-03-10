# check.py
import asyncio
import aiosqlite

DB_PATH = "swapi.db"

async def check():
    async with aiosqlite.connect(DB_PATH) as db:
        # Общее количество
        async with db.execute("SELECT COUNT(*) FROM people") as cursor:
            count = (await cursor.fetchone())[0]
            print(f"Всего персонажей в базе: {count}")

        # Первые 5 записей
        print("\nПримеры записей:")
        async with db.execute("""
            SELECT id, name, birth_year, gender, eye_color
            FROM people
            ORDER BY CAST(id AS INTEGER)
            LIMIT 5
        """) as cursor:
            for row in await cursor.fetchall():
                print(row)

        # Конкретный персонаж
        print("\nПроверка Luke Skywalker:")
        async with db.execute("""
            SELECT name, birth_year, eye_color, hair_color, homeworld
            FROM people
            WHERE name = 'Luke Skywalker'
        """) as cursor:
            row = await cursor.fetchone()
            if row:
                print(f"  Имя       : {row[0]}")
                print(f"  Год рождения: {row[1]}")
                print(f"  Глаза     : {row[2]}")
                print(f"  Волосы    : {row[3]}")
                print(f"  Планета   : {row[4]}")
            else:
                print("  Не найден :(")


if __name__ == "__main__":
    asyncio.run(check())