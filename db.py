import aiosqlite

DB_NAME = "users.db"

async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            topic TEXT,
            frequency INTEGER
        )
        """)
        await db.commit()


async def add_user(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users (user_id) VALUES (?)",
            (user_id,)
        )
        await db.commit()


async def set_topic(user_id, topic):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "UPDATE users SET topic=? WHERE user_id=?",
            (topic, user_id)
        )
        await db.commit()


async def set_frequency(user_id, frequency):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "UPDATE users SET frequency=? WHERE user_id=?",
            (frequency, user_id)
        )
        await db.commit()


async def get_users():
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute("SELECT user_id, topic, frequency FROM users")
        return await cursor.fetchall()


async def remove_user(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("DELETE FROM users WHERE user_id=?", (user_id,))
        await db.commit()