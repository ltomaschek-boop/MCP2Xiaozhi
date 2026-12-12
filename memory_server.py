
import os
import sqlite3
from datetime import datetime, timezone
from mcp.server.fastmcp import FastMCP

DB_PATH = "/data/memory.db"

os.makedirs("/data", exist_ok=True)

server = FastMCP("StackChan Memory")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def initialize():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                category TEXT DEFAULT 'general',
                created_at TEXT NOT NULL
            )
        """)

@server.tool()
def save_memory(content: str, category: str = "general") -> str:
    """Salveaza o informatie importanta in memoria permanenta."""
    if not content.strip():
        return "Eroare: memoria nu poate fi goala."

    with get_db() as conn:
        cursor = conn.execute(
            "INSERT INTO memories (content, category, created_at) VALUES (?, ?, ?)",
            (
                content.strip(),
                category.strip(),
                datetime.now(timezone.utc).isoformat()
            )
        )
        return f"Memorie salvata cu succes. ID: {cursor.lastrowid}"

@server.tool()
def search_memory(query: str) -> str:
    """Cauta informatii in memoria permanenta."""
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM memories WHERE content LIKE ? OR category LIKE ? ORDER BY id DESC LIMIT 20",
            (f"%{query}%", f"%{query}%")
        ).fetchall()

    if not rows:
        return "Nu am gasit amintiri relevante."

    return "\n".join(
        f"ID: {r['id']} | Categoria: {r['category']} | {r['content']}"
        for r in rows
    )

@server.tool()
def list_memories() -> str:
    """Afiseaza ultimele 50 de amintiri salvate."""
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM memories ORDER BY id DESC LIMIT 50"
        ).fetchall()

    if not rows:
        return "Memoria este goala."

    return "\n".join(
        f"ID: {r['id']} | {r['category']} | {r['content']}"
        for r in rows
    )

@server.tool()
def delete_memory(memory_id: int) -> str:
    """Sterge o amintire folosind ID-ul acesteia."""
    with get_db() as conn:
        cursor = conn.execute(
            "DELETE FROM memories WHERE id = ?", (memory_id,)
        )

        if cursor.rowcount == 0:
            return "Nu exista o amintire cu acest ID."

    return f"Memoria {memory_id} a fost stearsa."

initialize()

if __name__ == "__main__":
    server.run(transport="stdio")
