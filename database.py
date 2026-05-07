import aiosqlite

async def init_db():
    async with aiosqlite.connect("silpo_data.db") as db:
        # Таблиця користувачів
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                full_name TEXT
            )
        """)
        # Таблиця заявок
        await db.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                description TEXT,
                status TEXT DEFAULT 'В обробці'
            )
        """)
        await db.commit()

async def add_ticket(user_id, description):
    async with aiosqlite.connect("silpo_data.db") as db:
        await db.execute("INSERT INTO tickets (user_id, description) VALUES (?, ?)", (user_id, description))
        await db.commit()