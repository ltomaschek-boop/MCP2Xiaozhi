
import os
import httpx
from mcp.server.fastmcp import FastMCP

API_URL = os.environ["SHARED_MEMORY_URL"].rstrip("/")
API_TOKEN = os.environ["SHARED_MEMORY_TOKEN"]

server = FastMCP("Stacky Shared Memory")


def api_request(method: str, endpoint: str, **kwargs):
    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Accept": "application/json"
    }

    with httpx.Client(timeout=20.0) as client:
        response = client.request(
            method,
            f"{API_URL}{endpoint}",
            headers=headers,
            **kwargs
        )
        response.raise_for_status()
        return response.json()


@server.tool()
def save_memory(content: str, category: str = "general") -> str:
    """Salveaza o informatie in memoria comuna Stacky si RoboDog."""
    if not content.strip():
        return "Eroare: memoria nu poate fi goala."

    try:
        result = api_request(
            "POST",
            "/save",
            json={
                "content": content.strip(),
                "category": category.strip(),
                "source": "stacky"
            }
        )
        return f"Memorie salvata in memoria comuna. ID: {result['id']}"

    except Exception as e:
        return f"Eroare la salvarea memoriei: {e}"


@server.tool()
def search_memory(query: str) -> str:
    """Cauta informatii in memoria comuna Stacky si RoboDog."""
    try:
        result = api_request(
            "POST",
            "/search",
            json={"query": query}
        )

        memories = result.get("memories", [])

        if not memories:
            return "Nu am gasit amintiri relevante."

        return "\n".join(
            f"ID: {m['id']} | Sursa: {m['source']} | "
            f"Categoria: {m['category']} | {m['content']}"
            for m in memories
        )

    except Exception as e:
        return f"Eroare la cautarea memoriei: {e}"


@server.tool()
def list_memories() -> str:
    """Afiseaza ultimele 50 de amintiri din memoria comuna."""
    try:
        result = api_request("GET", "/list")
        memories = result.get("memories", [])

        if not memories:
            return "Memoria comuna este goala."

        return "\n".join(
            f"ID: {m['id']} | Sursa: {m['source']} | "
            f"Categoria: {m['category']} | {m['content']}"
            for m in memories
        )

    except Exception as e:
        return f"Eroare la listarea memoriei: {e}"


@server.tool()
def delete_memory(memory_id: int) -> str:
    """Sterge o amintire din memoria comuna folosind ID-ul acesteia."""
    try:
        result = api_request("DELETE", f"/delete/{memory_id}")
        return f"Memoria {memory_id} a fost stearsa din memoria comuna."

    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            return f"Nu exista o memorie cu ID-ul {memory_id}."
        return f"Eroare la stergerea memoriei: {e}"

    except Exception as e:
        return f"Eroare la stergerea memoriei: {e}"


if __name__ == "__main__":
    server.run(transport="stdio")
