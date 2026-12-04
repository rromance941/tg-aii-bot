import asyncio
import os

import aiosqlite

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id    INTEGER PRIMARY KEY,
    username   TEXT,
    role       TEXT NOT NULL DEFAULT 'universal',
    balance    INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS payments (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL,
    charge_id  TEXT NOT NULL UNIQUE,
    stars      INTEGER NOT NULL,
    requests   INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


class Database:
    def __init__(self, path: str, free_requests: int):
        self.path = path
        self.free_requests = free_requests
        self._conn: aiosqlite.Connection | None = None
        self._lock = asyncio.Lock()

    async def connect(self) -> None:
        folder = os.path.dirname(self.path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        self._conn = await aiosqlite.connect(self.path)
        self._conn.row_factory = aiosqlite.Row
        await self._conn.execute("PRAGMA journal_mode=WAL")
        await self._conn.executescript(SCHEMA)
        await self._conn.commit()

    async def close(self) -> None:
        if self._conn:
            await self._conn.close()

    async def get_or_create_user(self, user_id: int, username: str | None) -> aiosqlite.Row:
        async with self._lock:
            await self._conn.execute(
                "INSERT OR IGNORE INTO users (user_id, username, balance) VALUES (?, ?, ?)",
                (user_id, username, self.free_requests),
            )
            await self._conn.execute(
                "UPDATE users SET username = ? WHERE user_id = ?", (username, user_id)
            )
            await self._conn.commit()
            cur = await self._conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
            return await cur.fetchone()

    async def set_role(self, user_id: int, role: str) -> None:
        async with self._lock:
            await self._conn.execute("UPDATE users SET role = ? WHERE user_id = ?", (role, user_id))
            await self._conn.commit()

    async def try_spend(self, user_id: int) -> bool:
        async with self._lock:
            cur = await self._conn.execute(
                "UPDATE users SET balance = balance - 1 WHERE user_id = ? AND balance > 0",
                (user_id,),
            )
            await self._conn.commit()
            return cur.rowcount > 0

    async def add_balance(self, user_id: int, amount: int) -> bool:
        async with self._lock:
            cur = await self._conn.execute(
                "UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, user_id)
            )
            await self._conn.commit()
            return cur.rowcount > 0

    async def add_payment(
        self, user_id: int, charge_id: str, stars: int, requests: int
    ) -> bool:
        async with self._lock:
            try:
                await self._conn.execute(
                    "INSERT INTO payments (user_id, charge_id, stars, requests) VALUES (?, ?, ?, ?)",
                    (user_id, charge_id, stars, requests),
                )
            except aiosqlite.IntegrityError:
                await self._conn.rollback()
                return False
            await self._conn.execute(
                "UPDATE users SET balance = balance + ? WHERE user_id = ?", (requests, user_id)
            )
            await self._conn.commit()
            return True

    async def stats(self) -> dict:
        async with self._lock:
            cur = await self._conn.execute("SELECT COUNT(*) FROM users")
            users = (await cur.fetchone())[0]
            cur = await self._conn.execute(
                "SELECT COALESCE(SUM(stars), 0), COUNT(*), COUNT(DISTINCT user_id) FROM payments"
            )
            stars, payments, payers = await cur.fetchone()
        return {"users": users, "stars": stars, "payments": payments, "payers": payers}
