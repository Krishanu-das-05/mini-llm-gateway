import re

from pydantic import BaseModel

from app.tools import Tool


def words(text):
    return set(re.findall(r"\w+", text.lower()))


def search_chunks(conn, query, limit=3):
    wanted = words(query)
    found = []
    rows = conn.execute("SELECT chunk_id, file_name, content FROM chunks ORDER BY chunk_id")
    for chunk_id, file_name, content in rows:
        score = len(wanted & words(content))
        if score > 0:
            found.append({
                "score": score,
                "chunk_id": chunk_id,
                "file_name": file_name,
                "content": content,
            })
    found.sort(key=lambda chunk: chunk["score"], reverse=True)
    return found[:limit]


class SearchArgs(BaseModel):
    query: str


def make_search_tool(conn):
    def run_search(query):
        return search_chunks(conn, query)
    return Tool("search", "Search company documents by keyword", run_search, SearchArgs)