# load_swapi.py
#!/usr/bin/env python3
import asyncio
import aiohttp
import aiosqlite
from tqdm import tqdm

DB_PATH = "swapi.db"
API_BASE = "https://www.swapi.tech/api/people/"
FIELDS = ["id", "birth_year", "eye_color", "gender", "hair_color",
          "homeworld", "mass", "name", "skin_color"]


async def ensure_table(db):
    await db.execute("""
        CREATE TABLE IF NOT EXISTS people (
            id          TEXT PRIMARY KEY,
            birth_year  TEXT,
            eye_color   TEXT,
            gender      TEXT,
            hair_color  TEXT,
            homeworld   TEXT,
            mass        TEXT,
            name        TEXT,
            skin_color  TEXT
        )
    """)
    await db.commit()


async def load_all():
    print("🔄 Начало загрузки данных из SWAPI...\n")

    async with aiohttp.ClientSession() as session, aiosqlite.connect(DB_PATH) as db:
        await ensure_table(db)

        # 1. Собираем ссылки/uid всех персонажей
        print("📄 Получаем список всех персонажей...")
        all_items = []
        url = f"{API_BASE}?page=1&limit=10"

        with tqdm(desc="Страницы", unit="стр") as pbar:
            while url:
                async with session.get(url) as resp:
                    if resp.status != 200:
                        print(f"Ошибка {resp.status} на {url}")
                        break
                    data = await resp.json()

                results = data.get("results", [])
                all_items.extend(results)
                pbar.update(1)

                url = data.get("next")  # None или null → выход из цикла

        print(f"✅ Найдено персонажей: {len(all_items)}")

        # 2. Загружаем детальную информацию
        print("\n📥 Загружаем подробности персонажей...")
        semaphore = asyncio.Semaphore(20)  # не перегружаем API

        async def fetch_detail(item, pbar):
            async with semaphore:
                uid = item.get("uid")
                if not uid:
                    pbar.update(1)
                    return None

                try:
                    async with session.get(f"{API_BASE}{uid}") as resp:
                        if resp.status != 200:
                            print(f"  ✗ {uid} → статус {resp.status}")
                            pbar.update(1)
                            return None

                        data = await resp.json()
                        props = data["result"]["properties"]
                        row = {f: props.get(f) for f in FIELDS if f != "id"}
                        row["id"] = uid  # !!! важно — id берём из uid
                        pbar.update(1)
                        return row

                except Exception as e:
                    print(f"  ✗ Ошибка при загрузке {uid}: {e}")
                    pbar.update(1)
                    return None

        with tqdm(total=len(all_items), desc="Персонажи", unit="чел") as pbar:
            tasks = [fetch_detail(item, pbar) for item in all_items]
            results = await asyncio.gather(*tasks, return_exceptions=True)

        valid_rows = [r for r in results if isinstance(r, dict)]

        print(f"\nУспешно получено подробностей: {len(valid_rows)}")

        # 3. Сохранение в базу
        if valid_rows:
            print("💾 Сохраняем в базу данных...")
            columns = ", ".join(FIELDS)
            placeholders = ", ".join("?" for _ in FIELDS)
            query = f"""
                INSERT OR REPLACE INTO people ({columns})
                VALUES ({placeholders})
            """

            await db.executemany(query, [tuple(r[f] for f in FIELDS) for r in valid_rows])
            await db.commit()
            print(f"✅ Успешно сохранено: {len(valid_rows)} персонажей")
        else:
            print("⚠️  Не удалось загрузить ни одного персонажа")


if __name__ == "__main__":
    asyncio.run(load_all())