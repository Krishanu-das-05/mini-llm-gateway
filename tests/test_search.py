import sqlite3
from app.agent import run_agent
from app.ingest import create_table, save_chunks
from app.search import make_search_tool, search_chunks
from app.tools import ToolRegistry

def make_conn():
    conn = sqlite3.connect(":memory:")
    create_table(conn)
    save_chunks(conn, "leave.txt", ["Leave needs approval.", "You get 24 days of leave."])
    save_chunks(conn, "travel.txt", ["Book flights early."])
    return conn

def test_best_match_comes_first():
    results = search_chunks(make_conn(), "How many leave days?")
    assert [r["chunk_id"] for r in results] == ["leave.txt#1", "leave.txt#0"]

def test_no_match_returns_empty():
    assert search_chunks(make_conn(), "pizza") == []

def test_agent_answers_and_names_the_file():
    registry = ToolRegistry()
    registry.register(make_search_tool(make_conn()))

    def fake_model(messages):
        if messages[-1]["role"] == "user":
            return {"final": False, "name": "search", "args": {"query": "leave days"}}
        top = messages[-1]["content"]["result"][0]
        return {"final": True, "text": f"{top['content']} (source: {top['file_name']})"}

    question = [{"role": "user", "content": "How many leave days do I get?"}]
    assert run_agent(fake_model, registry, question) == "You get 24 days of leave. (source: leave.txt)"